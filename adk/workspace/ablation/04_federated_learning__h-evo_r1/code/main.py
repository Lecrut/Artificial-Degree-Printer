"""Entrypoint that runs the full federated learning experiment via experiment_runner, aggregates results across repetitions, writes a tidy results.csv with columns method, metric, value, std_dev, n_runs, setting, and validates that every planned level of every factor appears in the output."""
import numpy as np
import pandas as pd
from parameters import METHODS, METRICS, DIRICHLET_LEVELS, DROPOUT_RATES, FIXED_MU_VALUES
from experiment_runner import run_all_experiments

RESULTS_FILENAME: str = 'results.csv'
_METRIC_KEY_MAP: dict[str, str] = {'final_test_accuracy': 'final_accuracy', 'cross_client_loss_variance': 'mean_loss_variance'}
_ROUND_METRICS: list[str] = ['round_test_accuracy', 'round_loss_variance']
_ROUND_METRIC_KEY_MAP: dict[str, str] = {'round_test_accuracy': 'test_accuracy', 'round_loss_variance': 'loss_variance'}


def run() -> None:
    """Execute the full experiment pipeline and write results.csv to the current working directory.

    Calls run_all_experiments(), validates that every Dirichlet level, dropout rate,
    and (for fedprox_fixed) mu value is present, then produces aggregate rows grouped
    by (method, base_setting) with population std (ddof=0), per-round individual rows
    (one per round observation), cross-setting aggregate per method (setting='')
    and global aggregate per metric (method='all').
    """
    all_results: list[dict] = run_all_experiments()
    if not all_results:
        raise RuntimeError('run_all_experiments() returned empty results; no experiments were executed.')
    found_alphas: set[float] = {float(r['alpha']) for r in all_results}
    missing_alphas = [lvl for lvl in DIRICHLET_LEVELS if float(lvl) not in found_alphas]
    if missing_alphas:
        raise RuntimeError(f'Missing Dirichlet levels in experiment results: {missing_alphas}. Expected all of {DIRICHLET_LEVELS}, but only found {sorted(found_alphas)}.')
    found_drops: set[float] = {float(r['dropout_rate']) for r in all_results}
    missing_drops = [lvl for lvl in DROPOUT_RATES if float(lvl) not in found_drops]
    if missing_drops:
        raise RuntimeError(f'Missing dropout rates in experiment results: {missing_drops}. Expected all of {DROPOUT_RATES}, but only found {sorted(found_drops)}.')
    fedprox_recs = [r for r in all_results if r['method'] == 'fedprox_fixed']
    found_mus: set[float] = {float(r['mu']) for r in fedprox_recs}
    missing_mus = [lvl for lvl in FIXED_MU_VALUES if float(lvl) not in found_mus]
    if missing_mus:
        raise RuntimeError(f'Missing mu values for fedprox_fixed: {missing_mus}. Expected all of {FIXED_MU_VALUES}, but only found {sorted(found_mus)}.')

    def _make_setting(rec: dict) -> str:
        """Build semicolon-delimited key=value string encoding varied conditions."""
        parts: list[str] = [f"alpha={rec['alpha']}"]
        parts.append(f"dropout_rate={rec['dropout_rate']}")
        if rec['method'] == 'fedprox_fixed':
            parts.append(f"mu={rec['mu']}")
        return ';'.join(parts)

    def _parse_setting(setting: str) -> dict[str, str]:
        """Parse semicolon-delimited key=value pairs into a dictionary."""
        if not setting:
            return {}
        pairs: dict[str, str] = {}
        for part in setting.split(';'):
            key, _, val = part.partition('=')
            pairs[key] = val
        return pairs

    rows: list[dict] = []

    # (1) Aggregate rows: group by (method, base_setting) and compute mean/std across repetitions
    for method in METHODS:
        for metric in METRICS:
            metric_key = _METRIC_KEY_MAP[metric]
            groups: dict[str, list[float]] = {}
            for rec in all_results:
                if rec['method'] != method:
                    continue
                setting = _make_setting(rec)
                groups.setdefault(setting, []).append(float(rec[metric_key]))
            for setting in sorted(groups.keys()):
                vals = groups[setting]
                n = len(vals)
                rows.append({'method': method, 'metric': metric, 'value': float(np.mean(vals)), 'std_dev': float(np.std(vals, ddof=0)), 'n_runs': n, 'setting': setting})
            all_vals: list[float] = [v for s in groups for v in groups[s]]
            rows.append({'method': method, 'metric': metric, 'value': float(np.mean(all_vals)), 'std_dev': float(np.std(all_vals, ddof=0)), 'n_runs': len(all_vals), 'setting': ''})

    # (2) Per-round rows: one row per individual round observation with std_dev=0.0 and n_runs=1
    for rec in all_results:
        method = rec['method']
        base_setting = _make_setting(rec)
        for rnd in rec.get('rounds', []):
            rnd_idx = int(rnd['round'])
            setting_with_round = base_setting + f';round={rnd_idx}'
            for rm_name in _ROUND_METRICS:
                rm_key = _ROUND_METRIC_KEY_MAP[rm_name]
                rows.append({'method': method, 'metric': rm_name, 'value': float(rnd[rm_key]), 'std_dev': 0.0, 'n_runs': 1, 'setting': setting_with_round})

    # (3) Global aggregate rows: mean of per-method overall aggregate means
    #     so that each method contributes equally regardless of sub-settings count
    for metric in METRICS:
        method_means: list[float] = []
        for method in METHODS:
            match = [r for r in rows if r['method'] == method and r['metric'] == metric and r['setting'] == '']
            if match:
                method_means.append(match[0]['value'])
        rows.append({'method': 'all', 'metric': metric, 'value': float(np.mean(method_means)), 'std_dev': float(np.std(method_means, ddof=0)), 'n_runs': len(method_means), 'setting': ''})

    # (4) Per-level Dirichlet summary rows with setting='dirichlet=level'
    for method in METHODS:
        for metric in METRICS:
            metric_key = _METRIC_KEY_MAP[metric]
            for alpha_level in DIRICHLET_LEVELS:
                level_vals = [float(rec[metric_key]) for rec in all_results
                              if rec['method'] == method and float(rec['alpha']) == float(alpha_level)]
                if level_vals:
                    rows.append({'method': method, 'metric': metric,
                                 'value': float(np.mean(level_vals)),
                                 'std_dev': float(np.std(level_vals, ddof=0)),
                                 'n_runs': len(level_vals),
                                 'setting': f'dirichlet={alpha_level}'})

    df = pd.DataFrame(rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])

    alpha_values_in_output: set[float] = set()
    for s in df['setting']:
        if s:
            parsed = _parse_setting(str(s))
            if 'alpha' in parsed:
                alpha_values_in_output.add(float(parsed['alpha']))
            if 'dirichlet' in parsed:
                alpha_values_in_output.add(float(parsed['dirichlet']))
    missing_in_output = [lvl for lvl in DIRICHLET_LEVELS if float(lvl) not in alpha_values_in_output]
    if missing_in_output:
        raise RuntimeError(f'CSV output missing Dirichlet levels: {missing_in_output}. Found {sorted(alpha_values_in_output)}.')

    dropout_values_in_output: set[float] = set()
    for s in df['setting']:
        if s:
            parsed = _parse_setting(str(s))
            if 'dropout_rate' in parsed:
                dropout_values_in_output.add(float(parsed['dropout_rate']))
    missing_drop_in_output = [lvl for lvl in DROPOUT_RATES if float(lvl) not in dropout_values_in_output]
    if missing_drop_in_output:
        raise RuntimeError(f'CSV output missing dropout rates: {missing_drop_in_output}. Found {sorted(dropout_values_in_output)}.')

    mu_values_in_output: set[float] = set()
    fp_rows = df[df['method'] == 'fedprox_fixed']
    for s in fp_rows['setting']:
        if s:
            parsed = _parse_setting(str(s))
            if 'mu' in parsed:
                mu_values_in_output.add(float(parsed['mu']))
    missing_mu_in_output = [lvl for lvl in FIXED_MU_VALUES if float(lvl) not in mu_values_in_output]
    if missing_mu_in_output:
        raise RuntimeError(f'CSV output missing mu values for fedprox_fixed: {missing_mu_in_output}. Found {sorted(mu_values_in_output)}.')

    df.to_csv(RESULTS_FILENAME, index=False)
