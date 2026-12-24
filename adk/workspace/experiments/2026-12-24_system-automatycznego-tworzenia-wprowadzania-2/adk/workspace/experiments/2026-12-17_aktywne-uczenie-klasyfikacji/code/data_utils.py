"""Load scikit-learn built-in datasets, partition them into labeled and unlabeled pools, and compute budget bounds for active learning experiments."""
import numpy as np
from numpy.random import Generator
from academic_blueprint.parameters import DATASET_LOADERS

def load_dataset(name: str) -> tuple[np.ndarray, np.ndarray]:
    """Load one of the built-in scikit-learn datasets identified by *name* and return it as a pair of NumPy arrays.

    The function looks up the loader in ``DATASET_LOADERS`` from the parameters module and calls it,
    converting both ``data`` and ``target`` to ``np.ndarray``. Returns ``(X, y)`` where ``X`` has
    dtype ``float64`` and ``y`` has integer dtype (class labels starting from 0).

    Raises ``KeyError`` if *name* is not a key in ``DATASET_LOADERS``.
    """
    if name not in DATASET_LOADERS:
        raise KeyError(f"Unknown dataset '{name}'. Available: {list(DATASET_LOADERS.keys())}")
    dataset = DATASET_LOADERS[name]()
    X = np.asarray(dataset.data, dtype=np.float64)
    y = np.asarray(dataset.target, dtype=np.int64)
    return (X, y)

def split_initial_pool(X: np.ndarray, y: np.ndarray, n_labeled: int, rng: Generator) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Randomly partition the dataset into an initial labeled training pool and a remaining unlabeled pool (whose labels are kept hidden for evaluation but available for the runner's bookkeeping). The function shuffles indices using *rng*, takes the first *n_labeled* indices as the initial labeled pool, and the rest as the unlabeled pool. Returns a 5-tuple ``(X_labeled, y_labeled, X_unlabeled, y_unlabeled, unlabeled_indices)`` where: ``X_labeled`` has shape ``(n_labeled, n_features)``, ``y_labeled`` has shape ``(n_labeled,)``, ``X_unlabeled`` has shape ``(n_samples - n_labeled, n_features)``, ``y_unlabeled`` has shape ``(n_samples - n_labeled,)``, and ``unlabeled_indices`` has shape ``(n_samples - n_labeled,)`` containing the original row indices (into X and y) of the unlabeled samples. All arrays use the same dtypes as the input. If ``n_labeled >= len(y)`` the unlabeled arrays are empty (shape ``(0, n_features)`` and ``(0,)``). The split is deterministic for a given *rng* state."""
    n_samples: int = len(y)
    n_features: int = X.shape[1]
    indices: np.ndarray = rng.permutation(n_samples)
    labeled_indices: np.ndarray = indices[:n_labeled]
    unlabeled_indices: np.ndarray = indices[n_labeled:]
    X_labeled: np.ndarray = X[labeled_indices]
    y_labeled: np.ndarray = y[labeled_indices]
    X_unlabeled: np.ndarray = X[unlabeled_indices]
    y_unlabeled: np.ndarray = y[unlabeled_indices]
    if len(unlabeled_indices) == 0:
        X_unlabeled = np.empty((0, n_features), dtype=X.dtype)
        y_unlabeled = np.empty((0,), dtype=y.dtype)
    return (X_labeled, y_labeled, X_unlabeled, y_unlabeled, unlabeled_indices)

def get_budget_indices(n_samples: int, max_fraction: float) -> int:
    """Return the maximum number of samples that may be labeled during the experiment, computed as ``int(n_samples * max_fraction)``. The result is always a non-negative integer not exceeding *n_samples*. For example, if *max_fraction* is 0.4 and *n_samples* is 100 the function returns 40. If *max_fraction* is 1.0 it returns *n_samples*. The function uses truncation (not rounding), so fractional parts are dropped."""
    budget: int = int(n_samples * max_fraction)
    return max(0, min(budget, n_samples))
