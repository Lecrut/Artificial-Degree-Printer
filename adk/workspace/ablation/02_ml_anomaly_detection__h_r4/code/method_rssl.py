"""Implements the Random Subspace Learning (RSSL) anomaly detector based on Liu et al. (2015): bootstrap sampling of observations, random attribute subsets, covariance-determinant subspace selection, and Mahalanobis-distance scoring with chi-squared thresholding."""
import numpy as np
import scipy.stats
from params import N_CHANNELS, RSSL_N_SUBSPACES, RSSL_SUBSPACE_DIM, RSSL_BOOTSTRAP_FRACTION, RSSL_CUTOFF_QUANTILE, RANDOM_SEEDS
DEFAULT_N_SUBSPACES: int = RSSL_N_SUBSPACES
DEFAULT_SUBSPACE_DIM: int = RSSL_SUBSPACE_DIM
DEFAULT_BOOTSTRAP_FRACTION: float = RSSL_BOOTSTRAP_FRACTION
DEFAULT_CUTOFF_QUANTILE: float = RSSL_CUTOFF_QUANTILE
_DETERMINANT_EPSILON: float = 1e-10
_CANDIDATE_POOL_MULTIPLIER: int = 5

class RSSLDetector:
    """An ensemble anomaly detector that builds multiple random-subspace Mahalanobis detectors on bootstrap resamples of normal training data and flags a test sample as anomalous when any subspace member exceeds its chi-squared cutoff."""
    n_subspaces: int
    subspace_dim: int
    bootstrap_fraction: float
    cutoff_quantile: float
    is_fitted: bool = False

    def __init__(self, n_subspaces: int=DEFAULT_N_SUBSPACES, subspace_dim: int=DEFAULT_SUBSPACE_DIM, bootstrap_fraction: float=DEFAULT_BOOTSTRAP_FRACTION, cutoff_quantile: float=DEFAULT_CUTOFF_QUANTILE) -> None:
        """Constructs an RSSLDetector with the given hyper-parameters. Raises ValueError if n_subspaces < 1, subspace_dim < 1, subspace_dim exceeds the number of channels, bootstrap_fraction is not in (0, 1], or cutoff_quantile is not in (0, 1). Does not read or fit any data; call fit() before predict() or score()."""
        if n_subspaces < 1:
            raise ValueError(f'n_subspaces must be >= 1, got {n_subspaces}')
        if subspace_dim < 1:
            raise ValueError(f'subspace_dim must be >= 1, got {subspace_dim}')
        if subspace_dim > N_CHANNELS:
            raise ValueError(f'subspace_dim ({subspace_dim}) exceeds the number of channels ({N_CHANNELS})')
        if not 0.0 < bootstrap_fraction <= 1.0:
            raise ValueError(f'bootstrap_fraction must be in (0, 1], got {bootstrap_fraction}')
        if not 0.0 < cutoff_quantile < 1.0:
            raise ValueError(f'cutoff_quantile must be in (0, 1), got {cutoff_quantile}')
        self.n_subspaces = n_subspaces
        self.subspace_dim = subspace_dim
        self.bootstrap_fraction = bootstrap_fraction
        self.cutoff_quantile = cutoff_quantile
        self.is_fitted = False

    def fit(self, X: list) -> None:
        """Fits the detector on a list of training observations."""
        X_arr = np.asarray(X, dtype=float)
        n_samples = X_arr.shape[0]
        bootstrap_size = max(1, int(n_samples * self.bootstrap_fraction))
        seed = RANDOM_SEEDS[0] if RANDOM_SEEDS else 0
        rng = np.random.default_rng(seed)
        self._subspaces: list[dict[str, object]] = []
        n_channels = X_arr.shape[1]
        candidate_pool_size = self.n_subspaces * _CANDIDATE_POOL_MULTIPLIER
        candidates: list[dict[str, object]] = []
        for _ in range(candidate_pool_size):
            boot_idx = rng.choice(n_samples, size=bootstrap_size, replace=True)
            boot_sample = X_arr[boot_idx]
            cols = rng.choice(n_channels, size=self.subspace_dim, replace=False)
            cols_sorted = np.sort(cols)
            sub_data = boot_sample[:, cols_sorted]
            cov = np.cov(sub_data, rowvar=False)
            if np.ndim(cov) == 0:
                cov = np.array([[float(cov)]])
            sign, logdet = np.linalg.slogdet(cov)
            if sign <= 0:
                continue
            det = float(logdet)
            candidates.append({'cols': cols_sorted, 'cov': cov, 'logdet': det, 'sub_data': sub_data})
        candidates.sort(key=lambda c: c['logdet'])
        selected = candidates[:self.n_subspaces]
        for cand in selected:
            cov = cand['cov']
            sub_data = cand['sub_data']
            sign_check, _ = np.linalg.slogdet(cov)
            if sign_check <= 0 or float(np.linalg.det(cov)) < _DETERMINANT_EPSILON:
                cov_inv = np.linalg.pinv(cov)
            else:
                cov_inv = np.linalg.inv(cov)
            mean = np.mean(sub_data, axis=0)
            self._subspaces.append({'cols': cand['cols'], 'cov_inv': cov_inv, 'mean': mean})
        self.is_fitted = True

    def score(self, X: list) -> list:
        """Returns a list of length len(X) of float values, one per input sample, where each value is the maximum normalised Mahalanobis distance across all fitted subspaces. For a sample x and subspace s, the Mahalanobis distance is sqrt((x_s - mu_s)^T * Sigma_s^{-1} * (x_s - mu_s)), where mu_s is the mean of the bootstrap sample used for that subspace and Sigma_s^{-1} is the stored inverse (or pseudo-inverse) covariance matrix; the normalised distance is divided by sqrt(subspace_dim) so that under the chi-squared model the value approximates sqrt(d/k) for d degrees of freedom. Returns the maximum over all n_subspaces. If the detector has not been fitted (is_fitted is False), raises RuntimeError. If X is empty, returns an empty list. If a subspace covariance is perfectly singular despite the pseudo-inverse guard, that subspace contributes 0.0 for all samples. Values are >= 0; larger values indicate stronger deviation from normal training data."""
        if not self.is_fitted:
            raise RuntimeError('Detector has not been fitted. Call fit() first.')
        if len(X) == 0:
            return []
        X_arr = np.asarray(X, dtype=float)
        if X_arr.ndim == 1:
            X_arr = X_arr.reshape(1, -1)
        if X_arr.shape[0] == 0:
            return []
        n_samples = X_arr.shape[0]
        scores = np.zeros(n_samples, dtype=float)
        for subspace in self._subspaces:
            cols = subspace['cols']
            cov_inv = subspace['cov_inv']
            mean = subspace['mean']
            sub_X = X_arr[:, cols]
            diff = sub_X - mean[np.newaxis, :]
            try:
                quad_form = np.sum(diff @ cov_inv * diff, axis=1)
            except np.linalg.LinAlgError:
                continue
            quad_form = np.maximum(quad_form, 0.0)
            dist = np.sqrt(quad_form) / np.sqrt(self.subspace_dim)
            scores = np.maximum(scores, dist)
        return scores.tolist()

    def predict(self, X: list) -> list:
        """Returns a list of length len(X) of boolean values, one per input sample, where True means anomalous and False means normal. For each subspace, the chi-squared cutoff is scipy.stats.chi2.ppf(cutoff_quantile, df=subspace_dim); a sample is flagged by that subspace if its squared Mahalanobis distance (before normalisation) exceeds this cutoff. A sample is predicted anomalous (True) if at least one subspace flags it (union / max-vote aggregation). If the detector has not been fitted, raises RuntimeError. If X is empty, returns an empty list."""
        if not self.is_fitted:
            raise RuntimeError('Detector has not been fitted. Call fit() first.')
        if len(X) == 0:
            return []
        X_arr = np.asarray(X, dtype=float)
        if X_arr.ndim == 1:
            X_arr = X_arr.reshape(1, -1)
        if X_arr.shape[0] == 0:
            return []
        n_samples = X_arr.shape[0]
        cutoff = scipy.stats.chi2.ppf(self.cutoff_quantile, df=self.subspace_dim)
        predictions = np.zeros(n_samples, dtype=bool)
        for subspace in self._subspaces:
            cols = subspace['cols']
            cov_inv = subspace['cov_inv']
            mean = subspace['mean']
            sub_X = X_arr[:, cols]
            diff = sub_X - mean[np.newaxis, :]
            try:
                quad_form = np.sum(diff @ cov_inv * diff, axis=1)
            except np.linalg.LinAlgError:
                continue
            quad_form = np.maximum(quad_form, 0.0)
            flagged = quad_form > cutoff
            predictions = predictions | flagged
        return predictions.tolist()
