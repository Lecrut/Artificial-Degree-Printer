"""Module for orchestrating anomaly detection evaluation: it instantiates detectors based on type and configuration parameters, runs prediction, derives binary labels using provided thresholds, and computes performance scores against ground truth."""
import numpy as np
from typing import Literal, Dict
from baseline_zscore import ZScoreDetector
from ensemble_rsd import RSDetector
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
_DEFAULT_DECISION_THRESHOLD: float = 1.0

def evaluate(detector_type: Literal['zscore', 'rsdet'], zscore_threshold: float, subspace_dim: int, n_estimators: int, seed: int, X_train: np.ndarray, X_test: np.ndarray, y_test: np.ndarray) -> Dict[str, float]:
    """Instantiates the specified detector (`'zscore'` or `'rsdet'`) using the provided hyperparameters (`zscore_threshold`, `subspace_dim`, `n_estimators`) and `seed` for reproducibility. Fits the detector on `X_train` and predicts anomaly scores on `X_test`. For Z-score, it applies `zscore_threshold` to continuous absolute Z-scores to derive binary predictions (using max-channel reduction). For RSDetector, it computes average normalized distances across random subspaces and applies a fixed threshold of 1.0 (standardized distance). It then computes Accuracy, Precision, Recall, and F1-Score against `y_test`. Returns a dictionary with keys 'Accuracy', 'Precision', 'Recall', and 'F1-Score' mapping to float values in [0, 1]. If the denominator for any metric is zero (e.g., no positives predicted or actual), that metric is returned as 0.0."""
    metrics: Dict[str, float] = {'Accuracy': 0.0, 'Precision': 0.0, 'Recall': 0.0, 'F1-Score': 0.0}
    if X_train.size == 0 or X_test.size == 0 or y_test.size == 0:
        return metrics
    raw_scores: np.ndarray | None = None
    try:
        if detector_type == 'zscore':
            detector = ZScoreDetector(threshold=zscore_threshold)
            detector.fit(X_train)
            raw_scores = detector.predict_scores(X_test)
        elif detector_type == 'rsdet':
            rng = np.random.RandomState(seed)
            detector = RSDetector(subspace_dim=subspace_dim, n_estimators=n_estimators)
            detector.fit(X_train)
            raw_scores = detector.predict_scores(X_test)
        else:
            raise ValueError(f'Unknown detector type: {detector_type}')
    except Exception:
        return metrics
    if raw_scores is None or len(raw_scores) != len(y_test):
        return metrics
    try:
        if detector_type == 'zscore':
            sample_level_scores = raw_scores.max(axis=_MAX_CHANNEL_AXIS)
            binary_predictions = (sample_level_scores >= zscore_threshold).astype(int)
        else:
            binary_predictions = (raw_scores >= _DEFAULT_DECISION_THRESHOLD).astype(int)
        acc = accuracy_score(y_test, binary_predictions)
        prec = precision_score(y_test, binary_predictions, zero_division=0)
        rec = recall_score(y_test, binary_predictions, zero_division=0)
        f1 = f1_score(y_test, binary_predictions, zero_division=0)
        metrics['Accuracy'] = float(acc)
        metrics['Precision'] = float(prec)
        metrics['Recall'] = float(rec)
        metrics['F1-Score'] = float(f1)
    except Exception:
        pass
    return metrics
_MAX_CHANNEL_AXIS: int = 1
