"""Implements a static 1D Z-score anomaly detection baseline based on rolling window statistics."""
from academic_blueprint.parameters import ENVELOPE_WINDOW, Z_THRESHOLD

class ZScoreDetector:
    """A static anomaly detector that identifies outliers in a 1D signal based on Z-score statistics calculated over a rolling window."""
    window: int
    threshold: float

    def __init__(self, window: int=ENVELOPE_WINDOW, threshold: float=Z_THRESHOLD) -> None:
        """Initializes the detector with a rolling window size and a Z-score threshold. The rolling window and threshold are stored as instance attributes. Defaults to the global constants ENVELOPE_WINDOW and Z_THRESHOLD. Two calls with the same parameters produce identical detectors."""
        self.window: int = window
        self.threshold: float = threshold

    def predict(self, signal: list[float]) -> list[bool]:
        """Applies the Z-score anomaly detection algorithm to a 1D signal. For each time step, the Z-score is calculated relative to the mean and standard deviation of the previous `window` samples. Returns a boolean list of the same length as `signal`, where True indicates an anomaly (|Z-score| > threshold) and False indicates normal. For the first `window` time steps (insufficient history), the value is treated as normal (False). If the signal is empty, returns an empty list. If the standard deviation is zero, Z-score is treated as 0.0."""
        n = len(signal)
        if n == 0:
            return []
        predictions = [False] * n
        for i in range(self.window, n):
            window_samples = signal[i - self.window:i]
            mean = sum(window_samples) / self.window
            variance = sum(((x - mean) ** 2 for x in window_samples)) / self.window
            std = variance ** 0.5
            if std == 0.0:
                z = 0.0
            else:
                z = (signal[i] - mean) / std
            if abs(z) > self.threshold:
                predictions[i] = True
        return predictions
