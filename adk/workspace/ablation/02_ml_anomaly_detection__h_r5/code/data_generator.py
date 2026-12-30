"""Generate multivariate synthetic physiological telemetry with controlled seasonality and inter-channel correlations, inject anomalies of known types at known time locations, and return the data matrix alongside a binary ground-truth anomaly mask."""
import numpy as np
from parameters import ANOMALY_TYPE_LEVELS, N_CHANNELS, TIMESTEPS, ANOMALY_RATIO, SIGNAL_TRAIN_RATIO, ECG_FREQ, PPG_FREQ, RESP_FREQ, TEMP_DRIFT, BASE_NOISE_STD, SHARED_WALK_WEIGHT, POINT_ANOMALY_STD_MULT, CONTEXTUAL_ANOMALY_DURATION, CONTEXTUAL_ANOMALY_STD_MULT, COLLECTIVE_MIN_SPREAD
_SHARED_WALK_WEIGHT: float = SHARED_WALK_WEIGHT

def generate_dataset(seed: int, anomaly_type: str, subspace_fraction: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Generate a complete synthetic dataset by composing signal generation and anomaly injection.

    Splits the timesteps into a train portion (first ``TIMESTEPS * SIGNAL_TRAIN_RATIO`` steps,
    anomaly-free) and a test portion (the remaining steps).  Generates the multichannel signal
    via ``generate_multichannel_signal``, splits it, injects anomalies into the test portion
    via ``inject_anomalies``, and returns a 3-tuple:
    ``(train_data, test_data, test_ground_truth)``.

    ``train_data`` has shape ``(train_length, N_CHANNELS)`` and is anomaly-free.
    ``test_data`` has shape ``(test_length, N_CHANNELS)`` and contains injected anomalies.
    ``test_ground_truth`` is a 1-D int array of shape ``(test_length,)`` with 0 for normal
    and 1 for anomalous timesteps.

    ``anomaly_type`` must be one of the values in ``ANOMALY_TYPE_LEVELS``.
    ``subspace_fraction`` controls the fraction of channels affected by anomalies (only used
    by collective type; ignored for point and contextual).  Two calls with the same seed,
    ``anomaly_type`` and ``subspace_fraction`` return identical results.  Edge case: if
    ``TIMESTEPS`` is very small (smoke overrides), the split still guarantees at least one
    timestep in each portion.
    """
    train_length = max(1, int(TIMESTEPS * SIGNAL_TRAIN_RATIO))
    test_length = TIMESTEPS - train_length
    total_length = train_length + test_length
    signal = generate_multichannel_signal(seed, N_CHANNELS, total_length)
    train_data = signal[:train_length, :]
    test_signal = signal[train_length:, :]
    test_ground_truth = np.zeros(test_length, dtype=int)
    test_data, test_ground_truth = inject_anomalies(test_signal, test_ground_truth, seed, anomaly_type, subspace_fraction)
    return (train_data, test_data, test_ground_truth)

def generate_multichannel_signal(seed: int, n_channels: int, timesteps: int) -> np.ndarray:
    """Generate a clean multivariate physiological signal.

    Generates an ``n_channels``-channel signal mimicking ECG, PPG, SpO2, RR interval,
    temperature, respiration, stroke volume, and MAP.  Returns a float64 array of shape
    ``(timesteps, n_channels)``.  Each channel has a physiologically plausible base frequency:
    ECG (ch 0) at ``ECG_FREQ`` with sharp peaks, PPG (ch 1) at ``PPG_FREQ`` with smooth
    pulses, respiration (ch 2) at ``RESP_FREQ``, temperature (ch 3) with slow linear drift
    at ``TEMP_DRIFT``, and remaining channels (4-7) with mixed sinusoidal components.
    Inter-channel correlations are introduced via a shared low-frequency random walk
    component (weight ``_SHARED_WALK_WEIGHT``) added to all channels.  Gaussian noise with
    std ``BASE_NOISE_STD`` per channel is added.  The seed parameter ensures reproducibility.
    Supports ``n_channels`` from 4 to 12; channels beyond 8 reuse frequency patterns from
    the first 8.  Edge case: ``timesteps`` must be >= 2.
    """
    rng = np.random.default_rng(seed)
    t = np.arange(timesteps, dtype=np.float64)
    shared_walk = _random_walk(rng, timesteps, scale=1.0) * _SHARED_WALK_WEIGHT
    signal = np.empty((timesteps, n_channels), dtype=np.float64)
    for ch in range(n_channels):
        base_ch = ch % 8
        channel_data = np.empty(timesteps, dtype=np.float64)
        if base_ch == 0:
            phase = 2.0 * np.pi * ECG_FREQ * t / timesteps
            channel_data = np.maximum(np.cos(phase), 0.0) ** 4
        elif base_ch == 1:
            phase = 2.0 * np.pi * PPG_FREQ * t / timesteps
            channel_data = np.sin(phase)
        elif base_ch == 2:
            phase = 2.0 * np.pi * RESP_FREQ * t / timesteps
            channel_data = np.sin(phase)
        elif base_ch == 3:
            channel_data = TEMP_DRIFT * t
        else:
            phase1 = 2.0 * np.pi * (ECG_FREQ * (1.0 + 0.1 * (base_ch - 4))) * t / timesteps
            phase2 = 2.0 * np.pi * (PPG_FREQ * (1.0 + 0.15 * (base_ch - 4))) * t / timesteps
            channel_data = 0.6 * np.sin(phase1) + 0.4 * np.cos(phase2)
        signal[:, ch] = channel_data
    signal += shared_walk[:, np.newaxis]
    noise = rng.normal(0.0, BASE_NOISE_STD, size=(timesteps, n_channels))
    signal += noise
    return signal

def inject_anomalies(data: np.ndarray, ground_truth: np.ndarray, seed: int, anomaly_type: str, subspace_fraction: float) -> tuple[np.ndarray, np.ndarray]:
    """Inject anomalies of the specified type into data and update the ground_truth mask.

    ``data`` is a float64 array of shape ``(n_timesteps, n_channels)`` to be modified (a copy
    is returned).  ``ground_truth`` is a 1-D int array of shape ``(n_timesteps,)`` initialized
    to 0, updated to 1 at anomalous timesteps.  Returns a 2-tuple ``(modified_data,
    modified_ground_truth)``.  ``anomaly_type`` must be one of ``ANOMALY_TYPE_LEVELS``;
    an unrecognized value raises ``ValueError``.  ``subspace_fraction`` is a float in
    ``(0, 1]``; only used by ``'collective'``.
    """
    rng = np.random.default_rng(seed)
    modified_data = data.copy()
    modified_ground_truth = ground_truth.copy()
    n_timesteps, n_channels = modified_data.shape
    if anomaly_type not in ANOMALY_TYPE_LEVELS:
        raise ValueError(f'Unknown anomaly_type: {anomaly_type!r}. Must be one of {ANOMALY_TYPE_LEVELS}.')
    n_anomaly_timesteps = max(1, int(ANOMALY_RATIO * n_timesteps))
    channel_stds = np.std(modified_data, axis=0)
    channel_stds = np.where(channel_stds < 1e-08, 1.0, channel_stds)
    if anomaly_type == 'point':
        modified_data, modified_ground_truth = _inject_point_anomalies(rng, modified_data, modified_ground_truth, n_anomaly_timesteps, n_timesteps, n_channels, channel_stds)
    elif anomaly_type == 'contextual':
        modified_data, modified_ground_truth = _inject_contextual_anomalies(rng, modified_data, modified_ground_truth, n_anomaly_timesteps, n_timesteps, n_channels, channel_stds)
    else:
        modified_data, modified_ground_truth = _inject_collective_anomalies(rng, modified_data, modified_ground_truth, n_anomaly_timesteps, n_timesteps, n_channels, channel_stds, subspace_fraction)
    return (modified_data, modified_ground_truth)

def _random_walk(rng: np.random.Generator, length: int, scale: float=_SHARED_WALK_WEIGHT) -> np.ndarray:
    """Generate a shared low-frequency random walk component of the given length.

    Accumulates small Gaussian increments (standard deviation ``scale``) and subtracts
    the mean so the resulting series has zero mean.  This component is added to all
    channels to introduce inter-channel correlations.
    """
    increments = rng.normal(0.0, scale, size=length)
    walk = np.cumsum(increments)
    return walk - np.mean(walk)

def _inject_point_anomalies(rng: np.random.Generator, data: np.ndarray, ground_truth: np.ndarray, n_anomalies: int, n_timesteps: int, n_channels: int, channel_stds: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Inject single-timestep spike anomalies at random channels and timesteps."""
    for _ in range(n_anomalies):
        t = rng.integers(0, n_timesteps)
        ch = rng.integers(0, n_channels)
        direction = rng.choice([-1.0, 1.0])
        data[t, ch] += direction * POINT_ANOMALY_STD_MULT * channel_stds[ch]
        ground_truth[t] = 1
    return (data, ground_truth)

def _inject_contextual_anomalies(rng: np.random.Generator, data: np.ndarray, ground_truth: np.ndarray, n_anomalies: int, n_timesteps: int, n_channels: int, channel_stds: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Inject short segments of consecutive anomalous timesteps in random channels."""
    duration = min(CONTEXTUAL_ANOMALY_DURATION, n_timesteps)
    n_segments = max(1, n_anomalies // duration)
    remaining = n_anomalies - n_segments * duration
    for _ in range(n_segments):
        start = rng.integers(0, n_timesteps - duration + 1)
        ch = rng.integers(0, n_channels)
        offset = rng.uniform(-1.0, 1.0) * CONTEXTUAL_ANOMALY_STD_MULT * channel_stds[ch]
        data[start:start + duration, ch] += offset
        ground_truth[start:start + duration] = 1
    if remaining > 0:
        start = rng.integers(0, n_timesteps - remaining + 1)
        ch = rng.integers(0, n_channels)
        offset = rng.uniform(-1.0, 1.0) * CONTEXTUAL_ANOMALY_STD_MULT * channel_stds[ch]
        data[start:start + remaining, ch] += offset
        ground_truth[start:start + remaining] = 1
    return (data, ground_truth)

def _inject_collective_anomalies(rng: np.random.Generator, data: np.ndarray, ground_truth: np.ndarray, n_anomalies: int, n_timesteps: int, n_channels: int, channel_stds: np.ndarray, subspace_fraction: float) -> tuple[np.ndarray, np.ndarray]:
    """Inject simultaneous correlated anomalies across a subset of channels at overlapping time windows."""
    from parameters import WINDOW_OVERLAP_FRACTION as _WINDOW_OVERLAP_FRACTION
    n_affected = max(COLLECTIVE_MIN_SPREAD, int(n_channels * subspace_fraction))
    n_affected = min(n_affected, n_channels)
    window_duration = max(1, n_anomalies // n_affected)
    window_duration = min(window_duration, n_timesteps)
    n_windows = max(1, n_anomalies // window_duration)
    overlap = max(1, int(window_duration * _WINDOW_OVERLAP_FRACTION))
    for i in range(n_windows):
        if i == 0:
            start: int = int(rng.integers(0, max(1, n_timesteps - window_duration + 1)))
        else:
            prev_end: int = start + window_duration
            lo: int = max(0, prev_end - overlap)
            hi: int = min(n_timesteps - window_duration + 1, start + overlap)
            if hi > lo:
                start = int(rng.integers(lo, hi))
            else:
                start = int(rng.integers(0, max(1, n_timesteps - window_duration + 1)))
        affected_channels = rng.choice(n_channels, size=n_affected, replace=False)
        shared_direction = rng.uniform(-1.0, 1.0)
        aggregate_std = float(np.mean(channel_stds[affected_channels]))
        magnitude = shared_direction * CONTEXTUAL_ANOMALY_STD_MULT * aggregate_std
        for ch in affected_channels:
            data[start:start + window_duration, ch] += magnitude
            ground_truth[start:start + window_duration] = 1
    return (data, ground_truth)
