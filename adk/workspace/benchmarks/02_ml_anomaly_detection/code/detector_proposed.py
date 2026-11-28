"""Implements the random subspace ensemble anomaly detector by aggregating reconstruction errors from multiple random principal component projections."""
import numpy as np
from params import SUBSPACE_SIZE_RATIO, NUM_EIGEN_DECOMPOSITIONS, Z_THRESHOLD
_MIN_SUBSPACE_DIM: int = 2
_EPSILON: float = 1e-08

def detect_subspace_ensemble(signal: np.ndarray, n_estimators: int) -> np.ndarray:
    """Detects anomalies in multi-channel physiological telemetry data using an ensemble of random subspace projections.

    For each estimator in the ensemble, a random subset of channels is selected based on `SUBSPACE_SIZE_RATIO` from the input `signal`. The signal segment corresponding to this subset is normalized (zero mean, unit variance), projected onto its principal components, reconstructed, and the mean squared reconstruction error per time step is computed.

    If `n_estimators` is less than or equal to 0, a mask of all False is returned. If the input signal has fewer than 2 channels, PCA for subspace selection is undefined for anomaly detection via reconstruction, so a mask of all False is returned.

    The aggregated mean squared errors are binarized into a boolean mask using `Z_THRESHOLD`: time steps with an error greater than or equal to the threshold are flagged as anomalous (True), others as normal (False).

    Arguments:
        signal: A 2D numpy array of shape (num_channels, sequence_length) containing the multi-channel telemetry data.
        n_estimators: The number of random subspaces (estimators) to generate and evaluate. Must be non-negative.

    Returns:
        A boolean numpy array of shape (sequence_length,) indicating predicted anomalies."""
    num_channels, seq_len = signal.shape
    if n_estimators <= 0 or num_channels == 0 or seq_len == 0:
        return np.zeros(seq_len, dtype=bool)
    subspace_size: int = max(_MIN_SUBSPACE_DIM, int(num_channels * SUBSPACE_SIZE_RATIO))
    if subspace_size > num_channels:
        subspace_size = num_channels
    if num_channels == 1:
        return np.zeros(seq_len, dtype=bool)
    reconstruction_errors: np.ndarray = np.zeros((seq_len, n_estimators))
    for i in range(n_estimators):
        rng: np.random.Generator = np.random.default_rng(i)
        indices: np.ndarray = rng.choice(num_channels, size=subspace_size, replace=False)
        subspace_signal: np.ndarray = signal[indices, :]
        mean_vec: np.ndarray = np.mean(subspace_signal, axis=1, keepdims=True)
        var_vec: np.ndarray = np.var(subspace_signal, axis=1, keepdims=True)
        safe_var: np.ndarray = np.where(var_vec < _EPSILON, _EPSILON, var_vec)
        std_vec: np.ndarray = np.sqrt(safe_var)
        normalized_signal: np.ndarray = (subspace_signal - mean_vec) / std_vec
        u, s, vh = np.linalg.svd(normalized_signal, full_matrices=False)
        k: int = min(NUM_EIGEN_DECOMPOSITIONS, subspace_size)
        reconstructed_normalized: np.ndarray = u[:, :k] @ np.diag(s[:k]) @ vh[:k, :]
        errors_subspace: np.ndarray = np.mean((normalized_signal - reconstructed_normalized) ** 2, axis=0)
        reconstruction_errors[:, i] = errors_subspace
    avg_errors: np.ndarray = np.mean(reconstruction_errors, axis=1)
    return avg_errors >= Z_THRESHOLD
