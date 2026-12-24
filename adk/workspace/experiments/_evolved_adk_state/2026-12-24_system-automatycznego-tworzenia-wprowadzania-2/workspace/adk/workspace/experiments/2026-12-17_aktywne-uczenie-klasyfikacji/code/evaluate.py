"""Compute aggregated evaluation metrics (accuracy, F1 macro, AUC of learning curve, labels to target threshold) from raw per-round experiment results produced by experiment_runner."""
from academic_blueprint.parameters import TARGET_ACCURACY_THRESHOLD
import numpy as np
from sklearn.metrics import accuracy_score, f1_score

def compute_accuracy(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Compute classification accuracy as the fraction of correctly predicted labels. Returns a float in [0, 1]. Both inputs are 1-D integer arrays of equal length. If either input is empty, returns 0.0."""
    if len(y_true) == 0 or len(y_pred) == 0:
        return 0.0
    return float(accuracy_score(y_true, y_pred))

def compute_f1_macro(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Compute macro-averaged F1 score (unweighted mean of per-class F1 scores). Returns a float in [0, 1]. Both inputs are 1-D integer arrays of equal length. If either input is empty, returns 0.0."""
    if len(y_true) == 0 or len(y_pred) == 0:
        return 0.0
    return float(f1_score(y_true, y_pred, average='macro'))

def compute_auc_learning_curve(budgets: list, scores: list) -> float:
    """Compute the area under the learning curve via trapezoidal integration of scores with respect to budgets. budgets and scores are parallel lists (or arrays) of equal length, sorted by increasing budget. Returns a float. The AUC is normalized by the budget range so it falls in a comparable scale across experiments: the raw trapezoidal integral divided by (max(budgets) - min(budgets)) if the range is positive, otherwise the mean of scores. If the lists have fewer than two elements, returns the mean of scores (or 0.0 if empty)."""
    if len(budgets) == 0 or len(scores) == 0:
        return 0.0
    if len(budgets) == 1 or len(scores) == 1:
        return float(np.mean(scores))
    budgets_arr = np.asarray(budgets, dtype=float)
    scores_arr = np.asarray(scores, dtype=float)
    raw_auc = float(np.trapezoid(scores_arr, budgets_arr))
    budget_range = float(budgets_arr.max() - budgets_arr.min())
    if budget_range > 0:
        return raw_auc / budget_range
    return float(np.mean(scores_arr))

def compute_labels_to_threshold(budgets: list, scores: list, threshold: float) -> int:
    """Find the smallest budget at which the score first reaches or exceeds the given threshold. budgets is a list of integer or float budget values (number of labeled samples at each round), sorted by increasing budget. scores is a parallel list of metric values (e.g. accuracy) at each budget. threshold is a float in (0, 1]. Returns the budget value as an int — the first budget where scores[i] >= threshold. If the threshold is never reached, returns -1."""
    if len(budgets) == 0 or len(scores) == 0:
        return -1
    for b, s in zip(budgets, scores):
        if s >= threshold:
            return int(b)
    return -1

def evaluate_experiment_results(results: list) -> list:
    """Aggregate raw per-round experiment results into summary metric rows.

    Groups by (method, dataset), computes four summary metrics per group
    plus aggregate rows (empty setting) for each method and metric.
    """
    from collections import defaultdict
    _NON_SETTING_KEYS = {'method', 'strategy', 'dataset', 'seed', 'budgets', 'accuracy', 'f1_macro', 'full_model_accuracy'}
    groups: dict = defaultdict(list)
    for entry in results:
        method = entry.get('method', entry.get('strategy'))
        setting_keys = sorted((k for k in entry if k not in _NON_SETTING_KEYS))
        setting_parts = [f'{k}={entry[k]}' for k in setting_keys]
        setting_str = ';'.join(setting_parts)
        key = (method, entry['dataset'], setting_str)
        groups[key].append(entry)
    metric_names = ['accuracy', 'f1_macro', 'auc_learning_curve', 'labels_to_target']
    per_method_metrics: dict = defaultdict(lambda: defaultdict(list))
    all_rows: list = []
    for (method, dataset, setting_str), entries in groups.items():
        n_seeds = len(entries)
        all_acc_means: list = []
        all_f1_means: list = []
        auc_values: list = []
        labels_to_target_values: list = []
        for entry in entries:
            all_acc_means.append(float(np.mean(entry['accuracy'])))
            all_f1_means.append(float(np.mean(entry['f1_macro'])))
            auc = compute_auc_learning_curve(entry['budgets'], entry['accuracy'])
            auc_values.append(auc)
            ltt = compute_labels_to_threshold(entry['budgets'], entry['accuracy'], TARGET_ACCURACY_THRESHOLD)
            labels_to_target_values.append(ltt)
        for metric_name, values, std in [('accuracy', all_acc_means, float(np.std(all_acc_means))), ('f1_macro', all_f1_means, float(np.std(all_f1_means))), ('auc_learning_curve', auc_values, float(np.std(auc_values))), ('labels_to_target', labels_to_target_values, float(np.std(labels_to_target_values)))]:
            mean_val = float(np.mean(values))
            row = {'method': method, 'metric': metric_name, 'value': mean_val, 'std_dev': std, 'n_runs': n_seeds, 'setting': setting_str}
            all_rows.append(row)
            per_method_metrics[method][metric_name].append((mean_val, std, n_seeds))
    for method, metrics_dict in per_method_metrics.items():
        for metric_name, entries_list in metrics_dict.items():
            total_n_runs = sum((e[2] for e in entries_list))
            weighted_value = sum((e[0] * e[2] for e in entries_list)) / total_n_runs
            aggregate_std = float(np.sqrt(sum((e[2] * (e[0] - weighted_value) ** 2 for e in entries_list)) / total_n_runs))
            aggregate_row = {'method': method, 'metric': metric_name, 'value': float(weighted_value), 'std_dev': aggregate_std, 'n_runs': total_n_runs, 'setting': ''}
            all_rows.append(aggregate_row)
    return all_rows
