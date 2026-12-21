"""Implement random sampling strategy that selects unlabeled samples uniformly at random for labeling."""
import numpy as np

def query_samples(model: object, X_unlabeled: np.ndarray, y_unlabeled_indices: list[int], n_query: int, rng: np.random.Generator) -> list[int]:
    """Select n_query sample indices uniformly at random from y_unlabeled_indices.

    The model parameter is accepted for interface consistency but not used.

    Args:
        model: Ignored classifier (interface consistency).
        X_unlabeled: Unlabeled feature matrix.
        y_unlabeled_indices: Indices of unlabeled samples eligible for querying.
        n_query: Number of samples to select.
        rng: Random number generator for reproducibility.

    Returns:
        List of selected indices drawn without replacement.
    """
    if not y_unlabeled_indices or n_query <= 0:
        return []
    indices = np.asarray(y_unlabeled_indices)
    n_query = min(n_query, len(indices))
    chosen = rng.choice(indices, size=n_query, replace=False)
    return chosen.tolist()
