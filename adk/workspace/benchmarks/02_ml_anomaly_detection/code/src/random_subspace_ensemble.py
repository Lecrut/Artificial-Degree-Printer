"""Implements a random subspace ensemble detector for anomaly detection in multi-channel telemetry."""
import random
import numpy as np
from academic_blueprint.parameters import ENSEMBLE_SIZE, SUBSPACE_RATIO, Z_THRESHOLD

class RandomSubspaceEnsemble:
    """An ensemble of detectors that operate on random subsets of features and use majority voting to identify anomalies."""
    n_members: int
    subspace_size: int
    threshold: float

    def __init__(self, data: list, seed: int) -> None:
        """Initializes the ensemble by learning statistics from the training data.

    `data` is a list of 2D numpy arrays of shape (N_TIMESTEPS, N_CHANNELS), where each
    array represents a sequence of physiological telemetry. The `seed` parameter ensures
    reproducibility in random subspace selection. Internally, it computes the mean and
    standard deviation of each channel across all training sequences to establish a
    baseline for anomaly detection.
    """
        if not data:
            raise ValueError('Training data cannot be empty')
        converted: list[np.ndarray] = []
        n_features: int | None = None
        for arr in data:
            np_arr = np.asarray(arr, dtype=float)
            if np_arr.ndim == 1:
                np_arr = np_arr.reshape(-1, 1)
            if np_arr.ndim != 2:
                raise ValueError('Each sequence in data must be a 2D array')
            converted.append(np_arr)
            if n_features is None:
                n_features = np_arr.shape[1]
            elif np_arr.shape[1] != n_features:
                raise ValueError('All sequences in data must have the same number of channels')
        assert n_features is not None
        self.n_members: int = ENSEMBLE_SIZE
        self.subspace_size: int = max(1, int(n_features * SUBSPACE_RATIO))
        self.threshold: float = float(Z_THRESHOLD)
        self._majority_ratio: float = 0.5 + 0.5 / self.n_members
        rng = random.Random(seed)
        self._subspaces: list[list[int]] = []
        for _ in range(self.n_members):
            feature_indices = list(range(n_features))
            rng.shuffle(feature_indices)
            self._subspaces.append(feature_indices[:self.subspace_size])
        combined = np.vstack(converted)
        self._global_mean = combined.mean(axis=0)
        self._global_std = combined.std(axis=0)
        self._global_std = np.where(self._global_std == 0, 1e-09, self._global_std)

    def predict(self, data: list) -> list:
        """Predicts anomaly labels for the input data.

    Returns a list of 1D numpy arrays (dtype=int), where each array has length N_TIMESTEPS
    and contains binary labels (0 for normal, 1 for anomaly) for each time step. The input
    `data` must be a list of 2D numpy arrays of shape (N_TIMESTEPS, N_CHANNELS). The
    prediction is based on a Z-score calculation within each random feature subspace,
    aggregated by majority voting across the ensemble members.
    """
        if not data:
            return []
        predictions: list[np.ndarray] = []
        for arr in data:
            np_arr = np.asarray(arr, dtype=float)
            if np_arr.ndim == 1:
                np_arr = np_arr.reshape(-1, 1)
            n_samples = np_arr.shape[0]
            votes = np.zeros(n_samples, dtype=int)
            for i in range(self.n_members):
                subspace = self._subspaces[i]
                member_data = np_arr[:, subspace]
                subspace_means = self._global_mean[subspace]
                subspace_stds = self._global_std[subspace]
                z_scores = np.abs((member_data - subspace_means) / subspace_stds)
                member_anomalous = (np.max(z_scores, axis=1) > self.threshold).astype(int)
                votes += member_anomalous
            labels = (votes > self.n_members * self._majority_ratio).astype(int)
            predictions.append(labels)
        return predictions
