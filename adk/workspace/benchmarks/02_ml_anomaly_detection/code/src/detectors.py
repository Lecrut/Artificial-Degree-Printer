"""Implements the proposed random subspace ensemble detector and the baseline static Z-score detector for multi-channel physiological telemetry."""
import random
import numpy as np
from src.parameters import N_CHANNELS, Z_THRESHOLD, VOTE_RATIO, SUBSPACE_SIZE
N_AXIS_CHANNELS: int = 1
EPSILON: float = 1e-09
MAD_TO_STD_FACTOR: float = 1.4826

class EnsembleDetector:
    """An anomaly detector that aggregates votes from an ensemble of sub-detectors, each operating on a random subset of channels."""

    def __init__(self, n_subspaces: int, seed: int) -> None:
        """Initializes the ensemble detector with the specified number of subspaces and a fixed random seed for deterministic behavior."""
        self.n_subspaces: int = n_subspaces
        self.seed: int = seed
        self.subspace_indices: list[list[int]] = []
        rng = random.Random(seed)
        for _ in range(n_subspaces):
            indices = rng.sample(range(N_CHANNELS), SUBSPACE_SIZE)
            self.subspace_indices.append(indices)

    def detect(self, signals: list[list[float]]) -> list[int]:
        """Analyzes the telemetry signals and returns a list of binary labels (0 for normal, 1 for anomaly)."""
        n_timesteps: int = len(signals)
        if n_timesteps == 0:
            return []
        data: np.ndarray = np.array(signals, dtype=float)
        channel_means: np.ndarray = data.mean(axis=0)
        channel_stds: np.ndarray = data.std(axis=0)
        channel_stds = np.where(channel_stds < EPSILON, 1.0, channel_stds)
        votes: list[np.ndarray] = []
        for indices in self.subspace_indices:
            if not indices:
                continue
            sub_data: np.ndarray = data[:, indices]
            sub_means: np.ndarray = channel_means[indices]
            sub_stds: np.ndarray = channel_stds[indices]
            z_scores: np.ndarray = (sub_data - sub_means) / sub_stds
            is_anomaly: np.ndarray = np.any(np.abs(z_scores) > Z_THRESHOLD, axis=1)
            votes.append(is_anomaly.astype(float))
        if not votes:
            return [0] * n_timesteps
        total_votes: np.ndarray = np.sum(np.array(votes), axis=0)
        return (total_votes / len(self.subspace_indices) > VOTE_RATIO).astype(int).tolist()

class ZScoreDetector:
    """A static baseline anomaly detector that computes the Z-score across all channels and flags timesteps exceeding a global threshold."""

    def __init__(self, threshold: float) -> None:
        """Initializes the detector with the Z-score threshold for flagging anomalies."""
        self.threshold: float = threshold

    def detect(self, signals: list[list[float]]) -> list[int]:
        """Analyzes the telemetry signals and returns a list of binary labels (0 for normal, 1 for anomaly)."""
        n_timesteps: int = len(signals)
        if n_timesteps == 0:
            return []
        data: np.ndarray = np.array(signals, dtype=float)
        channel_means: np.ndarray = data.mean(axis=0)
        channel_stds: np.ndarray = data.std(axis=0)
        channel_stds = np.where(channel_stds < EPSILON, 1.0, channel_stds)
        z_scores: np.ndarray = (data - channel_means) / channel_stds
        is_anomaly: np.ndarray = np.any(np.abs(z_scores) > self.threshold, axis=1)
        return is_anomaly.astype(int).tolist()
