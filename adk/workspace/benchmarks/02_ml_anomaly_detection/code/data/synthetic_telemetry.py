"""Generates synthetic multi-channel physiological telemetry signals with configurable normal patterns and injected anomalies of known types and positions, providing ground-truth anomaly windows and a detailed injection log for per-anomaly-type evaluation."""
import numpy as np
from academic_blueprint.parameters import N_CHANNELS, SIGNAL_LENGTH, ANOMALY_TYPES, ANOMALY_RATES, CONTAMINATION_RATE, SEEDS, MIN_ANOMALY_DURATION, MAX_ANOMALY_DURATION, SPIKE_MIN_MAG, SPIKE_MAX_MAG, SPIKE_ADJ_AMPLITUDE, DRIFT_MIN_SLOPE, DRIFT_MAX_SLOPE, DRIFT_ADJ_AMPLITUDE, NOISE_STD, ARTIFACT_PROPORTION
_SPIKE_GAP: int = 10
_DEFAULT_SEED: int = 0

def generate_signal(n_channels: int, length: int, rng: int=_DEFAULT_SEED) -> tuple[list, list, list]:
    """Generates a synthetic multi-channel physiological telemetry signal with injected anomalies.

    Creates a clean multi-channel signal via _generate_normal_signal, then selects
    and injects anomalies according to CONTAMINATION_RATE and ANOMALY_RATES.

    Args:
        n_channels: Number of signal channels (>= 1).
        length: Number of samples per channel (>= 1).
        rng: Random seed for reproducibility; two calls with the same seed produce
             identical output.

    Returns:
        Tuple of:
          signal (list[list[float]]): shape (n_channels, length), each channel a list
            of length `length` float values.
          ground_truth (list[tuple[int, int, int, str]]): list of
            (start, end, channel, anomaly_type) tuples, sorted by start index;
            empty list if no anomalies fit.
          injection_log (list[dict]): one dict per injected anomaly with keys
            'start' (int), 'end' (int), 'channel' (int), 'anomaly_type' (str).

    Edge cases:
        - length <= 0 or n_channels <= 0 raises ValueError.
        - If length is too small to fit any anomaly, ground_truth and injection_log
          are empty lists."""
    if n_channels < 1 or length < 1:
        raise ValueError('n_channels and length must be >= 1')
    seed = rng
    random_gen = np.random.default_rng(seed)
    signal = _generate_normal_signal(n_channels, length, random_gen)
    ground_truth: list[tuple[int, int, int, str]] = []
    injection_log: list[dict] = []
    if length < MIN_ANOMALY_DURATION:
        return (signal, ground_truth, injection_log)
    mean_duration = (MIN_ANOMALY_DURATION + MAX_ANOMALY_DURATION) / 2.0
    n_anomalies = int(round(CONTAMINATION_RATE * n_channels * length / mean_duration))
    weights = np.array([ANOMALY_RATES[t] for t in ANOMALY_TYPES], dtype=np.float64)
    weights /= weights.sum()
    for _ in range(n_anomalies):
        dur = int(random_gen.integers(MIN_ANOMALY_DURATION, MAX_ANOMALY_DURATION + 1))
        if dur > length:
            continue
        max_start = length - dur
        start = int(random_gen.integers(0, max_start + 1))
        type_idx = int(random_gen.choice(len(ANOMALY_TYPES), p=weights))
        anomaly_type = ANOMALY_TYPES[type_idx]
        channel = int(random_gen.integers(0, n_channels))
        end = start + dur
        signal = inject_anomaly(signal, anomaly_type, start, dur, channel, int(random_gen.integers(0, 2 ** 31)))
        ground_truth.append((start, end, channel, anomaly_type))
        injection_log.append({'start': start, 'end': end, 'channel': channel, 'anomaly_type': anomaly_type})
    ground_truth.sort(key=lambda x: x[0])
    injection_log.sort(key=lambda x: x['start'])
    return (signal, ground_truth, injection_log)

def inject_anomaly(signal: list, anomaly_type: str, start: int, length: int, channel: int, rng: int=_DEFAULT_SEED) -> list:
    """Injects a single anomaly of the given type into the provided multi-channel signal.

    Operates on a deep copy: the original signal list is never mutated.
    The modified signal has the same shape as the input.

    Args:
        signal: List of per-channel lists of float values, shape
          (n_channels, samples_per_channel).
        anomaly_type: One of ANOMALY_TYPES: 'spike' (abrupt high-amplitude
          constant offset), 'drift' (gradual monotonic offset ramp), or
          'dropout' (signal flattens toward zero).
        start: Inclusive start index of the anomaly window.
        length: Number of samples affected by the anomaly.
        channel: Primary channel index (0-based) to affect. For 'drift' and
          'spike' types the anomaly may also affect adjacent channels with
          reduced amplitude; for 'dropout' only the specified channel is
          zeroed.
        rng: Random seed for any stochastic component of the anomaly
          shape; two calls with the same arguments and seed produce
          identical output.

    Returns:
        Modified copy of signal (list[list[float]]) with the anomaly injected.

    Edge cases:
        - If start + length exceeds the channel length, the anomaly is
          truncated to available samples.
        - If start < 0, raises ValueError.
        - Unknown anomaly_type raises ValueError."""
    if anomaly_type not in ANOMALY_TYPES:
        raise ValueError(f"anomaly_type must be one of {ANOMALY_TYPES}, got '{anomaly_type}'")
    signal_length = len(signal[0])
    if start < 0:
        raise ValueError(f'start must be >= 0, got {start}')
    if channel < 0 or channel >= len(signal):
        raise ValueError(f'channel {channel} is not a valid index into signal (0..{len(signal) - 1})')
    new_signal: list[list[float]] = [list(ch) for ch in signal]
    random_gen = np.random.default_rng(rng)
    end = min(start + length, signal_length)
    actual_length = end - start
    if actual_length <= 0:
        return new_signal
    if anomaly_type == 'spike':
        sign = random_gen.choice([-1.0, 1.0])
        magnitude = random_gen.uniform(SPIKE_MIN_MAG, SPIKE_MAX_MAG)
        arr = np.asarray(new_signal[channel], dtype=np.float64)
        arr[start:end] += sign * magnitude
        new_signal[channel] = arr.tolist()
        for adj in [channel - 1, channel + 1]:
            if 0 <= adj < len(new_signal) and adj != channel:
                arr_adj = np.asarray(new_signal[adj], dtype=np.float64)
                arr_adj[start:end] += sign * magnitude * SPIKE_ADJ_AMPLITUDE
                new_signal[adj] = arr_adj.tolist()
    elif anomaly_type == 'drift':
        slope = random_gen.uniform(DRIFT_MIN_SLOPE, DRIFT_MAX_SLOPE) * random_gen.choice([-1.0, 1.0])
        ramp = np.linspace(0.0, slope * actual_length, actual_length)
        arr = np.asarray(new_signal[channel], dtype=np.float64)
        arr[start:end] += ramp
        new_signal[channel] = arr.tolist()
        for adj in [channel - 1, channel + 1]:
            if 0 <= adj < len(new_signal) and adj != channel:
                arr_adj = np.asarray(new_signal[adj], dtype=np.float64)
                arr_adj[start:end] += ramp * DRIFT_ADJ_AMPLITUDE
                new_signal[adj] = arr_adj.tolist()
    elif anomaly_type == 'dropout':
        arr = np.asarray(new_signal[channel], dtype=np.float64)
        arr[start:end] = 0.0
        new_signal[channel] = arr.tolist()
    return new_signal

def _generate_normal_signal(n_channels: int, length: int, rng: np.random.Generator) -> list[list[float]]:
    """Generates a clean multi-channel physiological-like signal composed of sinusoidal
    components with amplitude modulation, correlated noise, and minor artifacts.

    Returns a plain Python list of lists of float — no numpy arrays are returned;
    any internal numpy computation is converted before returning.

    Args:
        n_channels: Number of channels.
        length: Number of samples per channel.
        rng: NumPy random Generator for reproducibility.

    Returns:
        list[list[float]]: shape (n_channels, length), each element a Python list
        of float values."""
    t = np.arange(length, dtype=np.float64)
    signal: list[list[float]] = []
    for ch in range(n_channels):
        base_freq = 1.0 + 0.5 * ch
        amplitude = 0.8 + 0.3 * np.sin(2.0 * np.pi * 0.05 * t + ch * 0.7)
        phase = ch * np.pi / n_channels
        channel_data = amplitude * np.sin(2.0 * np.pi * base_freq * t / length + phase)
        mod_freq = 0.3 + 0.1 * ch
        channel_data *= 1.0 + 0.2 * np.sin(2.0 * np.pi * mod_freq * t / length)
        channel_data += rng.normal(0.0, NOISE_STD, size=length)
        n_artifacts = max(1, int(ARTIFACT_PROPORTION * length))
        art_starts = rng.integers(0, max(1, length - 5), size=n_artifacts)
        for art_start in art_starts:
            end_idx = min(length, int(art_start) + rng.integers(1, 4))
            channel_data[art_start:end_idx] += rng.uniform(0.3, 0.6, size=end_idx - art_start)
        signal.append(channel_data.tolist())
    return signal
