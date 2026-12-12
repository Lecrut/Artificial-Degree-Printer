"""Generate synthetic multi-channel physiological telemetry with injected point and contextual anomalies whose positions are known as ground-truth labels."""
import numpy as np
from parameters import N_CHANNELS, N_TEST_SAMPLES, CHANNEL_NAMES, SIGNAL_FREQ_HZ, ANOMALY_TYPES, ANOMALY_PROPORTION
_ANOMALY_BASELINES: dict = {'HR': 75.0, 'SpO2': 97.0, 'RR': 16.0, 'Temperature': 36.8, 'TAW': 12.0}
_ANOMALY_STD_FACTORS: dict = {'HR': 12.0, 'SpO2': 2.0, 'RR': 4.0, 'Temperature': 0.4, 'TAW': 5.0}
_POINT_ANOMALY_MAGNITUDE: float = 4.0
_CONTEXTUAL_ANOMALY_WIDTH: int = 20
_BASE_NOISE_STD: float = 0.5
_DRIFT_AMPLITUDE: float = 2.0
_N_HARMONICS: int = 3

def generate_signals(seed: int, contamination_ratio: float) -> tuple[np.ndarray, np.ndarray]:
    """Generate synthetic multi-channel physiological telemetry without anomalies and return a tuple of two numpy arrays. The first array (signals) has shape (N_TEST_SAMPLES, N_CHANNELS) with dtype float64, representing time-aligned channel samples ordered by CHANNEL_NAMES. The second array (y_true) has shape (N_TEST_SAMPLES,) with dtype int, all zeros (no anomaly labels when no anomalies are injected). Each channel is constructed from deterministic periodic components (a sum of _N_HARMONICS sinusoids at channel-specific frequencies derived from SIGNAL_FREQ_HZ and CHANNEL_NAMES), linear drift, and additive Gaussian noise scaled by _BASE_NOISE_STD. The same seed and contamination_ratio always produce identical signals (deterministic). An empty or degenerate contamination_ratio (e.g. 0.0) still produces the full N_TEST_SAMPLES-length baseline signal without anomalies. Channel-specific baseline levels and noise scales are derived internally from the channel name so that each channel has physiologically plausible amplitude and variance."""
    n_samples: int = N_TEST_SAMPLES
    n_channels: int = N_CHANNELS
    n_harmonics: int = _N_HARMONICS
    rng = np.random.default_rng(seed)
    t = np.arange(n_samples, dtype=np.float64) / SIGNAL_FREQ_HZ
    signals = np.empty((n_samples, n_channels), dtype=np.float64)
    phase_offsets = _channel_phase_offsets(n_channels)
    drift_rates = _channel_drift_rates(n_channels)
    for ch_idx, ch_name in enumerate(CHANNEL_NAMES):
        baseline = _ANOMALY_BASELINES[ch_name]
        noise_std = _ANOMALY_STD_FACTORS[ch_name] * _BASE_NOISE_STD
        channel = np.full(n_samples, baseline, dtype=np.float64)
        for k in range(1, n_harmonics + 1):
            freq_k = k * SIGNAL_FREQ_HZ / (n_channels + 1)
            amplitude = noise_std * 0.5 / k
            channel += amplitude * np.sin(2.0 * np.pi * freq_k * t + phase_offsets[ch_idx] + k * 0.1)
        channel += drift_rates[ch_idx] * t / float(n_samples)
        channel += rng.normal(0.0, noise_std, size=n_samples)
        signals[:, ch_idx] = channel
    y_true = np.zeros(n_samples, dtype=int)
    return (signals, y_true)

def generate_with_anomalies(seed: int, contamination_ratio: float=ANOMALY_PROPORTION) -> tuple[np.ndarray, np.ndarray]:
    """Generate synthetic multi-channel physiological telemetry with injected anomalies at known positions and return a tuple of two numpy arrays. The first array (signals) has shape (N_TEST_SAMPLES, N_CHANNELS) with dtype float64. The second array (y_true) has shape (N_TEST_SAMPLES,) with dtype int: 0 for normal samples, 1 for samples containing an injected anomaly. Approximately round(N_TEST_SAMPLES * contamination_ratio) samples are flagged as anomalous (1 in y_true). Two anomaly types from ANOMALY_TYPES are injected: 'point' anomalies add a single large spike (_POINT_ANOMALY_MAGNITUDE standard deviations of the channel's baseline noise) at one random time index on one random channel; 'contextual' anomalies create a sustained segment of _CONTEXTUAL_ANOMALY_WIDTH samples where the signal deviates from its local baseline, applied to one random channel. Anomaly positions (time index and channel) are chosen uniformly at random using a seeded RNG. The underlying clean signal is identical to what generate_signals(seed, contamination_ratio) would produce (same seed yields the same baseline). The same seed and contamination_ratio always produce identical output (deterministic). When contamination_ratio is 0.0, all y_true values are 0 and no anomalies are injected."""
    signals, y_true = generate_signals(seed, contamination_ratio)
    n_samples: int = signals.shape[0]
    n_channels: int = signals.shape[1]
    n_anomalies: int = int(round(n_samples * contamination_ratio))
    if n_anomalies == 0:
        return (signals, y_true)
    rng = np.random.default_rng(seed)
    _ = rng.integers(0, n_samples)
    point_type: str = 'point'
    contextual_type: str = 'contextual'
    samples_per_point: int = 1
    samples_per_contextual: int = _CONTEXTUAL_ANOMALY_WIDTH
    for i in range(n_anomalies):
        anomaly_type: str = ANOMALY_TYPES[i % len(ANOMALY_TYPES)]
        ch_idx: int = int(rng.integers(0, n_channels))
        ch_name: str = CHANNEL_NAMES[ch_idx]
        noise_std: float = _ANOMALY_STD_FACTORS[ch_name] * _BASE_NOISE_STD
        if anomaly_type == point_type:
            t_idx: int = int(rng.integers(0, n_samples))
            signals[t_idx, ch_idx] += _POINT_ANOMALY_MAGNITUDE * noise_std
            # Sample-level label: any channel perturbation flags the sample as anomalous
            y_true[t_idx] = 1
        elif anomaly_type == contextual_type:
            start: int = int(rng.integers(0, max(1, n_samples - samples_per_contextual + 1)))
            end: int = min(start + samples_per_contextual, n_samples)
            offset: float = _POINT_ANOMALY_MAGNITUDE * noise_std
            signals[start:end, ch_idx] += offset
            # Sample-level label: y_true is 1-D of shape (N_TEST_SAMPLES,); a sample
            # is flagged anomalous if any channel is perturbed within that sample.
            y_true[start:end] = 1
    return (signals, y_true)

def _channel_phase_offsets(n_channels: int) -> np.ndarray:
    """Compute channel-specific phase offsets distributed uniformly in [0, 2*pi)."""
    return np.linspace(0.0, 2.0 * np.pi, n_channels, endpoint=False, dtype=np.float64)

def _channel_drift_rates(n_channels: int) -> np.ndarray:
    """Compute channel-specific linear drift rates scaled from _DRIFT_AMPLITUDE."""
    return np.linspace(-_DRIFT_AMPLITUDE, _DRIFT_AMPLITUDE, n_channels, dtype=np.float64)
