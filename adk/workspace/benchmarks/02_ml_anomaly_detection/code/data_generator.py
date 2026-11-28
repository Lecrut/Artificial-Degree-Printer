"""Module responsible for generating synthetic multi-channel physiological telemetry data with injected anomalies and corresponding ground-truth masks."""
import numpy as np
from params import CHANNEL_COUNT, SEQUENCE_LENGTH, NORMAL_MEAN, NORMAL_STD, NOISE_STD, ANOMALY_RATE, ANOMALY_MAGNITUDE

def generate_signal(random_state: int) -> tuple[np.ndarray, np.ndarray]:
    """Generates synthetic physiological telemetry data and a ground-truth anomaly mask.

    The signal is a 2D array with shape (CHANNEL_COUNT, SEQUENCE_LENGTH). Each row represents one channel. The base signal is generated from a Gaussian distribution defined by NORMAL_MEAN and NORMAL_STD, to which Gaussian noise with standard deviation NOISE_STD is added. Anomalies are injected at random time steps across channels based on ANOMALY_RATE and scaled by ANOMALY_MAGNITUDE.

    Returns:
        A tuple (signal, gt_mask):
        - signal: np.ndarray of shape (CHANNEL_COUNT, SEQUENCE_LENGTH) containing the noisy telemetry data. The first dimension is channels, the second is time steps.
        - gt_mask: np.ndarray of boolean type with shape (CHANNEL_COUNT, SEQUENCE_LENGTH). True indicates an anomaly was injected at that specific channel and time step; False indicates normal operation."""
    rng = np.random.default_rng(random_state)
    
    # Generate base signal with noise
    # Shape: (CHANNEL_COUNT, SEQUENCE_LENGTH)
    signal: np.ndarray = rng.normal(NORMAL_MEAN, NORMAL_STD, size=(CHANNEL_COUNT, SEQUENCE_LENGTH)) + rng.normal(0, NOISE_STD, size=(CHANNEL_COUNT, SEQUENCE_LENGTH))
    
    # Generate ground truth anomaly mask
    gt_mask: np.ndarray = rng.random(size=(CHANNEL_COUNT, SEQUENCE_LENGTH)) < ANOMALY_RATE
    
    # Inject anomalies based on ground truth mask
    signal[gt_mask] += rng.normal(0, ANOMALY_MAGNITUDE, size=np.sum(gt_mask))
    
    return (signal, gt_mask)
