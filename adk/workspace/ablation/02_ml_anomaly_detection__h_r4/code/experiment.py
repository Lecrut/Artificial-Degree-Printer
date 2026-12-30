"""Orchestrates the full experiment: for each repetition, seed, anomaly type, and severity level
generates data, runs both detectors, evaluates results; additionally sweeps RSSL hyperparameter
grids to produce sensitivity analysis results, and writes all rows to tidy results.csv."""
import numpy as np
import pandas as pd
import params
from data_generator import generate_dataset
from baseline_zscore import detect
from method_rssl import RSSLDetector
from evaluation import evaluate
_METRICS: list[str] = ['precision', 'recall', 'f1']

def _apply_smoke_overrides() -> None:
    """Applies SMOKE_OVERRIDES from params to the module-level attributes."""
    for key, value in params.SMOKE_OVERRIDES.items():
        setattr(params, key, value)

def _format_setting(pairs: list[tuple[str, str]]) -> str:
    """Formats a list of (key, value) pairs into a semicolon-delimited string."""
    if not pairs:
        return ''
    return ';'.join((f'{k}={v}' for k, v in pairs))

def _aggregate_runs(all_metrics: list[dict[str, float]]) -> tuple[float, float, int]:
    """Computes mean, standard deviation (ddof=1) and count from a list of metric dicts."""
    values = np.array([v for d in all_metrics for v in d.values()])
    mean_val = float(np.mean(values))
    std_val = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
    return (mean_val, std_val, len(values))

def _make_row(method: str, metric: str, value: float, std_dev: float, n_runs: int, setting: str) -> dict[str, object]:
    """Creates a single result row dictionary."""
    return {'method': method, 'metric': metric, 'value': round(value, 6), 'std_dev': round(std_dev, 6), 'n_runs': n_runs, 'setting': setting}

def run_experiment() -> None:
    """Orchestrates the full anomaly-detection experiment and writes tidy results to results.csv."""
    _apply_smoke_overrides()
    n_channels = params.N_CHANNELS
    n_samples = params.N_SAMPLES_NORMAL
    anomaly_rate = params.ANOMALY_RATE
    anomaly_types = params.ANOMALY_TYPE_LEVELS
    severity_levels = params.SEVERITY_LEVELS
    n_repetitions = params.N_REPETITIONS
    seeds = params.RANDOM_SEEDS
    z_threshold = params.Z_SCORE_THRESHOLD
    main_records: list[dict] = []
    for rep_idx in range(n_repetitions):
        seed = seeds[rep_idx % len(seeds)]
        for anomaly_type in anomaly_types:
            for severity in severity_levels:
                data = generate_dataset(n_channels=n_channels, n_samples=n_samples, anomaly_rate=anomaly_rate, anomaly_type=anomaly_type, severity=severity, seed=seed)
                X = data['X']
                y_true = [int(v) for v in data['y_true']]
                y_pred_z = [int(v) for v in detect(X, z_threshold)]
                metrics_z = evaluate(y_true, y_pred_z)
                detector = RSSLDetector(n_subspaces=params.RSSL_N_SUBSPACES, subspace_dim=params.RSSL_SUBSPACE_DIM, bootstrap_fraction=params.RSSL_BOOTSTRAP_FRACTION, cutoff_quantile=params.RSSL_CUTOFF_QUANTILE)
                detector.fit(X)
                y_pred_rssl = [int(v) for v in detector.predict(X)]
                metrics_rssl = evaluate(y_true, y_pred_rssl)
                main_records.append({'method': 'zscore', 'anomaly_type': anomaly_type, 'severity': severity, 'rep_idx': rep_idx, 'metrics': metrics_z})
                main_records.append({'method': 'rssl', 'anomaly_type': anomaly_type, 'severity': severity, 'rep_idx': rep_idx, 'metrics': metrics_rssl})
    rows: list[dict] = []
    for method in ['zscore', 'rssl']:
        for metric in _METRICS:
            condition_keys: dict[tuple, list[float]] = {}
            all_vals: list[float] = []
            for rec in main_records:
                if rec['method'] != method:
                    continue
                cond = (rec['anomaly_type'], rec['severity'])
                val = rec['metrics'][metric]
                condition_keys.setdefault(cond, []).append(val)
                all_vals.append(val)
            for (atyp, sev), vals in sorted(condition_keys.items()):
                arr = np.array(vals)
                mean_v = float(np.mean(arr))
                std_v = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
                setting_str = _format_setting([('anomaly_type', atyp), ('severity', sev)])
                rows.append(_make_row(method, metric, mean_v, std_v, len(arr), setting_str))
            agg_arr = np.array(all_vals)
            agg_mean = float(np.mean(agg_arr))
            agg_std = float(np.std(agg_arr, ddof=1)) if len(agg_arr) > 1 else 0.0
            rows.append(_make_row(method, metric, agg_mean, agg_std, len(all_vals), ''))
    sensitivity_fixed_type = 'correlation_break'
    sensitivity_fixed_severity = 'medium'
    grids_spec: list[tuple[str, list]] = [('n_subspaces', params.RSSL_N_SUBSPACES_GRID), ('subspace_dim', params.RSSL_SUBSPACE_DIM_GRID), ('cutoff_quantile', params.RSSL_CUTOFF_QUANTILE_GRID)]
    for param_name, grid_values in grids_spec:
        for grid_val in grid_values:
            n_sub = params.RSSL_N_SUBSPACES
            sub_dim = params.RSSL_SUBSPACE_DIM
            boot_frac = params.RSSL_BOOTSTRAP_FRACTION
            cutoff_q = params.RSSL_CUTOFF_QUANTILE
            if param_name == 'n_subspaces':
                n_sub = grid_val
            elif param_name == 'subspace_dim':
                if grid_val > n_channels:
                    continue
                sub_dim = grid_val
            elif param_name == 'cutoff_quantile':
                cutoff_q = grid_val
            rep_vals: dict[str, list[float]] = {m: [] for m in _METRICS}
            for rep_idx in range(n_repetitions):
                seed = seeds[rep_idx % len(seeds)]
                data = generate_dataset(n_channels=n_channels, n_samples=n_samples, anomaly_rate=anomaly_rate, anomaly_type=sensitivity_fixed_type, severity=sensitivity_fixed_severity, seed=seed)
                X = data['X']
                y_true = [int(v) for v in data['y_true']]
                detector = RSSLDetector(n_subspaces=n_sub, subspace_dim=sub_dim, bootstrap_fraction=boot_frac, cutoff_quantile=cutoff_q)
                detector.fit(X)
                y_pred = [int(v) for v in detector.predict(X)]
                metrics = evaluate(y_true, y_pred)
                for m in _METRICS:
                    rep_vals[m].append(metrics[m])
            setting_str = _format_setting([(param_name, str(grid_val))])
            for m in _METRICS:
                arr = np.array(rep_vals[m])
                mean_v = float(np.mean(arr))
                std_v = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
                rows.append(_make_row('rssl', m, mean_v, std_v, len(arr), setting_str))
    df = pd.DataFrame(rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df.to_csv('results.csv', index=False)
