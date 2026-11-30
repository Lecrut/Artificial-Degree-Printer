"""Wdraża komitetowy detektor anomalii działający na losowych podprzestrzeniach cech."""
from typing import List
import numpy as np
from parameters import SUBSPACE_DIM, NUM_SUBSPACES, ENSEMBLE_THRESHOLD, ISOLATION_FOREST_PARAMS
from sklearn.ensemble import IsolationForest

DEFAULT_SEED: int = 42

# Stałe numeryczne
EPS: float = 1e-8
NEUTRAL_SCORE: float = 0.5

# Zmienne stanowe (modułowe)
_subspace_indices: List[np.ndarray] = []
_detectors: List[IsolationForest] = []
_fitted: bool = False


def _normalize_scores(scores: np.ndarray) -> np.ndarray:
    """Normalizuje surowe oceny anomalii do zakresu [0, 1] używając transformacji min-max."""
    min_val = np.min(scores)
    max_val = np.max(scores)
    if max_val - min_val < EPS:
        return np.full_like(scores, NEUTRAL_SCORE)
    return (scores - min_val) / (max_val - min_val)


def fit(X: np.ndarray, y: list, seed: int = DEFAULT_SEED) -> None:
    """Dopasowuje detektor do danych trenujących. Ustawia parametry wewnętrzne, w tym generuje losowe podprzestrzenie cech i trenuje detektory dla każdego podprzestrzenia (np. Isolation Forest). Zwraca None.

    Parametry:
        X: macierz danych trenujących o kształcie (n_samples, n_features).
        y: etykiety anomalii (0 dla normalnych, 1 dla anomalii) jako lista int o długości n_samples.
        seed: ziarno losowości do generowania podprzestrzeni (domyślnie DEFAULT_SEED)."""
    global _subspace_indices, _detectors, _fitted
    
    n_features = X.shape[1]
    rng = np.random.RandomState(seed)
    
    _subspace_indices = []
    _detectors = []
    
    for i in range(NUM_SUBSPACES):
        # Losowo wybieramy indeksy cech dla podprzestrzeni
        indices = rng.choice(n_features, size=SUBSPACE_DIM, replace=False)
        _subspace_indices.append(indices)
        
        # Trenujemy Isolation Forest dla wybranego podprzestrzenia
        X_subspace = X[:, indices]
        detector = IsolationForest(**ISOLATION_FOREST_PARAMS, random_state=seed + i)
        detector.fit(X_subspace)
        _detectors.append(detector)
    
    _fitted = True


def predict(X: np.ndarray) -> list:
    """Przewiduje etykiety anomalii dla danych testowych. Zwraca listę int o długości len(X), gdzie 1 oznacza anomalię, a 0 brak anomalii. Prog jest ustawiany na ENSEMBLE_THRESHOLD dla średniej oceny anomalii."""
    if not _fitted:
        raise RuntimeError("Detektor nie został dopasowany. Wywołaj fit() przed predict().")
    
    scores = get_scores(X)
    predictions = [1 if s >= ENSEMBLE_THRESHOLD else 0 for s in scores]
    return predictions


def get_scores(X: np.ndarray) -> list:
    """Zwraca oceny anomalii dla danych testowych jako listę float o długości len(X). Każda wartość reprezentuje prawdopodobieństwo anomalię w zakresie [0, 1]."""
    if not _fitted:
        raise RuntimeError("Detektor nie został dopasowany. Wywołaj fit() przed get_scores().")
    
    raw_scores = []
    for detector, indices in zip(_detectors, _subspace_indices):
        X_subspace = X[:, indices]
        # score_samples zwraca surowe oceny (im mniej, tym bardziej anormalny)
        scores = -detector.score_samples(X_subspace)
        raw_scores.append(scores)
    
    # Średnia z ocen z wszystkich podprzestrzeni
    ensemble_scores = np.mean(raw_scores, axis=0)
    
    # Normalizacja do [0, 1]
    normalized_scores = _normalize_scores(ensemble_scores)
    
    return [float(s) for s in normalized_scores]
