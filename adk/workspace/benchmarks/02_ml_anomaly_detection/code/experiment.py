"""Entrypoint that runs the full experiment pipeline and writes results.csv with tidy rows of method, metric, value, std_dev, n_runs, and setting."""
import numpy as np
import pandas as pd
from parameters import N_REPETITIONS, N_SEEDS_PER_REPETITION
from evaluator import evaluate_all, aggregate_results
_DEFAULT_N_REPETITIONS: int = N_REPETITIONS
_DEFAULT_N_SEEDS: int = N_SEEDS_PER_REPETITION

def run() -> None:
    """Run the full experiment pipeline and write results.csv into the current working directory.

    Orchestrates the complete experiment: calls evaluate_all with default n_repetitions
    (_DEFAULT_N_REPETITIONS) and n_seeds (_DEFAULT_N_SEEDS), then aggregates and writes
    results to results.csv.
    """
    from parameters import CONTAMINATION_RATIOS
    from evaluator import evaluate_all, aggregate_results, aggregate_overall
    _METRICS: list[str] = ['f1_score', 'precision', 'recall']
    raw_results = evaluate_all(n_repetitions=_DEFAULT_N_REPETITIONS, n_seeds=_DEFAULT_N_SEEDS)
    rows: list[dict] = []
    per_setting = aggregate_results(raw_results, metrics=_METRICS)
    for entry in per_setting:
        method = entry['method']
        setting = entry['setting']
        metric = entry['metric']
        rows.append({'method': method, 'metric': metric, 'value': entry['mean'], 'std_dev': entry['std'], 'n_runs': entry['n_runs'], 'setting': setting})
    f1_entries = [e for e in per_setting if e['metric'] == 'f1_score']
    for entry in f1_entries:
        rows.append({'method': entry['method'], 'metric': 'std_f1', 'value': entry['std'], 'std_dev': 0.0, 'n_runs': entry['n_runs'], 'setting': entry['setting']})
    overall = aggregate_overall(raw_results, metrics=_METRICS)
    for entry in overall:
        rows.append({'method': entry['method'], 'metric': entry['metric'], 'value': entry['mean'], 'std_dev': entry['std'], 'n_runs': entry['n_runs'], 'setting': ''})
    overall_f1 = [e for e in overall if e['metric'] == 'f1_score']
    for entry in overall_f1:
        rows.append({'method': entry['method'], 'metric': 'std_f1', 'value': entry['std'], 'std_dev': 0.0, 'n_runs': entry['n_runs'], 'setting': ''})
    df = pd.DataFrame(rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df.to_csv('results.csv', index=False)
