"""Generate synthetic multiclass classification datasets partitioned across clients via Dirichlet non-IID sampling and simulate straggler dropout per round."""
import numpy as np
import numpy.typing as npt

def generate_synthetic_data(n_clients: int, n_classes: int, n_features: int, n_samples_per_client: int, alpha: float, seed: int) -> tuple[list[npt.NDArray[np.float64]], list[npt.NDArray[np.int64]], list[npt.NDArray[np.float64]], list[npt.NDArray[np.int64]]]:
    """Generate a synthetic multiclass classification dataset partitioned across clients using Dirichlet non-IID sampling. Each client receives n_samples_per_client samples drawn from class-conditional multivariate Gaussian distributions whose means depend on the class label. The Dirichlet parameter alpha controls label heterogeneity: smaller alpha (e.g. 0.1) produces highly skewed, non-IID partitions where clients hold predominantly one or two classes; larger alpha (e.g. 1.0) produces near-uniform, IID-like partitions. Returns a four-element tuple (train_X, train_y, test_X, test_y), where each element is a list of length n_clients. For client i, train_X[i] has shape (n_samples_per_client, n_features) of dtype float64, train_y[i] has shape (n_samples_per_client,) with integer class labels in [0, n_classes), test_X[i] has shape (max(n_samples_per_client // 5, 1), n_features) with dtype float64, and test_y[i] has shape (max(n_samples_per_client // 5, 1),) with integer class labels in [0, n_classes). The test set is drawn from the same class-conditional distributions as the training set. Two calls with the same arguments and the same seed produce identical arrays. An empty client partition (all samples of one class on that client) is a valid outcome at very small alpha. n_features must be >= n_classes for class means to be linearly independent; behaviour for n_features < n_classes is implementation-defined."""
    _TEST_SET_FRACTION: int = 5
    _CLASS_MEAN_SEPARATION: float = 2.0
    rng = np.random.default_rng(seed)
    means = np.zeros((n_classes, n_features))
    for c in range(n_classes):
        means[c, c] = _CLASS_MEAN_SEPARATION
    cov = np.eye(n_features)
    train_X: list[npt.NDArray[np.float64]] = []
    train_y: list[npt.NDArray[np.int64]] = []
    test_X: list[npt.NDArray[np.float64]] = []
    test_y: list[npt.NDArray[np.int64]] = []
    n_test = max(n_samples_per_client // _TEST_SET_FRACTION, 1)
    for _i in range(n_clients):
        dir_probs = rng.dirichlet(np.full(n_classes, alpha))
        labels = rng.choice(n_classes, size=n_samples_per_client, p=dir_probs)
        features = np.empty((n_samples_per_client, n_features), dtype=np.float64)
        for c in range(n_classes):
            mask = labels == c
            n_c = int(np.sum(mask))
            if n_c > 0:
                features[mask] = rng.multivariate_normal(means[c], cov, size=n_c)
        test_labels = rng.choice(n_classes, size=n_test, p=dir_probs)
        test_features = np.empty((n_test, n_features), dtype=np.float64)
        for c in range(n_classes):
            mask = test_labels == c
            n_c = int(np.sum(mask))
            if n_c > 0:
                test_features[mask] = rng.multivariate_normal(means[c], cov, size=n_c)
        train_X.append(features)
        train_y.append(labels)
        test_X.append(test_features)
        test_y.append(test_labels)
    return (train_X, train_y, test_X, test_y)

def sample_stragglers(n_clients: int, fraction: float, straggler_rate: float, seed: int) -> list[int]:
    """Select which clients participate and which drop out (straggle) in a single simulation round. First, floor(fraction * n_clients) clients are randomly selected as candidates for participation. Then each candidate independently drops out (becomes a straggler) with probability straggler_rate. Returns a sorted list of integer client indices that actually participate this round (are neither excluded nor straggling). The list may be empty if fraction is very small or straggler_rate is 1.0; callers must handle the empty-list edge case. Two calls with the same arguments and the same seed produce the same list. straggler_rate must be in [0, 1]; fraction must be in (0, 1]. Values outside these ranges raise ValueError."""
    if straggler_rate < 0.0 or straggler_rate > 1.0:
        raise ValueError('straggler_rate must be in [0, 1]')
    if fraction <= 0.0 or fraction > 1.0:
        raise ValueError('fraction must be in (0, 1]')
    rng = np.random.default_rng(seed)
    n_candidates = int(fraction * n_clients)
    candidates = rng.choice(n_clients, size=n_candidates, replace=False)
    straggler_mask = rng.random(n_candidates) < straggler_rate
    participants = sorted((int(c) for c, s in zip(candidates, straggler_mask) if not s))
    return participants
