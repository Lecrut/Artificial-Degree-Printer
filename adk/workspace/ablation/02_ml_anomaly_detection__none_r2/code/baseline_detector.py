"""Implements the AAG (Agglomerative Attribute Grouping) baseline detector from Bacher 2021: performs agglomerative subspace analysis using multi-attribute information-theoretic distance (d_MA) to identify correlated attribute subspaces, pairs each with a per-subspace Z-score detector, and aggregates anomaly flags by union voting across identified subspaces."""
import numpy as np
from scipy.spatial.distance import squareform
from scipy.stats import rankdata
from parameters import AAG_N_CLUSTERS, AAG_TC_THRESHOLD, AAG_MERGE_STOP_PCT, ZSCORE_THRESHOLD
_MIN_SUBSPACE_SIZE: int = 2
_DEFAULT_MU: float = 1e-08

class AAGDetector:
    """Implements the AAG (Agglomerative Attribute Grouping) baseline detector: performs agglomerative subspace analysis using multi-attribute information-theoretic distance to identify correlated channel groups, fits per-subspace Z-score detectors, and aggregates anomaly flags by union voting."""
    n_clusters: int
    tc_threshold: float
    merge_stop_pct: float
    subspaces: list[list[int]] | None = None
    subspace_stats: dict[int, tuple] | None = None

    def __init__(self, n_clusters: int=AAG_N_CLUSTERS, tc_threshold: float=AAG_TC_THRESHOLD, merge_stop_pct: float=AAG_MERGE_STOP_PCT) -> None:
        """Initialises the AAGDetector with the given hyperparameters."""
        self.n_clusters = n_clusters
        self.tc_threshold = tc_threshold
        self.merge_stop_pct = merge_stop_pct
        self.subspaces = None
        self.subspace_stats = None

    def fit(self, train_data: np.ndarray) -> None:
        """Fits the AAG detector on training data."""
        from scipy.stats import spearmanr
        from scipy.cluster.hierarchy import linkage, fcluster
        n_channels = train_data.shape[1]
        means = np.mean(train_data, axis=0)
        stds = np.std(train_data, axis=0) + _DEFAULT_MU
        d_ma = np.zeros((n_channels, n_channels))
        for i in range(n_channels):
            for j in range(i + 1, n_channels):
                rho_sp, _ = spearmanr(train_data[:, i], train_data[:, j])
                if np.isnan(rho_sp):
                    rho_sp = 0.0
                mi = _compute_mutual_info(train_data[:, i], train_data[:, j])
                d_ma[i, j] = 1.0 - (rho_sp + mi) / 2.0
                d_ma[j, i] = d_ma[i, j]
        condensed = squareform(d_ma, checks=False)
        Z = linkage(condensed, method='average')
        merge_heights = Z[:, 2]
        max_height = merge_heights.max() if len(merge_heights) > 0 else 0.0
        stop_height = self.merge_stop_pct / 100.0 * max_height
        valid_heights = merge_heights[merge_heights >= stop_height]
        if len(valid_heights) > 0:
            tc_cutoff = self.tc_threshold * valid_heights[0]
            n_clusters_effective = int(np.sum(valid_heights >= tc_cutoff)) + 1
        else:
            n_clusters_effective = 1
        n_clusters_effective = max(1, min(n_clusters_effective, n_channels))
        labels = fcluster(Z, t=n_clusters_effective, criterion='maxclust') - 1
        self.subspaces = []
        self.subspace_stats = {}
        idx = 0
        for c in range(int(labels.max()) + 1):
            channels = np.where(labels == c)[0].tolist()
            if len(channels) >= _MIN_SUBSPACE_SIZE:
                self.subspaces.append(channels)
                self.subspace_stats[idx] = (means[channels], stds[channels])
                idx += 1
        if len(self.subspaces) == 0:
            i = 0
            while i + 1 < n_channels:
                pair = [i, i + 1]
                self.subspaces.append(pair)
                self.subspace_stats[len(self.subspaces) - 1] = (means[pair], stds[pair])
                i += 2

    def predict(self, data: np.ndarray) -> list[int]:
        """Predicts anomaly labels for each sample in data."""
        n_samples = data.shape[0]
        if self.subspaces is None or len(self.subspaces) == 0:
            return [0] * n_samples
        assert self.subspace_stats is not None
        labels = np.zeros(n_samples, dtype=int)
        for idx in range(len(self.subspaces)):
            channels = self.subspaces[idx]
            mu, sigma = self.subspace_stats[idx]
            x = data[:, channels]
            z_scores = np.abs((x - mu) / sigma)
            subspace_flags = np.any(z_scores > ZSCORE_THRESHOLD, axis=1)
            labels[subspace_flags] = 1
        return labels.tolist()

def _compute_entropy(values: np.ndarray, n_bins: int = 16) -> float:
    """Computes the Shannon entropy of an equi-depth binned array."""
    n = len(values)
    if n == 0:
        return 0.0
    quantiles = np.linspace(0, 1, n_bins + 1)
    edges = np.quantile(values, quantiles)
    edges[0] -= 1.0
    edges[-1] += 1.0
    edges = np.unique(edges)
    if len(edges) <= 2:
        return 0.0
    counts, _ = np.histogram(values, bins=edges)
    probs = counts / counts.sum()
    nonzero = probs[probs > 0]
    return -float(np.sum(nonzero * np.log2(nonzero)))

def _compute_mutual_info(a: np.ndarray, b: np.ndarray, n_bins: int = 16) -> float:
    """Estimates normalized mutual information between a and b via a 2D contingency table."""
    n = len(a)
    if n == 0:
        return 0.0
    bin_a = np.clip((rankdata(a) * n_bins / n).astype(int), 0, n_bins - 1)
    bin_b = np.clip((rankdata(b) * n_bins / n).astype(int), 0, n_bins - 1)
    contingency, _, _ = np.histogram2d(bin_a, bin_b, bins=[n_bins, n_bins])
    joint_probs = contingency / n
    nonzero_joint = joint_probs[joint_probs > 0]
    h_joint = -float(np.sum(nonzero_joint * np.log2(nonzero_joint)))
    row_sums = joint_probs.sum(axis=1)
    col_sums = joint_probs.sum(axis=0)
    nonzero_rows = row_sums[row_sums > 0]
    nonzero_cols = col_sums[col_sums > 0]
    h_a = -float(np.sum(nonzero_rows * np.log2(nonzero_rows)))
    h_b = -float(np.sum(nonzero_cols * np.log2(nonzero_cols)))
    mi = h_a + h_b - h_joint
    return max(0.0, mi / max(min(h_a, h_b), _DEFAULT_MU))
