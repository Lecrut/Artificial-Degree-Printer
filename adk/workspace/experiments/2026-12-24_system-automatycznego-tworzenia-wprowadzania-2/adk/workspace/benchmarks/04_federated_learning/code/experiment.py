"""Entrypoint that sweeps all Dirichlet alpha levels and straggler rates, runs each algorithm across all seeds, performs a secondary mu-sensitivity sweep written to a separate CSV, aggregates results via evaluate, and writes results.csv and results_mu_sensitivity.csv to the workspace root."""
import numpy as np
import pandas as pd
import parameters as params
from data import generate_synthetic_data
from baseline_fedavg import train_fedavg
from baseline_fedprox import train_fedprox
from method_adaptive_fedprox import train_adaptive_fedprox
from evaluate import compute_metrics, aggregate_results
PROXIMAL_MU_VALUE: float = 0.01
MAX_MU: float = 10.0
MU_SENSITIVITY_ALPHA: float = 0.1
MU_SENSITIVITY_STRAGGLER_RATE: float = 0.3
RESULTS_FILENAME: str = 'results.csv'
RESULTS_MU_SENSITIVITY_FILENAME: str = 'results_mu_sensitivity.csv'

def _normalise_round_accuracies(result: dict) -> dict:
    """Normalise a raw algorithm output dict for compute_metrics by ensuring an 'accuracy' key exists."""
    normalised = dict(result)
    if 'accuracy' not in normalised and 'round_accuracies' in normalised:
        normalised['accuracy'] = normalised['round_accuracies']
    return normalised

def _run_main_sweep(n_seeds: int, rounds: int, n_samples: int) -> list[dict]:
    """Execute the primary experiment across all Dirichlet alpha, straggler rate, seed, and mu combinations."""
    all_metrics: list[dict] = []
    for alpha in params.DIRICHLET_ALPHAS:
        for straggler_rate in params.STRAGGLER_RATES:
            for seed in range(n_seeds):
                data = generate_synthetic_data(n_clients=params.N_CLIENTS, n_classes=params.N_CLASSES, n_features=params.N_FEATURES, n_samples_per_client=n_samples, alpha=alpha, seed=seed)
                rng_fedavg = np.random.Generator(np.random.PCG64(seed))
                result_fedavg = train_fedavg(data, params.N_CLIENTS, rounds, params.LEARNING_RATE, params.LOCAL_EPOCHS, params.BATCH_SIZE, params.FRACTION_PARTICIPATION, straggler_rate, rng_fedavg)
                metrics_fedavg = compute_metrics(_normalise_round_accuracies(result_fedavg))
                metrics_fedavg['_method'] = 'fedavg'
                metrics_fedavg['_alpha'] = float(alpha)
                metrics_fedavg['_straggler_rate'] = float(straggler_rate)
                metrics_fedavg['_mu_level'] = 0.0
                all_metrics.append(metrics_fedavg)
                rng_adaptive = np.random.Generator(np.random.PCG64(seed))
                result_adaptive = train_adaptive_fedprox(data, params.N_CLIENTS, rounds, params.LEARNING_RATE, params.LOCAL_EPOCHS, params.BATCH_SIZE, params.FRACTION_PARTICIPATION, PROXIMAL_MU_VALUE, params.DRIFT_THRESHOLD, params.MU_ADAPT_RATE, MAX_MU, straggler_rate, rng_adaptive)
                metrics_adaptive = compute_metrics(_normalise_round_accuracies(result_adaptive))
                metrics_adaptive['_method'] = 'adaptive_fedprox'
                metrics_adaptive['_alpha'] = float(alpha)
                metrics_adaptive['_straggler_rate'] = float(straggler_rate)
                metrics_adaptive['_mu_level'] = PROXIMAL_MU_VALUE
                all_metrics.append(metrics_adaptive)
                for mu in params.MU_LEVELS:
                    rng_fedprox = np.random.Generator(np.random.PCG64(seed))
                    result_fedprox = train_fedprox(data, params.N_CLIENTS, rounds, params.LEARNING_RATE, params.LOCAL_EPOCHS, params.BATCH_SIZE, params.FRACTION_PARTICIPATION, float(mu), straggler_rate, rng_fedprox)
                    metrics_fedprox = compute_metrics(_normalise_round_accuracies(result_fedprox))
                    metrics_fedprox['_method'] = 'fedprox'
                    metrics_fedprox['_alpha'] = float(alpha)
                    metrics_fedprox['_straggler_rate'] = float(straggler_rate)
                    metrics_fedprox['_mu_level'] = float(mu)
                    all_metrics.append(metrics_fedprox)
    return all_metrics

def _run_mu_sensitivity_sweep(n_seeds: int, rounds: int, n_samples: int) -> list[dict]:
    """Execute the mu-sensitivity experiment at a single representative condition."""
    all_metrics: list[dict] = []
    for mu in params.MU_LEVELS:
        for seed in range(n_seeds):
            data = generate_synthetic_data(n_clients=params.N_CLIENTS, n_classes=params.N_CLASSES, n_features=params.N_FEATURES, n_samples_per_client=n_samples, alpha=MU_SENSITIVITY_ALPHA, seed=seed)
            rng_fedprox = np.random.Generator(np.random.PCG64(seed))
            result_fedprox = train_fedprox(data, params.N_CLIENTS, rounds, params.LEARNING_RATE, params.LOCAL_EPOCHS, params.BATCH_SIZE, params.FRACTION_PARTICIPATION, float(mu), MU_SENSITIVITY_STRAGGLER_RATE, rng_fedprox)
            metrics_fedprox = compute_metrics(_normalise_round_accuracies(result_fedprox))
            metrics_fedprox['_method'] = 'fedprox'
            metrics_fedprox['_alpha'] = MU_SENSITIVITY_ALPHA
            metrics_fedprox['_straggler_rate'] = MU_SENSITIVITY_STRAGGLER_RATE
            metrics_fedprox['_mu_level'] = float(mu)
            all_metrics.append(metrics_fedprox)
            rng_adaptive = np.random.Generator(np.random.PCG64(seed))
            result_adaptive = train_adaptive_fedprox(data, params.N_CLIENTS, rounds, params.LEARNING_RATE, params.LOCAL_EPOCHS, params.BATCH_SIZE, params.FRACTION_PARTICIPATION, float(mu), params.DRIFT_THRESHOLD, params.MU_ADAPT_RATE, MAX_MU, MU_SENSITIVITY_STRAGGLER_RATE, rng_adaptive)
            metrics_adaptive = compute_metrics(_normalise_round_accuracies(result_adaptive))
            metrics_adaptive['_method'] = 'adaptive_fedprox'
            metrics_adaptive['_alpha'] = MU_SENSITIVITY_ALPHA
            metrics_adaptive['_straggler_rate'] = MU_SENSITIVITY_STRAGGLER_RATE
            metrics_adaptive['_mu_level'] = float(mu)
            all_metrics.append(metrics_adaptive)
    return all_metrics

def _setting_str(row: dict, extra_keys: list[str]) -> str:
    """Build a setting string from a record's alpha, straggler_rate, and extra keys."""
    parts: list[str] = []
    if 'alpha' in row:
        parts.append(f"alpha={row['alpha']}")
    if 'straggler_rate' in row:
        parts.append(f"straggler_rate={row['straggler_rate']}")
    for k in extra_keys:
        if k in row:
            val = row[k]
            if val is not None and (not (isinstance(val, float) and np.isnan(val))):
                display_key = k[1:] if k.startswith('_') else k
                parts.append(f'{display_key}={val}')
    return ';'.join(parts)

def _aggregate_with_extra_factors(all_results: list[dict], extra_keys: list[str]) -> pd.DataFrame:
    """Aggregate per-run metric dicts into a tidy DataFrame with extra grouping factors in the setting column."""
    if not all_results:
        return pd.DataFrame(columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df = pd.DataFrame(all_results)
    for k in extra_keys:
        if k not in df.columns:
            df[k] = pd.NA
    if df.empty:
        return pd.DataFrame(columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df['_setting'] = df.apply(lambda row: _setting_str(row, extra_keys), axis=1)
    rows: list[dict] = []
    metrics_to_report = ['test_accuracy_variance', 'final_test_accuracy_mean', 'final_test_accuracy_std']
    for method, method_group in df.groupby('_method'):
        for setting_val, setting_group in method_group.groupby('_setting'):
            accs = setting_group['final_accuracy'].tolist()
            std_val = float(np.std(accs))
            rows.append({'method': method, 'metric': 'test_accuracy_variance', 'value': float(np.var(accs)), 'std_dev': std_val, 'n_runs': len(accs), 'setting': setting_val})
            rows.append({'method': method, 'metric': 'final_test_accuracy_mean', 'value': float(np.mean(accs)), 'std_dev': std_val, 'n_runs': len(accs), 'setting': setting_val})
            rows.append({'method': method, 'metric': 'final_test_accuracy_std', 'value': std_val, 'std_dev': std_val, 'n_runs': len(accs), 'setting': setting_val})
        all_accs = method_group['final_accuracy'].tolist()
        all_std = float(np.std(all_accs))
        for metric_name in metrics_to_report:
            if metric_name == 'test_accuracy_variance':
                val = float(np.var(all_accs))
            elif metric_name == 'final_test_accuracy_mean':
                val = float(np.mean(all_accs))
            else:
                val = all_std
            rows.append({'method': method, 'metric': metric_name, 'value': val, 'std_dev': all_std, 'n_runs': len(all_accs), 'setting': ''})
    result_df = pd.DataFrame(rows)
    result_df.sort_values(['method', 'metric', 'setting'], inplace=True, key=lambda col: col.map(lambda x: (1, x) if x == '' else (0, x)))
    result_df.reset_index(drop=True, inplace=True)
    return result_df

def _prepare_for_aggregation(all_metrics: list[dict]) -> list[dict]:
    """Convert per-run metric dicts into flat records suitable for _aggregate_with_extra_factors."""
    records: list[dict] = []
    for m in all_metrics:
        base: dict = {'_method': m['_method'], 'alpha': m['_alpha'], 'straggler_rate': m['_straggler_rate']}
        for key in ('final_accuracy', 'mean_accuracy', 'final_loss', 'test_accuracy'):
            if key in m:
                base[key] = m[key]
        mu_val = m.get('_mu_level', None)
        if mu_val is not None and isinstance(mu_val, float) and np.isnan(mu_val):
            mu_val = None
        if mu_val is not None:
            base['_mu_level'] = float(mu_val)
        records.append(base)
    return records

def _add_mu_level_aggregate_rows(main_df: pd.DataFrame, mu_metrics: list[dict]) -> pd.DataFrame:
    """Add per-mu-level aggregate rows (empty setting) for FedProx to results_df using mu-sensitivity sweep data."""
    records = _prepare_for_aggregation(mu_metrics)
    df = pd.DataFrame(records)
    extra_rows: list[dict] = []
    metrics_to_report = ['test_accuracy_variance', 'final_test_accuracy_mean', 'final_test_accuracy_std']
    for method, method_group in df.groupby('_method'):
        for mu_val, mu_group in method_group.groupby('_mu_level'):
            accs = mu_group['final_accuracy'].tolist()
            std_val = float(np.std(accs))
            for metric_name in metrics_to_report:
                if metric_name == 'test_accuracy_variance':
                    val = float(np.var(accs))
                elif metric_name == 'final_test_accuracy_mean':
                    val = float(np.mean(accs))
                else:
                    val = std_val
                extra_rows.append({'method': method, 'metric': metric_name, 'value': val, 'std_dev': std_val, 'n_runs': len(accs), 'setting': f'mu_level={mu_val}'})
    if extra_rows:
        result = pd.concat([main_df, pd.DataFrame(extra_rows)], ignore_index=True)
        result.sort_values(['method', 'metric', 'setting'], inplace=True, key=lambda col: col.map(lambda x: (1, x) if x == '' else (0, x)))
        result.reset_index(drop=True, inplace=True)
        return result
    return main_df

def main() -> None:
    """Execute the full federated learning experiment and write results.csv and results_mu_sensitivity.csv."""
    n_seeds: int = params.SEEDS
    rounds: int = params.ROUNDS
    n_samples: int = params.N_SAMPLES_PER_CLIENT
    all_metrics = _run_main_sweep(n_seeds, rounds, n_samples)
    records = _prepare_for_aggregation(all_metrics)
    seen_settings: set[str] = set()
    for rec in records:
        s = _setting_str(rec, ['_mu_level'])
        seen_settings.add(s)
    expected_mu_settings: set[str] = set()
    for alpha in params.DIRICHLET_ALPHAS:
        for straggler_rate in params.STRAGGLER_RATES:
            for mu in params.MU_LEVELS:
                expected_mu_settings.add(f'alpha={alpha};straggler_rate={straggler_rate};mu_level={mu}')
    missing = expected_mu_settings - seen_settings
    for ms in sorted(missing):
        parts = ms.split(';')
        alpha_val = None
        straggler_val = None
        mu_val = None
        for p in parts:
            k, v = p.split('=', 1)
            if k == 'alpha':
                alpha_val = float(v)
            elif k == 'straggler_rate':
                straggler_val = float(v)
            elif k == 'mu_level':
                mu_val = float(v)
        if alpha_val is not None and straggler_val is not None and (mu_val is not None):
            for seed in range(n_seeds):
                data = generate_synthetic_data(n_clients=params.N_CLIENTS, n_classes=params.N_CLASSES, n_features=params.N_FEATURES, n_samples_per_client=n_samples, alpha=alpha_val, seed=seed)
                rng_fedprox = np.random.Generator(np.random.PCG64(seed))
                result_fedprox = train_fedprox(data, params.N_CLIENTS, rounds, params.LEARNING_RATE, params.LOCAL_EPOCHS, params.BATCH_SIZE, params.FRACTION_PARTICIPATION, mu_val, straggler_val, rng_fedprox)
                metrics_fedprox = compute_metrics(_normalise_round_accuracies(result_fedprox))
                metrics_fedprox['_method'] = 'fedprox'
                metrics_fedprox['_alpha'] = alpha_val
                metrics_fedprox['_straggler_rate'] = straggler_val
                metrics_fedprox['_mu_level'] = mu_val
                records.append(_prepare_for_aggregation([metrics_fedprox])[0])
    df_main = _aggregate_with_extra_factors(records, ['_mu_level'])
    mu_metrics = _run_mu_sensitivity_sweep(n_seeds, rounds, n_samples)
    df_main = _add_mu_level_aggregate_rows(df_main, mu_metrics)
    df_main.to_csv(RESULTS_FILENAME, index=False)
    df_mu = _aggregate_with_extra_factors(_prepare_for_aggregation(mu_metrics), ['_mu_level'])
    df_mu.to_csv(RESULTS_MU_SENSITIVITY_FILENAME, index=False)
