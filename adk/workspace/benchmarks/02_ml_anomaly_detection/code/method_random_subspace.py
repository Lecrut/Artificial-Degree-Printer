"""Implements a robust anomaly detector as a committee of Isolation Forests operating on random feature subspaces, with anomaly scores normalized to a fixed probability scale."""
import numpy as np
from typing import List, Optional
from sklearn.ensemble import IsolationForest
from research_parameters import N_ESTIMATORS_PER_TREE, SUBSPACE_RATIO, DECISION_THRESHOLD

SCORE_MIN: float = 0.0
SCORE_MAX: float = 1.0
MIN_SUBSPACE_SIZE: int = 1
TWO: int = 2
RNG_MAX_INT: int = 2147483648
RNG_MIN_INT: int = 0


class RandomSubspaceEnsemble:
    """A committee of Isolation Forest detectors, where each member operates on a random subset of features, normalizing outputs to a probability scale centered at the decision threshold."""

    n_estimators_per_tree: int = N_ESTIMATORS_PER_TREE
    subspace_ratio: float = SUBSPACE_RATIO
    random_state: Optional[int] = None
    is_fitted: bool = False

    def fit(self, X: np.ndarray) -> None:
        """Fits the ensemble of Isolation Forests on the training data X. X must be a 2D numpy array of shape (n_samples, n_channels). For each member of the committee, a random subset of features of size floor(n_channels * self.subspace_ratio) is selected and an Isolation Forest with n_estimators_per_tree trees is fitted on the projected subspace. The method sets the is_fitted attribute to True and stores the internal forest estimators and their feature indices. Raises a ValueError if X is not a 2D array."""
        if X.ndim != 2:
            raise ValueError("X must be a 2D array")
            
        n_channels = X.shape[1]
        n_subspace = max(MIN_SUBSPACE_SIZE, int(n_channels * self.subspace_ratio))
        
        rng = np.random.default_rng(self.random_state)
        
        self._estimated_forests: List[IsolationForest] = []
        self._feature_indices: List[np.ndarray] = []
        
        for _ in range(self.n_estimators_per_tree):
            indices = rng.choice(n_channels, size=n_subspace, replace=False)
            X_sub = X[:, indices]
            
            member_rng = int(rng.integers(RNG_MIN_INT, RNG_MAX_INT))
            forest = IsolationForest(
                n_estimators=N_ESTIMATORS_PER_TREE,
                random_state=member_rng
            )
            forest.fit(X_sub)
            
            self._estimated_forests.append(forest)
            self._feature_indices.append(indices)
            
        self.is_fitted = True

    def predict_proba(self, X: np.ndarray) -> List[float]:
        """Predicts the anomaly probability for each sample in X. Returns a list of floats of length n_samples, where each value is in the range [SCORE_MIN, SCORE_MAX]. The anomaly score of each sample is the mean of the Isolation Forest scores from all committee members. These scores are linearly normalized to the [SCORE_MIN, SCORE_MAX] interval, using the DECISION_THRESHOLD constant to define the center of the probability distribution such that a score equal to the threshold maps to SCORE_MAX / TWO. The method requires the ensemble to be fitted first; if is_fitted is False, it raises a RuntimeError."""
        if not self.is_fitted:
            raise RuntimeError("Ensemble must be fitted before calling predict_proba")
            
        if X.ndim != 2:
            raise ValueError("X must be a 2D array")
            
        n_samples = X.shape[0]
        raw_scores = np.zeros(n_samples)
        
        for forest, indices in zip(self._estimated_forests, self._feature_indices):
            X_sub = X[:, indices]
            score = -forest.score_samples(X_sub)
            raw_scores += score
            
        raw_scores /= self.n_estimators_per_tree
        
        min_score = np.min(raw_scores)
        max_score = np.max(raw_scores)
        
        if max_score == min_score:
            normalized_scores = np.full(n_samples, SCORE_MAX / TWO)
        else:
            max_dev = max(max_score - DECISION_THRESHOLD, DECISION_THRESHOLD - min_score)
            if max_dev > 0:
                scale = (SCORE_MAX / TWO) / max_dev
                normalized_scores = (SCORE_MAX / TWO) + (raw_scores - DECISION_THRESHOLD) * scale
                normalized_scores = np.clip(normalized_scores, SCORE_MIN, SCORE_MAX)
            else:
                normalized_scores = np.full(n_samples, SCORE_MAX / TWO)
        
        return [float(s) for s in normalized_scores]
