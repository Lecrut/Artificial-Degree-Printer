"""Generowanie syntetycznej wielokanałowej telemetrii fizjologicznej (kanały ECG-like, PPG, oddech, SpO2, MAP) z kontrolowanymi anomaliami o znanym położeniu i typie (punktowa, kontekstowa, globalna)."""
import numpy as np
from parameters import ANOMALY_AMPLITUDE_SCALES, MAX_ANOMALY_ATTEMPTS, CHANNEL_SPECS, CONTEXT_ANOMALY_PARAM_RANGE, SPIKE_AMPLITUDE_RANGE, GLOBAL_SHIFT_RANGE, N_ANOMALY_TYPES, ANOMALY_LENGTH_MIN, ANOMALY_LENGTH_MAX

def generate_dataset(n_channels: int, t_length: int, anomaly_ratio: float, anomaly_type: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Generuje jeden zbiór danych syntetycznej wielokanałowej telemetrii fizjologicznej z anomaliemi o znanym położeniu."""
    data = _generate_physiological_signals(n_channels, t_length, rng)
    anomaly_mask = _compute_anomaly_mask(t_length, anomaly_ratio, rng)
    ground_truth = anomaly_mask.astype(np.int64)
    normal_mask = ~anomaly_mask
    if anomaly_type == 0:
        _inject_point_anomaly(data, anomaly_mask, rng, amplitude_scale=ANOMALY_AMPLITUDE_SCALES[0])
    elif anomaly_type == 1:
        _inject_contextual_anomaly(data, anomaly_mask, rng, amplitude_scale=ANOMALY_AMPLITUDE_SCALES[1])
    elif anomaly_type == 2:
        _inject_global_anomaly(data, anomaly_mask, rng, amplitude_scale=ANOMALY_AMPLITUDE_SCALES[2])
    _NORM_EPS = 1e-10
    for ch in range(n_channels):
        if np.any(normal_mask):
            ch_mean = float(np.mean(data[ch, normal_mask]))
            ch_std = float(np.std(data[ch, normal_mask]))
        else:
            ch_mean = float(np.mean(data[ch, :]))
            ch_std = float(np.std(data[ch, :]))
        if ch_std > _NORM_EPS:
            data[ch, :] = (data[ch, :] - ch_mean) / ch_std
        else:
            data[ch, :] = data[ch, :] - ch_mean
    return (data, ground_truth)

def generate_multi_anomaly_dataset(n_channels: int, t_length: int, anomaly_ratio: float, n_types: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Generuje zbiór danych z wieloma typami anomalii jednocześnie."""
    data = _generate_physiological_signals(n_channels, t_length, rng)
    ground_truth = np.zeros(t_length, dtype=np.int64)
    if n_types <= 0 or anomaly_ratio <= 0.0:
        _NORM_EPS = 1e-10
        for ch in range(n_channels):
            ch_mean = float(np.mean(data[ch, :]))
            ch_std = float(np.std(data[ch, :]))
            if ch_std > _NORM_EPS:
                data[ch, :] = (data[ch, :] - ch_mean) / ch_std
            else:
                data[ch, :] = data[ch, :] - ch_mean
        return (data, ground_truth)
    combined_mask = np.zeros(t_length, dtype=bool)
    for i in range(n_types):
        anomaly_type = i % N_ANOMALY_TYPES
        segment_ratio = anomaly_ratio / n_types
        segment_mask = _compute_anomaly_mask(t_length, segment_ratio, rng)
        amplitude_scale = ANOMALY_AMPLITUDE_SCALES.get(anomaly_type, 1.0)
        if anomaly_type == 0:
            _inject_point_anomaly(data, segment_mask, rng, amplitude_scale=amplitude_scale)
        elif anomaly_type == 1:
            _inject_contextual_anomaly(data, segment_mask, rng, amplitude_scale=amplitude_scale)
        elif anomaly_type == 2:
            _inject_global_anomaly(data, segment_mask, rng, amplitude_scale=amplitude_scale)
        combined_mask |= segment_mask
    ground_truth = combined_mask.astype(np.int64)
    normal_mask = ~combined_mask
    _NORM_EPS = 1e-10
    for ch in range(n_channels):
        if np.any(normal_mask):
            ch_mean = float(np.mean(data[ch, normal_mask]))
            ch_std = float(np.std(data[ch, normal_mask]))
        else:
            ch_mean = float(np.mean(data[ch, :]))
            ch_std = float(np.std(data[ch, :]))
        if ch_std > _NORM_EPS:
            data[ch, :] = (data[ch, :] - ch_mean) / ch_std
        else:
            data[ch, :] = data[ch, :] - ch_mean
    return (data, ground_truth)

def _generate_physiological_signals(n_channels: int, t_length: int, rng: np.random.Generator) -> np.ndarray:
    """Generate baseline physiological waveform signals for n_channels over t_length time steps."""
    t = np.arange(t_length, dtype=np.float64)
    data = np.zeros((n_channels, t_length), dtype=np.float64)
    for ch in range(n_channels):
        if ch < len(CHANNEL_SPECS):
            freq_base, freq_mod, amp1, amp2, amp3, noise_std = CHANNEL_SPECS[ch]
        else:
            freq_base = float(rng.uniform(3.0, 12.0))
            freq_mod = float(rng.uniform(1.0, 5.0))
            amp1 = float(rng.uniform(1.0, 4.0))
            amp2 = float(rng.uniform(1.0, 4.0))
            amp3 = float(rng.uniform(1.0, 4.0))
            noise_std = float(rng.uniform(0.3, 1.5))
        phase1 = float(rng.uniform(0, 2.0 * np.pi))
        phase2 = float(rng.uniform(0, 2.0 * np.pi))
        phase3 = float(rng.uniform(0, 2.0 * np.pi))
        signal = amp1 * np.sin(2.0 * np.pi * freq_base * t / t_length + phase1) + amp2 * np.sin(2.0 * np.pi * freq_mod * t / t_length + phase2) + amp3 * np.cos(2.0 * np.pi * (freq_base + freq_mod) * t / t_length + phase3)
        signal += rng.normal(0.0, noise_std, t_length)
        ch_mean = np.mean(signal)
        ch_std = np.std(signal)
        if ch_std > 1e-10:
            signal = (signal - ch_mean) / ch_std
        else:
            signal = signal - ch_mean
        data[ch, :] = signal
    return data

def _compute_anomaly_mask(t_length: int, anomaly_ratio: float, rng: np.random.Generator) -> np.ndarray:
    """Compute a boolean anomaly mask covering approximately anomaly_ratio fraction of interior time steps."""
    mask = np.zeros(t_length, dtype=bool)
    if anomaly_ratio <= 0.0:
        return mask
    target_anomalous = int(round(anomaly_ratio * t_length))
    if target_anomalous <= 0:
        return mask
    covered = 0
    attempts = 0
    while covered < target_anomalous and attempts < MAX_ANOMALY_ATTEMPTS:
        a_len = int(rng.integers(ANOMALY_LENGTH_MIN, ANOMALY_LENGTH_MAX + 1))
        start = int(rng.integers(1, t_length - 1))
        end = min(start + a_len, t_length - 1)
        mask[start:end] = True
        covered = int(np.sum(mask))
        attempts += 1
    return mask

def _inject_point_anomaly(data: np.ndarray, anomaly_mask: np.ndarray, rng: np.random.Generator, amplitude_scale: float) -> None:
    """Inject sharp spike anomalies at anomalous time steps on a random channel for each occurrence."""
    anomaly_indices = np.where(anomaly_mask)[0]
    n_channels = data.shape[0]
    for idx in anomaly_indices:
        ch = int(rng.integers(0, n_channels))
        magnitude = rng.choice([-1.0, 1.0]) * float(rng.uniform(SPIKE_AMPLITUDE_RANGE[0], SPIKE_AMPLITUDE_RANGE[1])) * amplitude_scale
        data[ch, idx] += magnitude

def _inject_contextual_anomaly(data: np.ndarray, anomaly_mask: np.ndarray, rng: np.random.Generator, amplitude_scale: float) -> None:
    """Inject contextual anomalies by altering waveform pattern characteristics across multiple channels in anomalous regions."""
    anomaly_indices = np.where(anomaly_mask)[0]
    n_channels = data.shape[0]
    n_channels_affected = min(n_channels, max(2, n_channels - 1))
    affected = rng.choice(n_channels, size=n_channels_affected, replace=False)
    for idx in anomaly_indices:
        freq_factor = float(rng.uniform(CONTEXT_ANOMALY_PARAM_RANGE['freq_factor'][0], CONTEXT_ANOMALY_PARAM_RANGE['freq_factor'][1]))
        amp_factor = float(rng.uniform(CONTEXT_ANOMALY_PARAM_RANGE['amp_factor'][0], CONTEXT_ANOMALY_PARAM_RANGE['amp_factor'][1]))
        for ch in affected:
            phase_shift = rng.uniform(0.0, 2.0 * np.pi)
            data[ch, idx] = data[ch, idx] * amp_factor + float(rng.uniform(CONTEXT_ANOMALY_PARAM_RANGE['phase_offset_scale'][0], CONTEXT_ANOMALY_PARAM_RANGE['phase_offset_scale'][1])) * np.sin(freq_factor * float(idx) * 0.1 + phase_shift) * amplitude_scale

def _inject_global_anomaly(data: np.ndarray, anomaly_mask: np.ndarray, rng: np.random.Generator, amplitude_scale: float) -> None:
    """Inject global anomalies as constant level shifts on a random subset of channels over anomalous time regions."""
    anomaly_indices = np.where(anomaly_mask)[0]
    if len(anomaly_indices) == 0:
        return
    n_channels = data.shape[0]
    n_channels_shifted = max(1, n_channels // 2)
    channels_to_shift = rng.choice(n_channels, size=n_channels_shifted, replace=False)
    for ch in channels_to_shift:
        shift = float(rng.uniform(GLOBAL_SHIFT_RANGE[0], GLOBAL_SHIFT_RANGE[1])) * float(rng.choice([-1.0, 1.0])) * amplitude_scale
        data[ch, anomaly_indices] += shift
