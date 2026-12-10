"""Implements the TRACE-C baseline: a rank-calibrated relational anomaly detector that computes rolling median/MAD residuals per channel, calibrates them through discretised empirical CDF rank-calibration bins, and produces a fused cross-channel anomaly score using per-timestep relational consistency weighting."""
import numpy as np
from academic_blueprint.parameters import N_CHANNELS, ZSCORE_THRESHOLD, ROLLING_WINDOW, MAD_SCALE_FACTOR, RANK_CALIBRATION_BINS, RELATIONAL_WEIGHT_FLOOR, CALIBRATED_THRESHOLD

class RankCalibratedDetector:
    """A rank-calibrated relational anomaly detector (TRACE-C baseline) that calibrates per-channel rolling MAD residuals through discretised empirical CDF bins and fuses cross-channel scores with per-timestep relational consistency weighting. The decision threshold for binary predictions is imported as CALIBRATED_THRESHOLD from the parameters module."""
    threshold: float = CALIBRATED_THRESHOLD

    def fit(self, train_signal: list) -> None:
        """Fit the detector on a (possibly contaminated) training signal.

        Args:
            train_signal: A list of N_CHANNELS lists, each of length SIGNAL_LENGTH, representing multi-channel time-series data.

        The method computes rolling median/MAD residuals for each channel on the training data, builds a pooled empirical CDF from the absolute residual distribution across all channels, and stores rank-calibration bin boundaries for use during scoring. The training signal may contain anomalous segments (contamination); the robust MAD-based approach mitigates their influence."""
        self._fitted = True
        self._centers: list = []
        self._scaled_mads: list = []
        per_channel_abs_res: list = []
        for ch in range(N_CHANNELS):
            signal = np.asarray(train_signal[ch], dtype=np.float64)
            center, scaled_mad, residuals = _rolling_residuals(signal)
            self._centers.append(center)
            self._scaled_mads.append(scaled_mad)
            per_channel_abs_res.append(np.abs(residuals))
        pooled_abs_res = np.concatenate(per_channel_abs_res)
        quantiles = np.linspace(0.0, 1.0, RANK_CALIBRATION_BINS + 1)
        pooled_edges = np.quantile(pooled_abs_res, quantiles)
        self._bin_edges: list = [pooled_edges.copy() for _ in range(N_CHANNELS)]

    def predict(self, test_signal: list) -> list:
        """Return binary anomaly labels for the test signal.

    Args:
        test_signal: A list of N_CHANNELS lists, each of length SIGNAL_LENGTH.

    Returns:
        A list of ints (0 or 1) of length SIGNAL_LENGTH. A value of 1 indicates an anomaly at that timestep. The decision is made by comparing the fused cross-channel anomaly score at each timestep against CALIBRATED_THRESHOLD (imported from the parameters module). Labels are 0 everywhere if the detector has not been fitted (fit called before predict)."""
        if not getattr(self, '_fitted', False):
            n = len(test_signal[0])
            return [0] * n
        scores = self.score(test_signal)
        return [1 if s > self.threshold else 0 for s in scores]

    def score(self, test_signal: list) -> list:
        """Return continuous anomaly scores for each timestep in the test signal.

    Args:
        test_signal: A list of N_CHANNELS lists, each of length SIGNAL_LENGTH.

    Returns:
        A list of floats of length SIGNAL_LENGTH. Each value is in [0, 1] and represents the fused cross-channel anomaly score at that timestep, computed by weighting each channel's rank-calibrated score by its per-timestep relational consistency (agreement with other channels). Scores near 0 indicate normal behaviour; scores near 1 indicate likely anomalies. Calling score before fit raises an error or returns zeros."""
        if not getattr(self, '_fitted', False):
            return [0.0] * len(test_signal[0])
        n = len(test_signal[0])
        bin_width = 1.0 / RANK_CALIBRATION_BINS
        calibrated = np.zeros((N_CHANNELS, n), dtype=np.float64)
        for ch in range(N_CHANNELS):
            signal = np.asarray(test_signal[ch], dtype=np.float64)
            _, _, residuals = _rolling_residuals(signal)
            abs_res = np.abs(residuals)
            idx = np.clip(np.searchsorted(self._bin_edges[ch], abs_res, side='right') - 1, 0, RANK_CALIBRATION_BINS - 1)
            calibrated[ch] = (idx + 0.5) * bin_width
        binary_flags = calibrated > 0.5
        votes = binary_flags.sum(axis=0).astype(np.float64)
        weights = np.maximum(votes / N_CHANNELS, RELATIONAL_WEIGHT_FLOOR)
        mean_score = calibrated.mean(axis=0)
        fused = mean_score * weights
        max_weight = float(weights.max())
        normalised = np.divide(fused, max_weight, out=np.zeros_like(fused), where=max_weight > 0.0)
        return np.clip(normalised, 0.0, 1.0).tolist()

def _rolling_median(signal: np.ndarray, window: int) -> np.ndarray:
    """Compute the rolling median of a 1-D signal over a given window size. Returns an array of the same length as the input signal, where each element is the median of the window centered at that position; edges are handled by expanding the window."""
    n = len(signal)
    half_w = window // 2
    result = np.empty(n, dtype=np.float64)
    for i in range(n):
        lo = max(0, i - half_w)
        hi = min(n, i + half_w + 1)
        result[i] = np.median(signal[lo:hi])
    return result

def _rolling_mad(signal: np.ndarray, window: int) -> np.ndarray:
    """Compute the rolling Median Absolute Deviation (MAD) of a 1-D signal over a given window size. Returns an array of the same length as the input, where each element is the MAD of the window centered at that position; edges are handled by expanding the window."""
    n = len(signal)
    half_w = window // 2
    result = np.empty(n, dtype=np.float64)
    for i in range(n):
        lo = max(0, i - half_w)
        hi = min(n, i + half_w + 1)
        win = signal[lo:hi]
        med = np.median(win)
        result[i] = np.median(np.abs(win - med))
    return result

def _rolling_residuals(signal: np.ndarray) -> tuple:
    """Compute rolling median/MAD residuals for a single channel signal.

    Returns a tuple of three 1-D arrays of the same length as the input:
      (center: rolling median, scaled_mad: rolling MAD multiplied by MAD_SCALE_FACTOR, residuals: (signal - center) / scaled_mad).
    If scaled_mad is zero at a given position, the residual is set to 0.0."""
    center = _rolling_median(signal, ROLLING_WINDOW)
    raw_mad = _rolling_mad(signal, ROLLING_WINDOW)
    scaled_mad = raw_mad * MAD_SCALE_FACTOR
    residuals = np.where(scaled_mad > 0.0, (signal - center) / scaled_mad, 0.0)
    return (center, scaled_mad, residuals)
