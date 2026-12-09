"""Implements the random subspace ensemble anomaly detector that aggregates Z-scores from random subsets of physiological channels to improve detection robustness."""
import numpy as np
from academic_blueprint.parameters import N_CHANNELS, SUBSPACE_SIZE, N_ENSEMBLE_MEMBERS, ENVELOPE_WINDOW, Z_THRESHOLD
from models.zscore_detector import ZScoreDetector

class RandomSubspaceEnsemble:
    """An ensemble anomaly detector that constructs Z-score detectors on random subsamples of channels and aggregates their decisions via majority voting."""
    n_members: int
    subspace_size: int
    channel_indices: list
    detectors: list
    seed: int

    def __init__(self, seed: int) -> None:
        """Initializes the ensemble by deterministically sampling channel indices for each member using the provided seed. The attribute `channel_indices` is a list of lists of integers, where `channel_indices[i]` contains the indices of the channels assigned to the i-th member. Two calls with the same seed produce identical subspace assignments."""
        self.seed: int = seed
        self.n_members: int = N_ENSEMBLE_MEMBERS
        self.subspace_size: int = SUBSPACE_SIZE
        self.channel_indices: list[list[int]] = []
        rng = np.random.default_rng(seed)
        for _ in range(N_ENSEMBLE_MEMBERS):
            if N_CHANNELS <= SUBSPACE_SIZE:
                indices = list(range(N_CHANNELS))
            else:
                indices = list(rng.choice(N_CHANNELS, size=SUBSPACE_SIZE, replace=False))
                indices.sort()
            self.channel_indices.append(indices)

    def predict(self, multichannel_signal: np.ndarray) -> list[bool]:
        """Predicts anomaly status for each time step in the multi-channel signal. Returns a boolean list of length equal to the number of timesteps, where True indicates an anomaly. The method computes a Z-score for each channel independently, then for each ensemble member, it aggregates the Z-scores of its assigned channels by taking the maximum absolute value, and finally aggregates across all members by taking the mean of these maxima. A timestamp is flagged as anomalous if the final aggregated score exceeds Z_THRESHOLD. This approach is more robust to outliers than averaging channel values before Z-scoring."""
        if multichannel_signal.size == 0:
            return []
        n_timesteps, n_channels = multichannel_signal.shape
        z_scores_matrix = np.zeros((n_timesteps, n_channels), dtype=np.float64)
        for c in range(n_channels):
            signal_c = multichannel_signal[:, c]
            for t in range(n_timesteps):
                if t < ENVELOPE_WINDOW:
                    z_scores_matrix[t, c] = 0.0
                else:
                    window_slice = signal_c[t - ENVELOPE_WINDOW:t]
                    mean_c = np.mean(window_slice)
                    std_c = np.std(window_slice)
                    if std_c == 0:
                        z_scores_matrix[t, c] = 0.0
                    else:
                        z_scores_matrix[t, c] = (signal_c[t] - mean_c) / std_c
        member_max_scores = np.zeros((N_ENSEMBLE_MEMBERS, n_timesteps), dtype=np.float64)
        for i in range(N_ENSEMBLE_MEMBERS):
            indices = self.channel_indices[i]
            member_z_scores = z_scores_matrix[:, indices]
            member_max_scores[i, :] = np.max(np.abs(member_z_scores), axis=1)
        aggregated_score = np.mean(member_max_scores, axis=0)
        predictions = [bool(z > Z_THRESHOLD) for z in aggregated_score]
        return predictions
