"""Computes anomaly detection metrics (precision, recall, F1 score, detection delay) by comparing predicted anomaly locations against ground truth annotations, with a helper to aggregate multi-channel ground-truth annotations into per-sample binary labels."""

import numpy as np


def aggregate_channel_labels(annotations: list[dict], n_channels: int, n_samples: int) -> list[int]:
    """Converts a list of multi-channel ground-truth anomaly annotations into a single per-sample binary label list.

    Each annotation dict has keys 'channel' (int), 'start' (int, 0-based sample index),
    and 'duration' (int, number of samples). A boolean matrix of shape (n_channels, n_samples)
    is built by setting entries to True for each sample index in [start, start+duration)
    on the annotated channel. The returned list of length n_samples is the row-wise maximum
    across channels: a sample is labelled 1 if any channel has an anomaly at that position,
    otherwise 0. Returns a list of int (0 or 1). If annotations is empty, returns a list of
    n_samples zeros. Out-of-bounds start or start+duration values are clipped to [0, n_samples).
    """
    matrix = np.zeros((n_channels, n_samples), dtype=bool)
    for ann in annotations:
        ch = ann['channel']
        start = max(0, ann['start'])
        end = min(n_samples, ann['start'] + ann['duration'])
        if start < end:
            matrix[ch, start:end] = True
    return np.max(matrix, axis=0).astype(int).tolist()


def compute_precision_recall(predicted: list[int], ground_truth: list[int]) -> tuple[float, float]:
    """Computes precision and recall by comparing predicted and ground truth binary anomaly labels at the sample level.

    Precision is the fraction of predicted anomaly samples that are true anomalies;
    recall is the fraction of true anomaly samples that were detected. Both values
    are floats in [0.0, 1.0]. When there are no predicted positives, precision is 0.0;
    when there are no true positives, recall is 0.0. Inputs must be equal-length lists
    of int (0 or 1), where 1 indicates anomaly. If the lists are empty, both precision
    and recall are 0.0.
    """
    if len(predicted) == 0 or len(ground_truth) == 0:
        return (0.0, 0.0)
    true_positive = 0
    predicted_positives = 0
    actual_positives = 0
    for p, g in zip(predicted, ground_truth):
        if p == 1:
            predicted_positives += 1
        if g == 1:
            actual_positives += 1
        if p == 1 and g == 1:
            true_positive += 1
    precision = float(true_positive / predicted_positives) if predicted_positives > 0 else 0.0
    recall = float(true_positive / actual_positives) if actual_positives > 0 else 0.0
    return (precision, recall)


def compute_f1(predicted: list[int], ground_truth: list[int]) -> float:
    """Computes the harmonic mean of precision and recall (F1 score) from predicted and ground truth binary anomaly labels.

    Returns a float in [0.0, 1.0]. If both precision and recall are zero, returns 0.0.
    Uses the same sample-level comparison as compute_precision_recall with identical
    input conventions (lists of int 0 or 1).
    """
    precision, recall = compute_precision_recall(predicted, ground_truth)
    if precision + recall == 0.0:
        return 0.0
    return float(2.0 * precision * recall / (precision + recall))


def compute_detection_delay(predicted_starts: list[int], true_starts: list[int]) -> float:
    """Computes the average detection delay in samples by greedily matching each predicted
    anomaly start to the nearest unmatched true anomaly start and averaging the absolute
    sample differences. Returns a non-negative float. If either list is empty, returns 0.0.
    Both inputs are lists of int representing 0-based sample indices where anomaly intervals begin.
    """
    if not predicted_starts or not true_starts:
        return 0.0
    remaining = list(true_starts)
    delays: list[float] = []
    for pred in predicted_starts:
        if not remaining:
            break
        nearest_idx = min(range(len(remaining)), key=lambda i: abs(pred - remaining[i]))
        delays.append(float(abs(pred - remaining[nearest_idx])))
        remaining.pop(nearest_idx)
    if not delays:
        return 0.0
    return sum(delays) / len(delays)


def compute_all_metrics(predicted: list[int], ground_truth: list[int]) -> dict[str, float]:
    """Computes all evaluation metrics and returns them as a dict with exactly four keys:
    'precision' (float in [0.0, 1.0]), 'recall' (float in [0.0, 1.0]), 'f1_score'
    (float in [0.0, 1.0]), and 'detection_delay' (non-negative float, samples).

    Both predicted and ground_truth are per-sample binary anomaly label lists (int 0 or 1),
    obtained for ground truth by calling aggregate_channel_labels on the annotation dicts
    produced by data_generator. Internally derives predicted_starts and true_starts by
    scanning each label list for 0-to-1 transitions (positions where the label changes from
    0 to 1, or the first sample if the label is already 1), then passes those derived start
    lists to the detection-delay logic. If no anomalies are present in a label list, the
    corresponding starts list is empty. All edge cases are handled identically to the
    individual metric functions: empty inputs yield zero-valued metrics.
    """
    precision, recall = compute_precision_recall(predicted, ground_truth)
    f1_score = compute_f1(predicted, ground_truth)
    predicted_starts = _extract_starts(predicted)
    true_starts = _extract_starts(ground_truth)
    detection_delay = compute_detection_delay(predicted_starts, true_starts)
    return {'precision': precision, 'recall': recall, 'f1_score': f1_score, 'detection_delay': detection_delay}


def _extract_starts(labels: list[int]) -> list[int]:
    """Returns indices where the binary label list transitions from 0 to 1 (anomaly onset)."""
    starts: list[int] = []
    if not labels:
        return starts
    if labels[0] == 1:
        starts.append(0)
    for i in range(1, len(labels)):
        if labels[i] == 1 and labels[i - 1] == 0:
            starts.append(i)
    return starts
