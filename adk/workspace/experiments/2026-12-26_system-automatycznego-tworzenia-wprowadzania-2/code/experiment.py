"""Entrypoint that loads existing LLM interaction logs, computes all latency metrics per pipeline phase and model tier, ensures hypothesis method rows are present, and writes results.csv."""
import pandas as pd
import numpy as np
from pathlib import Path
from load_logs import load_all_interactions
from analyze import compute_all_metrics
from parameters import LABELS, TIER_NAMES, PERCENTILE_LEVELS, MIN_CALLS_PER_PHASE

DECLARED_METRICS: list[str] = ['median_latency_ms', 'p90_latency_ms', 'call_count', 'total_wall_time_s']
HYPOTHESIS_METHOD: str = 'verification_repair_phase'
BASELINE_METHOD: str = 'planning_building_phase'
HYPOTHESIS_METRIC: str = 'median_latency_ms'
RESULTS_FILENAME: str = 'results.csv'
RESULTS_COLUMNS: list[str] = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']


def run_experiment() -> None:
    """Load all LLM interaction records from existing log files by calling load_all_interactions(), compute all research metrics by calling compute_all_metrics() with the loaded data, filter the resulting metric rows to retain only those whose metric is in DECLARED_METRICS (median_latency_ms, p90_latency_ms, call_count, total_wall_time_s), remove any row whose metric is not in DECLARED_METRICS (e.g. percentile_latency_ms from PERCENTILE_LEVELS), ensure that HYPOTHESIS_METHOD ('verification_repair_phase') and BASELINE_METHOD ('planning_building_phase') are each present as a method value in the output with all four DECLARED_METRICS (if a hypothesis group was omitted by compute_all_metrics because it had fewer than MIN_CALLS_PER_PHASE records, synthesize a row with value=0.0, std_dev=0.0, n_runs=0), then write results.csv to the workspace root. The output CSV has columns in order: method (str), metric (str), value (float), std_dev (float), n_runs (int), setting (str). Conditions varied (expressed via the setting column): pipeline phase (setting values: 'planning', 'building', 'verification', 'repair', 'evolution') and model tier (setting values: 'LRM', 'SML'); hypothesis rows have setting='' (empty). Metrics computed for each condition: 'median_latency_ms' (median elapsed_ms in milliseconds), 'p90_latency_ms' (90th-percentile elapsed_ms in milliseconds), 'call_count' (number of LLM call records), 'total_wall_time_s' (sum of elapsed_ms divided by 1000, in seconds). The method column equals the phase or tier name for individual rows, and equals 'verification_repair_phase' or 'planning_building_phase' for hypothesis aggregate rows. The hypothesis method is 'verification_repair_phase' and the baseline is 'planning_building_phase', compared on metric 'median_latency_ms' with better being higher. If no valid records are loaded or no metrics can be computed, writes a results.csv with the correct column headers and zero data rows. The function is deterministic."""
    interactions = load_all_interactions()
    raw_rows = compute_all_metrics(interactions)
    filtered_rows: list[dict[str, object]] = []
    for row in raw_rows:
        if row.get('metric') not in DECLARED_METRICS:
            continue
        setting_raw = str(row.get('setting', ''))
        if setting_raw and '=' not in setting_raw:
            setting_raw = f'phase={setting_raw}'
        row['setting'] = setting_raw
        filtered_rows.append(row)
    rows = filtered_rows
    df = interactions['data']
    for method, phases in [
        (HYPOTHESIS_METHOD, {'verification', 'repair'}),
        (BASELINE_METHOD, {'planning', 'building'}),
    ]:
        existing_methods = {r['method'] for r in rows}
        if method in existing_methods:
            continue
        sub = df[df['phase'].isin(phases)]
        n = len(sub)
        for metric in DECLARED_METRICS:
            if n > 0:
                ms = sub['elapsed_ms']
                if metric == 'median_latency_ms':
                    value = float(np.median(ms))
                elif metric == 'p90_latency_ms':
                    value = float(np.percentile(ms, 90))
                elif metric == 'call_count':
                    value = float(n)
                else:
                    value = float(ms.sum() / 1000.0)
            else:
                value = 0.0
            rows.append({
                'method': method,
                'metric': metric,
                'value': value,
                'std_dev': 0.0,
                'n_runs': n,
                'setting': '',
            })
    method_metric_groups: dict[tuple[str, str], list[dict[str, object]]] = {}
    for row in rows:
        key = (str(row['method']), str(row['metric']))
        if key not in method_metric_groups:
            method_metric_groups[key] = []
        method_metric_groups[key].append(row)
    aggregate_rows: list[dict[str, object]] = []
    for (method, metric), group in method_metric_groups.items():
        non_empty_settings = [r for r in group if r.get('setting', '') != '']
        if non_empty_settings:
            values = [float(r['value']) for r in non_empty_settings]
            n_runs_list = [int(r['n_runs']) for r in non_empty_settings]
            total_n = sum(n_runs_list)
            if len(values) > 1:
                agg_value = float(np.mean(values))
                agg_std = float(np.std(values, ddof=1))
            else:
                agg_value = values[0] if values else 0.0
                agg_std = 0.0
            aggregate_rows.append({
                'method': method,
                'metric': metric,
                'value': agg_value,
                'std_dev': agg_std,
                'n_runs': total_n,
                'setting': '',
            })
    rows.extend(aggregate_rows)
    raw_df = pd.DataFrame(rows, columns=RESULTS_COLUMNS)
    raw_df.to_csv(RESULTS_FILENAME, index=False)
