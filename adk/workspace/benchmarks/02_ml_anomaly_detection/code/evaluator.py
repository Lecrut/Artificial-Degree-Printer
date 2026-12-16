"""Computes detection metrics by comparing ground-truth and predicted anomaly labels with a tolerance-based onset matching."""
import numpy as np
from parameters import Z_SCORE_THRESHOLD
RECALL_TARGET: float = 0.9
DEFAULT_Z_THRESHOLDS: list[float] = [round(0.5 * Z_SCORE_THRESHOLD + step * 0.25 * Z_SCORE_THRESHOLD, 2) for step in range(21)]

def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray, tolerance: int) -> dict:
    """Computes detection metrics by comparing ground-truth and predicted onset arrays.

    Extracts contiguous True regions from both arrays as onsets, sorts predicted
    onsets by their deviation to the nearest true onset, then sweeps prefixes of
    this sorted list to compute precision and recall at each count. Returns the
    precision at the first prefix where recall >= RECALL_TARGET.

    Args:
        y_true: Binary ground-truth label array.
        y_pred: Binary predicted label array.
        tolerance: Maximum absolute onset deviation for a match.

    Returns:
        Dict with keys 'precision_at_recall_90', 'f1_score', 'detection_rate'.
    """
    import parameters
    y_true_arr = np.asarray(y_true, dtype=int)
    y_pred_arr = np.asarray(y_pred, dtype=int)
    n = len(y_true_arr)
    if n == 0 or not np.any(y_true_arr):
        return {'precision_at_recall_90': 0.0, 'f1_score': 0.0, 'detection_rate': 0.0}
    true_onsets = _find_onsets(y_true_arr)
    pred_onsets = _find_onsets(y_pred_arr)
    if not pred_onsets:
        return {'precision_at_recall_90': 0.0, 'f1_score': 0.0, 'detection_rate': 0.0}
    all_matched = _greedy_match(true_onsets, pred_onsets, tolerance)
    detection_rate = len(all_matched) / len(true_onsets) if true_onsets else 0.0
    global_tp = len(all_matched)
    global_fp = len(pred_onsets) - global_tp
    global_fn = len(true_onsets) - global_tp
    precision = global_tp / (global_tp + global_fp) if global_tp + global_fp > 0 else 0.0
    recall = global_tp / (global_tp + global_fn) if global_tp + global_fn > 0 else 0.0
    f1 = 2.0 * precision * recall / (precision + recall) if precision + precision > 0 else 0.0
    dev_to_nearest_true: list[tuple[int, int]] = []
    for p_idx, p_onset in enumerate(pred_onsets):
        min_dev = min((abs(p_onset - t) for t in true_onsets))
        dev_to_nearest_true.append((p_onset, min_dev))
    dev_to_nearest_true.sort(key=lambda pair: pair[1])
    sorted_pred_onsets: list[int] = [pair[0] for pair in dev_to_nearest_true]
    prec_at_recall = 0.0
    matched_true_set: set[int] = set()
    for count in range(1, len(sorted_pred_onsets) + 1):
        prefix_matched = _greedy_match(true_onsets, sorted_pred_onsets[:count], tolerance)
        tp = len(prefix_matched)
        for t_onset, _ in prefix_matched:
            matched_true_set.add(t_onset)
        fn = len(true_onsets) - len(matched_true_set)
        fp = count - tp
        rec = tp / (tp + fn) if tp + fn > 0 else 0.0
        prec = tp / count
        if rec >= getattr(parameters, 'RECALL_TARGET', RECALL_TARGET):
            prec_at_recall = prec
            break
    return {'precision_at_recall_90': float(prec_at_recall), 'f1_score': float(f1), 'detection_rate': float(detection_rate)}

def _find_onsets(binary_arr: np.ndarray) -> list[int]:
    """Finds the onset positions of contiguous True regions in a binary array."""
    if len(binary_arr) == 0:
        return []
    padded = np.concatenate(([False], binary_arr.astype(bool), [False]))
    diff = np.diff(padded.astype(int))
    onsets = np.where(diff == 1)[0]
    return onsets.tolist()

def _greedy_match(true_onsets: list[int], pred_onsets: list[int], tolerance: int) -> list[tuple[int, int]]:
    """Matches onset positions greedily using prediction-centric approach.

    Each predicted onset is matched to the closest unmatched true onset
    within *tolerance*. Returns a list of (true_onset, pred_onset) pairs.
    """
    if not true_onsets or not pred_onsets:
        return []
    remaining_true = list(true_onsets)
    matched_pairs: list[tuple[int, int]] = []
    for p_onset in pred_onsets:
        best_idx = -1
        best_dist = tolerance + 1
        for t_idx, t_onset in enumerate(remaining_true):
            dist = abs(p_onset - t_onset)
            if dist <= tolerance and dist < best_dist:
                best_dist = dist
                best_idx = t_idx
        if best_idx >= 0:
            matched_pairs.append((remaining_true[best_idx], p_onset))
            remaining_true.pop(best_idx)
    return matched_pairs
