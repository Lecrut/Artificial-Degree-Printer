"""Compute evaluation metrics (per-round test accuracy statistics, cross-run variance, final accuracy mean and std) from simulation output dictionaries and aggregate them into a tidy results DataFrame with method, metric, value, std_dev, n_runs, and setting columns."""
import numpy as np
import pandas as pd

def compute_metrics(results: dict) -> dict:
    """Extract evaluation metrics from a single simulation run's output dict as returned by a training function (e.g. train_fedavg, train_fedprox, train_adaptive_fedprox). The input dict is read for per-round accuracy using the key 'round_accuracies' as the primary lookup; if that key is absent, the function falls back to 'accuracy'. The value at whichever key is found must be a list of floats where accuracy[r] is the test accuracy measured after round r. Returns a dict with the following keys named literally: 'test_accuracy' — a list of floats directly copied from the per-round accuracy sequence found under 'round_accuracies' or 'accuracy' (primary key takes precedence), preserving per-round values; 'final_accuracy' — a float representing the test accuracy in the last round (last element of the accuracy list); 'mean_accuracy' — a float, the arithmetic mean of all per-round accuracy values; 'final_loss' — a float, the average training loss in the last round (from the 'loss' key of the input), or 0.0 if the 'loss' list is absent or empty. If both 'round_accuracies' and 'accuracy' keys are missing or the resolved list is empty, all derived scalar metrics are 0.0 and 'test_accuracy' is an empty list. This function operates on exactly one simulation run (one seed, one setting); cross-run aggregation is handled by aggregate_results."""
    if 'round_accuracies' in results:
        accuracies = results['round_accuracies']
    elif 'accuracy' in results:
        accuracies = results['accuracy']
    else:
        accuracies = []
    loss = results.get('loss') or []
    test_accuracy: list[float] = [float(a) for a in accuracies]
    if not test_accuracy:
        return {'test_accuracy': [], 'final_accuracy': 0.0, 'mean_accuracy': 0.0, 'final_loss': 0.0}
    final_accuracy: float = float(test_accuracy[-1])
    mean_accuracy: float = float(np.mean(test_accuracy))
    if loss:
        last_loss = loss[-1]
        final_loss: float = float(np.mean(last_loss)) if isinstance(last_loss, (list, tuple, np.ndarray)) else float(last_loss)
    else:
        final_loss = 0.0
    return {'test_accuracy': test_accuracy, 'final_accuracy': final_accuracy, 'mean_accuracy': mean_accuracy, 'final_loss': final_loss}

def aggregate_results(all_results: list[dict]) -> pd.DataFrame:
    """Aggregate a list of per-run metric dicts (each as returned by compute_metrics, with additional metadata keys attached by the caller) into a tidy results DataFrame suitable for writing to results.csv. Each element of all_results must carry the following metadata keys in addition to the compute_metrics output: '_method' (str, the algorithm name such as 'fedavg', 'fedprox', or 'adaptive_fedprox'), '_alpha' (float, the Dirichlet alpha level), '_straggler_rate' (float, the straggler rate). Any other metadata keys on the run dict (e.g. '_mu_level') are ignored for grouping purposes; they are run-level parameters, not swept factors. The function reads the 'final_accuracy' key from each run's metric dict for cross-run aggregation. The returned DataFrame has columns exactly: 'method' (str), 'metric' (str), 'value' (float), 'std_dev' (float), 'n_runs' (int), 'setting' (str). The 'metric' column takes exactly one of the outline metric names: 'test_accuracy_variance' (population variance of final accuracies across runs in the group), 'final_test_accuracy_mean' (arithmetic mean of final accuracies across runs), 'final_test_accuracy_std' (population standard deviation of final accuracies across runs). For each (method, metric) pair the function produces one row per distinct setting formed by (alpha, straggler_rate) plus one aggregate row with setting='' that pools over all settings for that method and metric. The 'std_dev' column holds the population standard deviation of the final accuracy across runs belonging to that row's group: for a per-setting row the std_dev is computed over runs in that specific setting, and for the aggregate row (setting='') the std_dev is computed over all runs pooled across every setting for that method and metric. The 'n_runs' column holds the total number of runs aggregated into each row's group. For a per-setting row, n_runs is the count of runs in that setting. For the aggregate row (setting=''), n_runs equals the total number of runs across all settings for that (method, metric) pair — i.e. it is the same value on every aggregate row of the same method, and it equals the sum of n_runs across all per-setting rows for that method and metric. This means the aggregate row's n_runs is consistent with the overall run count for the method regardless of how many settings exist. The 'setting' column is a semicolon-delimited string of key=value pairs containing exactly the swept factors: 'alpha' and 'straggler_rate' (e.g. 'alpha=0.1;straggler_rate=0.0'). Other run-level metadata keys such as '_mu_level' are excluded from the setting string and do not affect grouping, so runs sharing the same (alpha, straggler_rate) are aggregated together into one setting group regardless of their _mu_level value. The aggregate row uses an empty string for setting. The DataFrame is sorted by method, then metric, then setting (aggregate row with empty setting sorted first within each metric group). Returns an empty DataFrame with the correct columns if all_results is empty."""
    _COLUMNS = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
    if not all_results:
        return pd.DataFrame(columns=_COLUMNS)

    def _group_stats(values: np.ndarray, metric: str) -> tuple[float, float, int]:
        if metric == 'test_accuracy_variance':
            val = float(np.var(values, ddof=0))
        elif metric == 'final_test_accuracy_mean':
            val = float(np.mean(values))
        else:
            val = float(np.std(values, ddof=0))
        sd = float(np.std(values, ddof=0))
        return (val, sd, len(values))
    rows: list[dict[str, str | float | int]] = []
    groups: dict[tuple[str, str], dict[tuple[float, float], list[float]]] = {}
    for entry in all_results:
        method = entry['_method']
        alpha = float(entry.get('_alpha', 0.0))
        sr = float(entry.get('_straggler_rate', 0.0))
        fa = float(entry['final_accuracy'])
        setting_key = (alpha, sr)
        for metric in ('test_accuracy_variance', 'final_test_accuracy_mean', 'final_test_accuracy_std'):
            gkey = (method, metric)
            if gkey not in groups:
                groups[gkey] = {}
            if setting_key not in groups[gkey]:
                groups[gkey][setting_key] = []
            groups[gkey][setting_key].append(fa)
    for (method, metric), settings in groups.items():
        all_fa: list[float] = []
        for sk, accs in settings.items():
            all_fa.extend(accs)
            alpha_val, sr_val = sk
            setting_str = f'alpha={alpha_val};straggler_rate={sr_val}'
            v, sd, n = _group_stats(np.array(accs), metric)
            rows.append({'method': method, 'metric': metric, 'value': v, 'std_dev': sd, 'n_runs': n, 'setting': setting_str})
        v, sd, n = _group_stats(np.array(all_fa), metric)
        rows.append({'method': method, 'metric': metric, 'value': v, 'std_dev': sd, 'n_runs': n, 'setting': ''})
    df = pd.DataFrame(rows, columns=_COLUMNS)
    df.sort_values(['method', 'metric', 'setting'], inplace=True)
    df.reset_index(drop=True, inplace=True)
    return df
