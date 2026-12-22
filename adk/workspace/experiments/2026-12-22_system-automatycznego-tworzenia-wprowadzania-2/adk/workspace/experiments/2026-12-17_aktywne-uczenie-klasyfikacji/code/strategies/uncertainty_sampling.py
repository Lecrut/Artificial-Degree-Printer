"""Implements the uncertainty sampling (margin sampling) strategy that selects unlabeled samples with the smallest prediction margin from the classifier."""
import numpy as np
from numpy.random import Generator
from sklearn.linear_model import LogisticRegression

def query_samples(model: LogisticRegression, X_unlabeled: np.ndarray, y_unlabeled_indices: np.ndarray, n_query: int, rng: Generator) -> list[int]:
    """Select the n_query most uncertain samples from the unlabeled pool using margin-based uncertainty sampling."""
    if X_unlabeled.shape[0] == 0:
        return []
    proba = model.predict_proba(X_unlabeled)
    sorted_proba = np.sort(proba, axis=1)
    margins = sorted_proba[:, -1] - sorted_proba[:, -2]
    k = min(n_query, len(margins))
    selected_local = np.argsort(margins, kind='stable')[:k]
    return y_unlabeled_indices[selected_local].tolist()
