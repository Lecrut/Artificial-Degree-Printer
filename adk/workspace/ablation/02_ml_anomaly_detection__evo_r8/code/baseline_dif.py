"""Reprodukcja metody Deep Isolation Forest (DIF): losowo zainicjalizowane sieci neuronowe mapują dane do reprezentacji, na których budowane są drzewa izolacyjne; wynik anomalii liczony jako odległość od ścieżki z dodatkiem miary odchylenia DEAS."""
import numpy as np
import torch
from parameters import N_RANDOM_NETS, N_ITREES, SUBSAMPLE_SIZE, DEVIATION_WEIGHT
_DEVIATION_SIGMOID_STEEPNESS: float = 10.0
_DEVIATION_SIGMOID_MIDPOINT: float = 0.5

class DeepIsolationForest:
    """Detektor anomalii Deep Isolation Forest: losowo zainicjalizowane sieci neuronowe tworzą space transformacji, na których zbudowane są drzewa izolacyjne; wynik łączony średnią z wariantem DEAS."""
    n_nets: int = N_RANDOM_NETS
    n_itrees: int = N_ITREES
    subsample_size: int = SUBSAMPLE_SIZE
    deviation_weight: float = DEVIATION_WEIGHT
    is_fitted: bool = False

    def __init__(self, n_nets: int=N_RANDOM_NETS, n_itrees: int=N_ITREES, subsample_size: int=SUBSAMPLE_SIZE, deviation_weight: float=DEVIATION_WEIGHT, random_state: int=0):
        """Initialize the DIF detector. n_nets is the number of randomly initialized neural network projections. n_itrees is the number of isolation trees per network. subsample_size is the number of training samples used to build each tree (smaller than the full training set). deviation_weight (DEVIATION_WEIGHT from parameters.py) controls the blend between path-length-based anomaly score and the DEAS deviation component in the representation space; the weight of the path-length component is 1 - deviation_weight. random_state is the master seed for reproducibility of network initialization and tree construction. Two calls with the same random_state produce identical models after fit."""
        self.n_nets = n_nets
        self.n_itrees = n_itrees
        self.subsample_size = subsample_size
        self.deviation_weight = deviation_weight
        self._random_state = random_state
        self._max_train_deviations: list[float] = []
        self.is_fitted = False

    def fit(self, train_data: np.ndarray) -> None:
        """Fit the DIF model on training data consisting exclusively of normal (non-anomalous) samples."""
        self.is_fitted = False
        n_samples, n_channels = train_data.shape
        rng = np.random.default_rng(self._random_state)
        seed_sequence = np.random.SeedSequence(self._random_state)
        net_seeds = seed_sequence.spawn(self.n_nets)
        max_depth = int(np.ceil(np.log2(max(self.subsample_size, 2))))
        self._networks = []
        self._trees = []
        self._train_means = []
        self._train_stds = []
        self._max_train_deviations = []
        for i in range(self.n_nets):
            torch.manual_seed(int(net_seeds[i].generate_state(1)[0]))
            net = torch.nn.Sequential(torch.nn.Linear(n_channels, n_channels), torch.nn.ReLU())
            for param in net.parameters():
                if param.dim() == 1:
                    param.data.zero_()
                else:
                    bound = np.sqrt(6.0 / (param.shape[0] + param.shape[1]))
                    param.data.uniform_(-bound, bound)
            with torch.no_grad():
                projected = net(torch.tensor(train_data, dtype=torch.float32)).numpy().astype(np.float64)
            trees = []
            for _ in range(self.n_itrees):
                idx = rng.choice(n_samples, size=min(self.subsample_size, n_samples), replace=False)
                tree = _build_isolation_tree(projected[idx], len(idx), max_depth, rng)
                trees.append(tree)
            self._networks.append(net)
            self._trees.append(trees)
            self._train_means.append(projected.mean(axis=0))
            std = projected.std(axis=0)
            std = np.where(std < 1e-08, 1.0, std)
            self._train_stds.append(std)
            deviation = projected - self._train_means[i]
            train_dev = np.sqrt(np.sum((deviation / std) ** 2, axis=1))
            max_train_dev = float(np.max(train_dev)) if train_dev.size > 0 else 1.0
            self._max_train_deviations.append(max(max_train_dev, 1.0))
        self.is_fitted = True

    def score(self, test_data: np.ndarray) -> list[float]:
        """Compute an anomaly score for each sample in test_data.

    Returns a list of n_samples floats in (0, 1), aligned one-to-one
    with the rows of test_data. Each tree contributes a score
    2^(-path_length / c(n)); per-tree scores are averaged across the
    ensemble. The DEAS deviation component is computed in each
    network's representation space. Path-length and deviation scores
    are blended using deviation_weight and averaged across networks.
    Calling score before fit raises RuntimeError. An empty
    test_data returns an empty list.
    """
        if not self.is_fitted:
            raise RuntimeError('Model must be fitted before scoring. Call fit() first.')
        test_data = np.asarray(test_data, dtype=np.float64)
        if test_data.shape[0] == 0:
            return []
        c_n = _harmonic_number(self.subsample_size)
        n_nets = self.n_nets
        combined_scores = np.zeros(test_data.shape[0], dtype=np.float64)
        for i in range(n_nets):
            with torch.no_grad():
                projected = self._networks[i](torch.tensor(test_data, dtype=torch.float32)).numpy().astype(np.float64)
            path_score_accum = np.zeros(test_data.shape[0], dtype=np.float64)
            for tree in self._trees[i]:
                for j in range(test_data.shape[0]):
                    path_score_accum[j] += np.power(2.0, -_path_length(tree, projected[j]) / c_n)
            path_score_accum /= len(self._trees[i])
            bounded_path = np.clip(path_score_accum, 1e-07, 1.0 - 1e-07)
            deviation = projected - self._train_means[i]
            raw_dev = np.sqrt(np.sum((deviation / self._train_stds[i]) ** 2, axis=1))
            normalized_dev = raw_dev / self._max_train_deviations[i]
            bounded_dev = normalized_dev / (1.0 + normalized_dev)
            combined_scores += (1.0 - self.deviation_weight) * bounded_path + self.deviation_weight * bounded_dev
        combined_scores /= n_nets
        combined_scores = np.clip(combined_scores, 1e-07, 1.0 - 1e-07)
        return combined_scores.tolist()

class _IsoTreeNode:
    """A single node in an isolation tree, either a split node or a leaf."""
    feature: int
    threshold: float
    left: object
    right: object
    freq: int

    def __init__(self, feature: int, threshold: float, left: object, right: object, freq: int):
        """Create an internal split node."""
        self.feature = feature
        self.threshold = threshold
        self.left = left
        self.right = right
        self.freq = freq

class _IsoTreeLeaf:
    """A leaf node in an isolation tree storing the number of external nodes (size of subtree)."""
    size: int

    def __init__(self, size: int):
        """Create a leaf node with the given subtree size."""
        self.size = size

def _build_isolation_tree(data: np.ndarray, current_size: int, max_depth: int, rng: np.random.Generator) -> object:
    """Recursively build an isolation tree on a subsample of data up to max_depth or until current_size <= 1."""
    if current_size <= 1 or current_size == 2 or max_depth <= 0:
        return _IsoTreeLeaf(2 * current_size)
    n_features = data.shape[1]
    feature = int(rng.integers(0, n_features))
    col_min = float(data[:, feature].min())
    col_max = float(data[:, feature].max())
    if col_min == col_max:
        return _IsoTreeLeaf(2 * current_size)
    threshold = float(rng.uniform(col_min, col_max))
    mask = data[:, feature] < threshold
    left = _build_isolation_tree(data[mask], int(mask.sum()), max_depth - 1, rng)
    right = _build_isolation_tree(data[~mask], int((~mask).sum()), max_depth - 1, rng)
    return _IsoTreeNode(feature, threshold, left, right, current_size)

def _path_length(node: object, point: np.ndarray, current_length: int=0) -> float:
    """Compute the path length for a single point through the isolation tree."""
    if isinstance(node, _IsoTreeLeaf):
        return current_length + _harmonic_number(node.size - 1)
    if point[node.feature] < node.threshold:
        return _path_length(node.left, point, current_length + 1)
    else:
        return _path_length(node.right, point, current_length + 1)

def _harmonic_number(n: int) -> float:
    """Compute c(n): the average unsuccessful search path length in a BST for normalising isolation path lengths (Liu et al.)."""
    if n <= 1:
        return 0.0
    if n == 2:
        return 1.0
    euler_mascheroni = 0.5772156649
    return 2.0 * (np.log(n - 1) + euler_mascheroni) - 2.0 * (n - 1) / n
