"""Entrypoint that runs all experiments across exploration strategies and seeds, delegates aggregation and baseline computation to experiment_helpers, and writes results.csv in the workspace root."""
from __future__ import annotations
import numpy as np
import pandas as pd
from experiment_helpers import aggregate_strategy_results, run_random_baseline
from parameters import EXPLORATION_STRATEGIES, RESULTS_CSV
from training_loop import run_all_experiments
_COLUMNS: list[str] = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']

def run() -> None:
    """Runs the complete experiment pipeline and writes results.csv to the workspace root."""
    raw_records: list[dict[str, str | float | None]] = []
    for rec in run_all_experiments():
        raw_records.append(rec)
    baseline = run_random_baseline()
    raw_records.append(baseline)
    aggregated: list[dict[str, str | float | None]] = aggregate_strategy_results(raw_records)
    ql_rows: list[dict[str, str | float | None]] = []
    groups: dict[tuple[str, str], list[dict[str, str | float | None]]] = {}
    for rec in aggregated:
        method = rec.get('method')
        metric = rec.get('metric')
        if method in EXPLORATION_STRATEGIES and metric is not None:
            setting = rec.get('setting', '')
            key: tuple[str, str] = (str(metric), str(setting) if setting is not None else '')
            if key not in groups:
                groups[key] = []
            groups[key].append(rec)
    for key, recs in groups.items():
        metric_key, setting_key = key
        vals: list[float] = []
        total_runs = 0
        for rec in recs:
            v = rec.get('value')
            if v is not None:
                vals.append(float(v))
            nr = rec.get('n_runs')
            if nr is not None:
                total_runs += int(nr)
        if len(vals) >= 2:
            mean_val: float | None = float(np.mean(vals))
            std_val: float | None = float(np.std(vals, ddof=1))
        elif len(vals) == 1:
            mean_val = vals[0]
            std_val = 0.0
        else:
            mean_val = None
            std_val = None
        ql_rows.append({'method': 'q_learning', 'metric': metric_key, 'value': mean_val, 'std_dev': std_val, 'n_runs': total_runs, 'setting': setting_key})
    ql_rows.sort(key=lambda r: (r.get('metric', ''), r.get('setting', '')))
    all_rows = aggregated + ql_rows
    df = pd.DataFrame(all_rows, columns=_COLUMNS)
    df.to_csv(RESULTS_CSV, index=False)
