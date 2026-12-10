"""Implements a single robust-z subspace detector using rolling median/MAD residuals on a subset of channels, forming the base learner of the ensemble."""
import numpy as np
from academic_blueprint.parameters import ROLLING_WINDOW, MAD_SCALE_FACTOR, ZSCORE_THRESHOLD, SUBSPACE_FRACTION, N_CHANNELS
_ROLLING_WINDOW: int = ROLLING_WINDOW
_MAD_SCALE_FACTOR: float = MAD_SCALE_FACTOR
_ZSCORE_THRESHOLD: float = ZSCORE_THRESHOLD
_SUBSPACE_FRACTION: float = SUBSPACE_FRACTION
_SUBSPACE_SIZE: int = int(N_CHANNELS * SUBSPACE_FRACTION)

class SubspaceBaseDetector:
    """A robust anomaly detector that operates on a subset of channels, computing rolling median/MAD residuals and normalised robust-z scores per channel within the subspace."""

    def fit(self, signal: list, channel_indices: list) -> None:
        """Fits the detector on the given signal restricted to the specified channel indices. For each selected channel, computes rolling median and rolling MAD over ROLLING_WINDOW samples, storing the resulting residual statistics as the reference distribution. Does not modify the input signal. Calling fit replaces any previously stored statistics. After fitting, the detector is ready to score or predict on any signal."""
        self._channel_indices: list = list(channel_indices)
        self._rolling_medians: dict = {}
        self._rolling_mads: dict = {}
        self._is_fitted: bool = True
        if not signal:
            return
        signal_array = np.asarray(signal, dtype=np.float64)
        n_samples = signal_array.shape[0]
        for idx in channel_indices:
            col = signal_array[:, idx]
            rolling_median = np.empty(n_samples, dtype=np.float64)
            rolling_mad = np.empty(n_samples, dtype=np.float64)
            half = _ROLLING_WINDOW // 2
            for i in range(n_samples):
                start = max(0, i - half)
                end = min(n_samples, i + half + 1)
                chunk = col[start:end]
                med = float(np.median(chunk))
                rolling_median[i] = med
                rolling_mad[i] = float(np.median(np.abs(chunk - med)))
            self._rolling_medians[idx] = rolling_median
            self._rolling_mads[idx] = rolling_mad

    def predict(self, signal: list, channel_indices: list) -> list:
        """Returns a list of binary anomaly labels (0 = normal, 1 = anomalous) of length equal to the number of time samples in signal. For each selected channel, the detector computes residuals against the reference distribution stored during fit, then derives a robust-z score by dividing the absolute residual by (stored MAD * MAD_SCALE_FACTOR). A time point is labelled anomalous if the robust-z exceeds ZSCORE_THRESHOLD. The final per-sample label is the logical OR across all channels in the subspace: a sample is anomalous if any channel flags it. Returns a list of int with values in {0, 1}. If the signal is empty, returns an empty list. The detector must have been fitted before calling this method."""
        if not signal:
            return []
        signal_array = np.asarray(signal, dtype=np.float64)
        n_samples = signal_array.shape[0]
        combined = np.zeros(n_samples, dtype=bool)
        for idx in channel_indices:
            if idx not in self._rolling_medians or idx not in self._rolling_mads:
                continue
            col = signal_array[:, idx]
            stored_medians = self._rolling_medians[idx]
            stored_mads = self._rolling_mads[idx]
            ref_len = min(len(stored_medians), n_samples)
            residuals = np.abs(col[:ref_len] - stored_medians[:ref_len])
            mads = stored_mads[:ref_len]
            denominators = mads * _MAD_SCALE_FACTOR
            robust_z = np.zeros(ref_len, dtype=np.float64)
            mask = denominators > 0.0
            robust_z[mask] = residuals[mask] / denominators[mask]
            channel_labels = np.zeros(n_samples, dtype=bool)
            channel_labels[:ref_len] = robust_z > _ZSCORE_THRESHOLD
            combined = combined | channel_labels
        return combined.astype(int).tolist()

    def score(self, signal: list, channel_indices: list) -> list:
        """Returns a list of continuous anomaly scores (floats in [0, inf)) of length equal to the number of time samples in signal. For each selected channel, the detector computes residuals against the reference distribution stored during fit and derives a robust-z score by dividing the absolute residual by (stored MAD * MAD_SCALE_FACTOR). The final per-sample score is the maximum robust-z across all channels in the subspace, so that the score reflects the strongest deviation observed in any subspace channel at that time point. Higher values indicate stronger anomalousness. Returns a list of float. If the signal is empty, returns an empty list. The detector must have been fitted before calling this method. The scores are unbounded above and are suitable for threshold-independent metrics such as AUC-ROC or for downstream ensemble weighting."""
        if not signal:
            return []
        signal_array = np.asarray(signal, dtype=np.float64)
        n_samples = signal_array.shape[0]
        max_scores = np.zeros(n_samples, dtype=np.float64)
        for idx in channel_indices:
            if idx not in self._rolling_medians or idx not in self._rolling_mads:
                continue
            col = signal_array[:, idx]
            stored_medians = self._rolling_medians[idx]
            stored_mads = self._rolling_mads[idx]
            ref_len = min(len(stored_medians), n_samples)
            residuals = np.abs(col[:ref_len] - stored_medians[:ref_len])
            mads = stored_mads[:ref_len]
            denominators = mads * _MAD_SCALE_FACTOR
            robust_z = np.zeros(ref_len, dtype=np.float64)
            mask = denominators > 0.0
            robust_z[mask] = residuals[mask] / denominators[mask]
            max_scores[:ref_len] = np.maximum(max_scores[:ref_len], robust_z)
        return max_scores.tolist()

def _rolling_mad(data: np.ndarray, window: int) -> np.ndarray:
    """Computes rolling median absolute deviation of *data* over *window* samples.

    Args:
        data: One-dimensional array of signal values.
        window: Size of the rolling window.

    Returns:
        Array of the same length as *data* containing the rolling MAD
        at each position.
    """
    n = len(data)
    half = window // 2
    mad = np.empty(n, dtype=np.float64)
    for i in range(n):
        start = max(0, i - half)
        end = min(n, i + half + 1)
        chunk = data[start:end]
        med = np.median(chunk)
        mad[i] = np.median(np.abs(chunk - med))
    return mad
