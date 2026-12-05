"""Module for generating synthetic multi-channel physiological time series with injected anomalies."""
import numpy as np
from parameters import N_CHANNELS, N_SAMPLES, ANOMALY_RATE, ANOMALY_MAGNITUDE

# Signal generation constants
T_SPAN: float = 4.0
FREQ_STEP: float = 0.5
AMP_BASE: float = 1.0
AMP_RANGE: float = 0.2
NOISE_STD: float = 0.1


def generate_dataset(seed: int) -> dict:
    """Generates a synthetic multi-channel physiological telemetry dataset with injected anomalies. Returns a dictionary with keys 'data' (a NumPy array of shape (N_SAMPLES, N_CHANNELS) containing the physiological signal, where anomalies are injected as magnitude spikes) and 'anomaly_positions' (a 1D NumPy array of integer indices marking the time steps where anomalies were injected). The generation is deterministic for a given seed: two calls with the same seed return identical arrays and positions."""
    rng = np.random.default_rng(seed)
    
    # Generate baseline physiological signals using a combination of sine waves and noise
    # to simulate realistic physiological rhythms (e.g., heart rate, respiration, etc.)
    t = np.linspace(0, T_SPAN * np.pi, N_SAMPLES)
    
    data = np.zeros((N_SAMPLES, N_CHANNELS), dtype=np.float64)
    
    for i in range(N_CHANNELS):
        # Each channel has a unique frequency and phase to simulate different physiological channels
        base_freq = 1.0 + FREQ_STEP * i
        phase = rng.uniform(0, 2 * np.pi)
        amplitude = AMP_BASE + AMP_RANGE * rng.uniform(0, 1)
        
        signal = amplitude * np.sin(base_freq * t + phase)
        noise = rng.normal(0, NOISE_STD, N_SAMPLES)
        data[:, i] = signal + noise
    
    # Determine number of anomalies to inject
    n_anomalies = int(N_SAMPLES * ANOMALY_RATE)
    
    # Select unique time steps for anomalies
    anomaly_positions = rng.choice(N_SAMPLES, size=n_anomalies, replace=False)
    anomaly_positions.sort()
    
    # Inject anomalies as magnitude spikes
    for pos in anomaly_positions:
        # Select a random subset of channels to be affected by this anomaly
        n_affected = rng.integers(1, N_CHANNELS + 1)
        affected_channels = rng.choice(N_CHANNELS, size=n_affected, replace=False)
        
        # Add positive or negative spike with ANOMALY_MAGNITUDE
        sign = rng.choice([-1, 1])
        data[pos, affected_channels] += sign * ANOMALY_MAGNITUDE
    
    return {
        'data': data,
        'anomaly_positions': anomaly_positions
    }
