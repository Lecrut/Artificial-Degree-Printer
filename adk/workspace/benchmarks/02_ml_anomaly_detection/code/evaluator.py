"""Computes detection metrics (point-adjusted F1, AUC-ROC, precision, recall) globally and per anomaly type using a one-vs-rest strategy, and aggregates results across repetitions and seeds."""
import numpy as np
from sklearn.metrics import roc_auc_score, precision_score, recall_score
KEY_POINT_ADJUSTED_F1: str = 'point_adjusted_f1'
KEY_AUC_ROC: str = 'auc_roc'
KEY_PRECISION: str = 'precision'
KEY_RECALL: str = 'recall'
KEY_PER_TYPE: str = 'per_type'
KEY_MEAN: str = 'mean'
KEY_STD: str = 'std'
KEY_IQR: str = 'iqr'
KEY_VALUES: str = 'values'
KEY_N_REPETITIONS: str = 'n_repetitions'

def point_adjusted_f1(scores: np.ndarray, labels: np.ndarray, threshold: float) -> float:
    """Computes the point-adjusted F1 score for anomaly detection.

    Binary predictions are obtained by thresholding scores: predicted positive where scores >= threshold.
    Labels is a binary array (1 = anomaly, 0 = normal). The point-adjust strategy expands each contiguous
    anomaly segment in labels to cover all timesteps within that segment when at least one predicted
    positive exists inside it; if no predicted positive falls within a segment, the segment is left
    unchanged. Returns F1 (harmonic mean of precision and recall on adjusted predictions) in [0.0, 1.0].
    Returns 0.0 when there are no true anomaly segments and no predicted positives.
    """
    adjusted = labels.copy()
    i = 0
    n = len(labels)
    while i < n:
        if labels[i] == 1:
            start = i
            while i < n and labels[i] == 1:
                i += 1
            end = i - 1
            segment_has_hit = False
            for j in range(start, end + 1):
                if scores[j] >= threshold:
                    segment_has_hit = True
                    break
            if segment_has_hit:
                for j in range(start, end + 1):
                    adjusted[j] = 1
        else:
            i += 1
    tp = int(np.sum((adjusted == 1) & (labels == 1)))
    fp = int(np.sum((adjusted == 1) & (labels == 0)))
    fn = int(np.sum((adjusted == 0) & (labels == 1)))
    if tp == 0 and fp == 0:
        return 0.0
    precision = tp / (tp + fp) if tp + fp > 0 else 0.0
    recall = tp / (tp + fn) if tp + fn > 0 else 0.0
    if precision + recall == 0.0:
        return 0.0
    return 2.0 * precision * recall / (precision + recall)

def compute_auc_roc(scores: np.ndarray, labels: np.ndarray) -> float:
    """Computes the Area Under the ROC Curve treating anomaly detection as a binary classification problem.

    Labels is a binary array (1 = anomaly, 0 = normal). Returns a float in [0.0, 1.0]. If labels
    contain only one class (all zeros or all ones), returns float('nan') to signal an undefined
    metric. Deterministic: same inputs always yield the same output.
    """
    if len(np.unique(labels)) < 2:
        return float('nan')
    return float(roc_auc_score(labels, scores))

def evaluate(scores: np.ndarray, labels: np.ndarray, threshold: float) -> dict:
    """Computes all four detection metrics by comparing detector scores against ground-truth labels.

    Returns a dict with exactly four keys: 'point_adjusted_f1' (float in [0,1]),
    'auc_roc' (float in [0,1] or NaN if single-class), 'precision' (float in [0,1],
    0.0 if no predicted positives), 'recall' (float in [0,1], 0.0 if no true positives).
    scores and labels must be 1-D numpy arrays of the same length.
    Precision and recall use thresholded binary predictions (scores >= threshold)
    computed over all timesteps. Deterministic.
    """
    pa_f1 = point_adjusted_f1(scores, labels, threshold)
    auc = compute_auc_roc(scores, labels)
    binary_preds = (scores >= threshold).astype(int)
    prec = float(precision_score(labels, binary_preds, zero_division=0.0))
    rec = float(recall_score(labels, binary_preds, zero_division=0.0))
    return {KEY_POINT_ADJUSTED_F1: pa_f1, KEY_AUC_ROC: auc, KEY_PRECISION: prec, KEY_RECALL: rec}

def per_type_metrics(scores: np.ndarray, labels: np.ndarray, type_labels: np.ndarray, threshold: float) -> dict:
    """Computes detection metrics broken down by anomaly type using a one-vs-rest strategy.

    type_labels is a 1-D integer numpy array aligned with scores and labels, where each element is 0 for
    normal timesteps or a positive integer identifying the anomaly type (e.g. 1 = spike, 2 =
    correlated, 3 = drift). For each distinct anomaly type T present in type_labels, a binary label
    array is constructed as labels_T = (type_labels == T).astype(int), meaning all non-T timesteps are
    treated as label 0. The threshold parameter serves as the fallback threshold for types with no
    members in type_labels. For each present type T, a type-specific cutoff is computed by applying
    the percentile interpretation of the global threshold to the scores of type-T timesteps only,
    so that the fraction of type-T scores ranked above the cutoff equals the fraction of all scores
    ranked above the global threshold. This calibrates the detection cutoff to each type's score
    distribution and prevents types whose scores are systematically lower (e.g. drift) from always
    receiving zero precision and recall under a single high global threshold. The evaluate function
    is then called with (scores, labels_T, type_specific_threshold) for each type T. This
    one-vs-rest approach preserves the full pool of normal timesteps for precision computation, keeps
    cross-type anomalies visible as false negatives when detector scores are low, and produces metrics
    directly comparable to the global metrics. Returns a dict with a single key 'per_type' whose value
    is a dict mapping the string representation of each anomaly type ID to a dict with keys
    'point_adjusted_f1', 'auc_roc', 'precision', 'recall'. Returns {'per_type': {}} when type_labels
    contains only zeros. Deterministic.
    """
    unique_types = np.unique(type_labels)
    result: dict = {}
    for t in unique_types:
        if t == 0:
            continue
        mask_T = type_labels == t
        scores_T = scores[mask_T]
        if len(scores_T) > 0:
            type_pctile = np.searchsorted(np.sort(scores_T), threshold, side='right') / len(scores_T) * 100.0
            type_threshold = float(np.percentile(scores, type_pctile))
        else:
            type_threshold = threshold
        labels_T = mask_T.astype(int)
        metrics = evaluate(scores, labels_T, type_threshold)
        result[str(int(t))] = metrics
    return {KEY_PER_TYPE: result}

def aggregate_results(results_list: list) -> dict:
    """Aggregates evaluation results across repetitions.

    Each element of results_list is a dict with keys 'point_adjusted_f1' (float), 'auc_roc' (float),
    'precision' (float), 'recall' (float), and optionally 'per_type' (dict of per-type metric dicts
    as returned by per_type_metrics). Returns a dict with the same top-level keys: each global metric
    key maps to a dict with keys 'mean' (float), 'std' (float), 'iqr' (float), 'values' (list of
    floats containing every individual value in order), 'n_repetitions' (int equal to
    len(results_list)). For per-type metrics, the 'per_type' key maps to a dict whose keys are
    anomaly type strings; each maps to a statistics dict with keys 'mean', 'std', 'iqr', 'values',
    'n_repetitions' aggregated over the per-type metric dicts from each repetition where that type is
    present; types absent from some repetitions are skipped for those repetitions (n_repetitions may
    differ per type). If results_list is empty, returns an empty dict. Deterministic.
    """
    if not results_list:
        return {}
    global_metric_keys = [KEY_POINT_ADJUSTED_F1, KEY_AUC_ROC, KEY_PRECISION, KEY_RECALL]
    aggregated: dict = {}
    for key in global_metric_keys:
        values = [r[key] for r in results_list]
        aggregated[key] = _compute_stats(values)
    all_types: set = set()
    for r in results_list:
        if KEY_PER_TYPE in r:
            all_types.update(r[KEY_PER_TYPE].keys())
    if all_types:
        per_type_agg: dict = {}
        for anomaly_type in sorted(all_types):
            per_type_agg[anomaly_type] = {}
            for metric_key in global_metric_keys:
                type_values = []
                for r in results_list:
                    if KEY_PER_TYPE in r and anomaly_type in r[KEY_PER_TYPE]:
                        type_values.append(r[KEY_PER_TYPE][anomaly_type][metric_key])
                per_type_agg[anomaly_type][metric_key] = _compute_stats(type_values)
        aggregated[KEY_PER_TYPE] = per_type_agg
    return aggregated

def _compute_stats(values: list) -> dict:
    """Computes descriptive statistics for a list of metric values, excluding NaN from aggregate statistics.

    NaN values are preserved in the values list but excluded from mean, std, and IQR computations.
    If all values are NaN, mean, std, and IQR are NaN.
    """
    arr = np.array(values, dtype=float)
    non_nan = arr[~np.isnan(arr)]
    if len(non_nan) == 0:
        mean_val = float('nan')
        std_val = float('nan')
        iqr_val = float('nan')
    else:
        mean_val = float(np.mean(non_nan))
        std_val = float(np.std(non_nan, ddof=1)) if len(non_nan) > 1 else 0.0
        q25, q75 = np.percentile(non_nan, [25, 75])
        iqr_val = float(q75 - q25)
    return {KEY_MEAN: mean_val, KEY_STD: std_val, KEY_IQR: iqr_val, KEY_VALUES: list(map(float, values)), KEY_N_REPETITIONS: len(values)}
