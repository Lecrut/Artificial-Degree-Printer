"""Implements a static, univariate Z-score anomaly detector for baseline comparison."""
import numpy as np
from parameters import Z_THRESHOLD

class ZScoreDetector:
    """A static univariate detector that computes Z-scores per channel using a training window and flags anomalies exceeding a fixed threshold."""

    def detect(self, data: np.ndarray) -> list[bool]:
        """Detects anomalies in the input data. `data` is a 2D numpy array of shape (N_SAMPLES, N_CHANNELS). For each channel, it computes the mean and standard deviation using the first `TRAIN_WINDOW_SIZE` samples. It then computes the Z-score for all samples in that channel and marks a sample as anomalous if any of its channel Z-scores has an absolute value greater than `Z_THRESHOLD`. Returns a list of booleans of length N_SAMPLES, where `True` indicates an anomaly."""
        from parameters import TRAIN_WINDOW_SIZE, Z_THRESHOLD
        n_samples = data.shape[0]
        is_anomaly = np.zeros(n_samples, dtype=bool)
        for channel in range(data.shape[1]):
            channel_data = data[:, channel]
            window_size = min(TRAIN_WINDOW_SIZE, n_samples)
            train_mean = np.mean(channel_data[:window_size])
            train_std = np.std(channel_data[:window_size])
            if train_std == 0:
                continue
            z_scores = (channel_data - train_mean) / train_std
            channel_anomalies = np.abs(z_scores) > Z_THRESHOLD
            is_anomaly |= channel_anomalies
        return is_anomaly.tolist()
