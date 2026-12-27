"""Generate synthetic multichannel physiological telemetry (heart rate, SpO2, blood pressure, temperature, respiratory rate, ECG leads, MAP, GSR) with realistic temporal correlations and inject ground-truth anomalies of configurable type and position, ensuring all channels remain within physiological bounds without saturation."""
import numpy as np
from typing import Any
import parameters

CHANNEL_NAMES: list[str] = ['heart_rate', 'spo2', 'blood_pressure', 'temperature', 'respiratory_rate', 'ecg_lead_i', 'ecg_lead_ii', 'map_systolic', 'map_diastolic', 'gsr']
CHANNEL_PARAMS: dict[str, dict[str, Any]] = {'heart_rate': {'base': 75.0, 'auto_corr': 0.9, 'noise': 2.0, 'bounds': [40.0, 200.0], 'saturation_threshold': 0.95}, 'spo2': {'base': 97.0, 'auto_corr': 0.95, 'noise': 0.5, 'bounds': [80.0, 100.0], 'saturation_threshold': 0.8}, 'blood_pressure': {'base': 120.0, 'auto_corr': 0.85, 'noise': 5.0, 'bounds': [70.0, 200.0], 'saturation_threshold': 0.95}, 'temperature': {'base': 37.0, 'auto_corr': 0.95, 'noise': 0.1, 'bounds': [34.0, 42.0], 'saturation_threshold': 0.95}, 'respiratory_rate': {'base': 16.0, 'auto_corr': 0.88, 'noise': 1.0, 'bounds': [5.0, 40.0], 'saturation_threshold': 0.95}, 'ecg_lead_i': {'base': 0.5, 'auto_corr': 0.8, 'noise': 0.3, 'bounds': [-2.0, 3.0], 'saturation_threshold': 0.95}, 'ecg_lead_ii': {'base': 0.8, 'auto_corr': 0.8, 'noise': 0.3, 'bounds': [-2.0, 3.0], 'saturation_threshold': 0.95}, 'map_systolic': {'base': 95.0, 'auto_corr': 0.87, 'noise': 4.0, 'bounds': [60.0, 160.0], 'saturation_threshold': 0.95}, 'map_diastolic': {'base': 65.0, 'auto_corr': 0.87, 'noise': 3.0, 'bounds': [40.0, 100.0], 'saturation_threshold': 0.95}, 'gsr': {'base': 5.0, 'auto_corr': 0.92, 'noise': 0.5, 'bounds': [1.0, 15.0], 'saturation_threshold': 0.95}}
CROSS_CHANNEL_CORRELATION: float = 0.3
BOUNDARY_AVOIDANCE_MARGIN: float = 0.02
SPIKE_AMPLITUDE_SIGMAS: float = 5.0
LEVEL_SHIFT_SIGMAS: float = 4.0
OSCILLATION_FREQ_HZ: float = 5.0

_SATURATION_MAX_ITERATIONS: int = 10
_SATURATION_ADJUSTMENT_FACTOR: float = 0.5
_DEGENERATE_SIGNAL_THRESHOLD: float = 1e-06
_DEGENERATE_NOISE_FACTOR: float = 0.5


def _generate_ar1_signal(rng: np.random.Generator, base: float, auto_corr: float,
                         noise_std: float, n_samples: int) -> np.ndarray:
    """Generate a single AR(1) signal of length n_samples."""
    signal = np.zeros(n_samples, dtype=np.float64)
    signal[0] = base + rng.standard_normal() * noise_std
    for t in range(1, n_samples):
        signal[t] = base + auto_corr * (signal[t - 1] - base) + rng.standard_normal() * noise_std
    return signal


def _check_saturation_fraction(signal: np.ndarray, low: float, high: float) -> float:
    """Return the fraction of samples at or beyond the nearest physiological bound."""
    at_low = signal <= low
    at_high = signal >= high
    return float(np.sum(at_low | at_high)) / float(len(signal))


def _adjust_base_inward(base: float, centre: float, factor: float) -> float:
    """Move base toward the centre of the bounds by the given factor."""
    return base + (centre - base) * factor


def generate_normal_data(n_channels: int, n_samples: int, seed: int) -> tuple[np.ndarray, dict[str, Any]]:
    """Generate synthetic multichannel physiological telemetry data without anomalies, guaranteeing that every channel remains strictly within its physiological bounds without saturation. Each of the first n_channels channels (in the order given by CHANNEL_NAMES: heart_rate, spo2, blood_pressure, temperature, respiratory_rate, ecg_lead_i, ecg_lead_ii, map_systolic, map_diastolic, gsr) is produced as a temporally correlated signal using an AR(1) process: x[t] = base + auto_corr * (x[t-1] - base) + N(0, noise), where base, auto_corr and noise are drawn from CHANNEL_PARAMS. A common latent component with weight CROSS_CHANNEL_CORRELATION introduces realistic cross-channel covariance. Before returning, the function enforces non-saturation: for each channel, if the fraction of samples at or beyond the nearest physiological bound exceeds the channel's saturation_threshold (from CHANNEL_PARAMS), the base value is adjusted inward toward the centre of the bounds and the signal is regenerated. After convergence, all values are clipped to the range specified in CHANNEL_PARAMS['bounds'] with an additional inward margin of BOUNDARY_AVOIDANCE_MARGIN times the bound width, ensuring no sample touches the boundary. Returns a tuple of two elements: (1) a numpy array of shape (n_samples, n_channels) with dtype float64 containing the generated signals, and (2) a dict with keys 'channel_names' (list of str, the names of the generated channels), 'n_channels' (int), 'n_samples' (int), 'seed' (int, the seed used), and 'channel_params' (dict, the per-channel generation parameters actually used after any base adjustments). Two calls with the same (n_channels, n_samples, seed) produce identical arrays. If n_channels exceeds len(CHANNEL_NAMES), raises ValueError. If n_samples <= 0, raises ValueError."""
    if n_channels <= 0:
        raise ValueError(f'n_channels must be positive, got {n_channels}')
    if n_channels > len(CHANNEL_NAMES):
        raise ValueError(f'n_channels must not exceed {len(CHANNEL_NAMES)}, got {n_channels}')
    if n_samples <= 0:
        raise ValueError(f'n_samples must be positive, got {n_samples}')
    channel_names: list[str] = list(CHANNEL_NAMES[:n_channels])
    actual_n: int = len(channel_names)
    rng = np.random.default_rng(seed)

    latent = np.zeros(n_samples, dtype=np.float64)
    latent[0] = rng.standard_normal()
    for t in range(1, n_samples):
        latent[t] = CROSS_CHANNEL_CORRELATION * latent[t - 1] + rng.standard_normal()
    latent_std = float(np.std(latent))
    if latent_std > 1e-10:
        latent = latent / latent_std

    channel_params: dict[str, dict[str, Any]] = {}
    data = np.zeros((n_samples, actual_n), dtype=np.float64)

    for ch_idx in range(actual_n):
        ch_name = channel_names[ch_idx]
        params = CHANNEL_PARAMS[ch_name]
        base: float = float(params['base'])
        auto_corr: float = float(params['auto_corr'])
        noise_std: float = float(params['noise'])
        low, high = params['bounds']
        low = float(low)
        high = float(high)
        sat_threshold: float = float(params['saturation_threshold'])
        centre: float = (low + high) / 2.0

        channel_params[ch_name] = {'base': base, 'auto_corr': auto_corr,
                                   'noise': noise_std, 'bounds': [low, high]}

        signal = _generate_ar1_signal(rng, base, auto_corr, noise_std, n_samples)
        signal += CROSS_CHANNEL_CORRELATION * latent

        if float(np.std(signal)) < _DEGENERATE_SIGNAL_THRESHOLD:
            signal += _DEGENERATE_NOISE_FACTOR * noise_std * rng.standard_normal(n_samples)

        for _sat_iter in range(_SATURATION_MAX_ITERATIONS):
            sat_frac = _check_saturation_fraction(signal, low, high)
            if sat_frac <= sat_threshold:
                break
            base = _adjust_base_inward(base, centre, _SATURATION_ADJUSTMENT_FACTOR)
            signal = _generate_ar1_signal(rng, base, auto_corr, noise_std, n_samples)
            signal += CROSS_CHANNEL_CORRELATION * latent

        margin = BOUNDARY_AVOIDANCE_MARGIN * (high - low)
        signal = np.clip(signal, low + margin, high - margin)
        data[:, ch_idx] = signal
        channel_params[ch_name]['base'] = float(np.mean(signal))

    meta: dict[str, Any] = {'channel_names': channel_names, 'n_channels': n_channels,
                            'n_samples': n_samples, 'seed': seed,
                            'channel_params': channel_params}
    return (data, meta)


def inject_anomalies(data: np.ndarray, anomaly_mask: np.ndarray, anomaly_type: str, amplitude: float, seed: int) -> np.ndarray:
    """Inject ground-truth anomalies of the specified type into a copy of ``data``. Does **not** modify the original array; returns a new numpy array of the same shape ``(n_samples, n_channels)`` and dtype ``float64``. ``anomaly_mask`` is a boolean array of shape ``(n_samples,)`` where ``True`` marks the starting index of an anomaly episode; the anomaly is applied over ``parameters.ANOMALY_DURATION`` consecutive samples from each start index (clamped to array length). The ``amplitude`` parameter is a scaling factor whose meaning depends on ``anomaly_type``: for ``'spike'`` it multiplies the per-channel standard deviation of the original data to determine spike magnitude (default scale: ``SPIKE_AMPLITUDE_SIGMAS * std``); for ``'level_shift'`` it multiplies the per-channel standard deviation to determine a sustained level offset; for ``'dropout'`` the amplitude is unused and affected values are replaced by NaN; for ``'oscillation'`` it multiplies the per-channel standard deviation to determine oscillation peak amplitude. Anomaly types: ``'spike'`` — a sudden large deviation (positive or negative, random per episode) lasting ``parameters.ANOMALY_DURATION`` samples; ``'level_shift'`` — a sustained constant offset applied for the full duration; ``'dropout'`` — values replaced by NaN for the full duration; ``'oscillation'`` — a sinusoidal perturbation at ``OSCILLATION_FREQ_HZ`` applied over the duration. Anomalies are applied independently to every channel at each anomaly episode. If ``anomaly_type`` is not in ``parameters.ANOMALY_TYPES``, raises ``ValueError``. If ``anomaly_mask`` has no ``True`` values, returns a copy of ``data`` unmodified. Two calls with the same inputs and seed produce identical output."""
    if anomaly_type not in parameters.ANOMALY_TYPES:
        raise ValueError(f"anomaly_type '{anomaly_type}' is not valid. Must be one of {parameters.ANOMALY_TYPES}")
    result = data.copy()
    if not np.any(anomaly_mask):
        return result
    rng = np.random.default_rng(seed)
    n_samples, n_channels = data.shape
    channel_std = np.std(data, axis=0)
    duration = parameters.ANOMALY_DURATION
    start_indices = np.where(anomaly_mask)[0]
    for start in start_indices:
        end = min(start + duration, n_samples)
        episode_len = end - start
        if anomaly_type == 'spike':
            signs = rng.choice([-1.0, 1.0], size=n_channels)
            magnitudes = SPIKE_AMPLITUDE_SIGMAS * amplitude * channel_std
            result[start:end, :] += signs * magnitudes
        elif anomaly_type == 'level_shift':
            signs = rng.choice([-1.0, 1.0], size=n_channels)
            offsets = LEVEL_SHIFT_SIGMAS * amplitude * channel_std * signs
            result[start:end, :] += offsets
        elif anomaly_type == 'dropout':
            result[start:end, :] = np.nan
        elif anomaly_type == 'oscillation':
            t = np.arange(episode_len, dtype=np.float64)
            oscillation = np.sin(2.0 * np.pi * OSCILLATION_FREQ_HZ * t / n_samples)
            peak_amps = amplitude * channel_std
            result[start:end, :] += oscillation[:, np.newaxis] * peak_amps[np.newaxis, :]
    return result
