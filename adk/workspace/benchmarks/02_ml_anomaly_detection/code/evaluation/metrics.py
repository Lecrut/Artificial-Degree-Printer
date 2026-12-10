"""Computes evaluation metrics (precision, recall, F1-score, AUC-ROC) from predicted anomaly labels or continuous scores against ground-truth anomaly windows, with bridging functions that convert raw anomaly-window tuples and channel-aware detector outputs into unified flat binary or score arrays of length N."""
from sklearn.metrics import roc_auc_score
from academic_blueprint.parameters import WINDOW_SIZE, SIGNAL_LENGTH

def windows_to_binary(windows: list, length: int=SIGNAL_LENGTH, window: int=WINDOW_SIZE) -> list:
    """Convert ground-truth anomaly windows into a flat binary array of length N with each anomaly region expanded by ±window samples. Each element of `windows` is a 3-element list or tuple [start, length, channel] where start is the first anomaly index, length is the duration in samples, and channel is the channel index (ignored for flattening — all channels are treated uniformly). The anomaly region [start, start+length-1] is expanded by ±window samples on both sides (clamped to [0, length-1]). Each resulting position within any expanded region is set to 1; all other positions are 0. Returns a flat list of ints (0 or 1) of length `length`. Returns a list of `length` zeros if `windows` is empty. Duplicate or overlapping expanded regions are handled idempotently (positions remain 1)."""
    result: list[int] = [0] * length
    if not windows:
        return result
    for w in windows:
        start: int = w[0]
        dur: int = w[1]
        expanded_start: int = max(0, start - window)
        expanded_end: int = min(length - 1, start + dur - 1 + window)
        for i in range(expanded_start, expanded_end + 1):
            result[i] = 1
    return result

def scores_to_flat(scores: list, n_channels: int, length: int=SIGNAL_LENGTH) -> list:
    """Convert a channel-aware detector score matrix into a flat per-timestep score vector by averaging across channels at each timestep."""
    if not scores or not scores[0]:
        return [0.0] * length
    outer_len = len(scores)
    inner_len = len(scores[0])
    if outer_len == n_channels and inner_len != n_channels:
        channel_major = True
    elif outer_len == length and inner_len != length:
        channel_major = False
    elif outer_len == n_channels:
        channel_major = True
    else:
        channel_major = False
    if channel_major:
        return [sum((scores[c][t] for c in range(n_channels))) / n_channels for t in range(length)]
    else:
        return [sum(row[:n_channels]) / n_channels for row in scores[:length]]

def flags_to_binary(flags: list, n_channels: int, length: int=SIGNAL_LENGTH) -> list:
    """Convert a channel-aware detector prediction (per-timestep per-channel anomaly flags) into a flat binary array of length N by applying a logical OR across channels at each timestep."""
    if not flags or not flags[0]:
        return [0] * length
    outer_len: int = len(flags)
    inner_len: int = len(flags[0])
    if outer_len == n_channels and inner_len != n_channels:
        channel_major = True
    elif outer_len == length and inner_len != length:
        channel_major = False
    elif outer_len == n_channels:
        channel_major = True
    else:
        channel_major = False
    result: list[int] = [0] * length
    if channel_major:
        for t in range(length):
            for c in range(n_channels):
                if flags[c][t]:
                    result[t] = 1
                    break
    else:
        for t in range(min(outer_len, length)):
            for c in range(inner_len):
                if flags[t][c]:
                    result[t] = 1
                    break
    return result

def compute_f1(predicted: list, ground_truth: list, window: int) -> float:
    """Compute the F1-score (harmonic mean of precision and recall) for anomaly detection using a window-tolerant matching strategy. Both `predicted` and `ground_truth` are flat binary label arrays of equal length N (1 = anomaly at that timestep, 0 = normal), as produced by `flags_to_binary` and `windows_to_binary` respectively. The `window` parameter defines the tolerance in samples: a predicted positive within ±window samples of any ground-truth positive is considered a true positive match. A predicted positive not within ±window of any ground-truth positive is a false positive. A ground-truth positive not within ±window of any predicted positive is a false negative. Precision and recall are computed from these window-tolerant TP/FP/FN counts, and F1 is their harmonic mean. Returns a float in [0.0, 1.0]. Returns 0.0 if there are no predicted positives and no ground-truth positives. Returns 0.0 if either list is empty. Returns 0.0 if predicted and ground_truth have different lengths."""
    if not predicted or not ground_truth:
        return 0.0
    if len(predicted) != len(ground_truth):
        return 0.0
    pred_pos = [i for i, v in enumerate(predicted) if v]
    gt_pos = [i for i, v in enumerate(ground_truth) if v]
    if not pred_pos and (not gt_pos):
        return 0.0
    if not pred_pos:
        return 0.0
    if not gt_pos:
        return 0.0
    tp = _count_window_tolerant_matches(pred_pos, gt_pos, window)
    precision = tp / len(pred_pos)
    recall = tp / len(gt_pos)
    if precision + recall == 0.0:
        return 0.0
    return 2.0 * precision * recall / (precision + recall)

def compute_precision(predicted: list, ground_truth: list, window: int) -> float:
    """Compute the precision (fraction of predicted positives that are true positives under window-tolerant matching) for anomaly detection. Both `predicted` and `ground_truth` are flat binary label arrays of equal length N (1 = anomaly, 0 = normal), as produced by `flags_to_binary` and `windows_to_binary` respectively. The `window` parameter defines tolerance in samples for matching predicted positives to ground-truth positives: a predicted positive within ±window of any ground-truth positive is a true positive, otherwise a false positive. Returns a float in [0.0, 1.0]. Returns 0.0 if there are no predicted positives. Returns 0.0 if either list is empty. Returns 0.0 if predicted and ground_truth have different lengths."""
    if not predicted or not ground_truth:
        return 0.0
    if len(predicted) != len(ground_truth):
        return 0.0
    pred_pos = [i for i, v in enumerate(predicted) if v]
    gt_pos = [i for i, v in enumerate(ground_truth) if v]
    if not pred_pos:
        return 0.0
    if not gt_pos:
        return 0.0
    tp = _count_window_tolerant_matches(pred_pos, gt_pos, window)
    return tp / len(pred_pos)

def compute_recall(predicted: list, ground_truth: list, window: int) -> float:
    """Compute the recall (fraction of ground-truth positives that are detected under window-tolerant matching) for anomaly detection. Both `predicted` and `ground_truth` are flat binary label arrays of equal length N (1 = anomaly, 0 = normal), as produced by `flags_to_binary` and `windows_to_binary` respectively. The `window` parameter defines tolerance in samples for matching ground-truth positives to predicted positives: a ground-truth positive within ±window of any predicted positive is detected (true positive), otherwise a false negative. Returns a float in [0.0, 1.0]. Returns 0.0 if there are no ground-truth positives. Returns 0.0 if either list is empty. Returns 0.0 if predicted and ground_truth have different lengths."""
    if not predicted or not ground_truth:
        return 0.0
    if len(predicted) != len(ground_truth):
        return 0.0
    pred_pos = [i for i, v in enumerate(predicted) if v]
    gt_pos = [i for i, v in enumerate(ground_truth) if v]
    if not gt_pos:
        return 0.0
    if not pred_pos:
        return 0.0
    tp = _count_window_tolerant_matches(gt_pos, pred_pos, window)
    return tp / len(gt_pos)

def compute_auc(predicted_scores: list, ground_truth: list, window: int) -> float:
    """Compute the Area Under the ROC Curve (AUC-ROC) for anomaly detection using sklearn's roc_auc_score."""
    if not predicted_scores or not ground_truth:
        return 0.0
    if len(predicted_scores) != len(ground_truth):
        return 0.0
    n: int = len(ground_truth)
    expanded_gt: list[int] = [0] * n
    in_region: bool = False
    region_start: int = 0
    for t in range(n):
        if ground_truth[t] and (not in_region):
            in_region = True
            region_start = t
        elif not ground_truth[t] and in_region:
            in_region = False
            expanded_start: int = max(0, region_start - window)
            expanded_end: int = min(n - 1, t - 1 + window)
            for i in range(expanded_start, expanded_end + 1):
                expanded_gt[i] = 1
    if in_region:
        expanded_start = max(0, region_start - window)
        expanded_end = min(n - 1, n - 1 + window)
        for i in range(expanded_start, expanded_end + 1):
            expanded_gt[i] = 1
    n_pos = sum(expanded_gt)
    n_neg = n - n_pos
    if n_pos == 0 or n_neg == 0:
        return 0.5
    return roc_auc_score(expanded_gt, predicted_scores)

def labels_to_binary(labels: list, ground_truth_windows: list, window: int) -> tuple[list, list]:
    """Convert predicted anomaly labels and ground-truth anomaly windows into binary arrays for evaluation.

    `labels` (predicted) is a flat binary label array of length N (1 = anomaly at that timestep, 0 = normal).
    `ground_truth_windows` is a list of [start, length, channel] tuples as returned by `generate_signal`.
    The ground-truth windows are converted to a flat binary array with each anomaly region expanded
    by ±window samples using the provided `window` parameter.
    Returns a tuple of two flat binary lists of equal length N: the first element is the predicted array
    (as a list), and the second is the expanded ground-truth binary array. Both contain only 0s and 1s.
    The length N is inferred from the length of `labels`. Returns ([], []) only if `labels` is empty.
    """
    if not labels:
        return ([], [])
    n: int = len(labels)
    gt_binary: list[int] = windows_to_binary(ground_truth_windows, length=n, window=window)
    return (list(labels), gt_binary)

def _count_window_tolerant_matches(indices_a: list[int], indices_b: list[int], window: int) -> int:
    """Count elements in indices_a that have at least one match in indices_b within ±window samples."""
    if not indices_b:
        return 0
    sorted_b = sorted(indices_b)
    n_b = len(sorted_b)
    count = 0
    for a in indices_a:
        lo = 0
        hi = n_b - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if sorted_b[mid] < a:
                lo = mid + 1
            else:
                hi = mid - 1
        found = False
        for idx in (lo - 1, lo):
            if 0 <= idx < n_b and abs(sorted_b[idx] - a) <= window:
                found = True
                break
        if found:
            count += 1
    return count
