"""Entrypoint module that orchestrates the full experiment: for each repetition and each anomaly-fraction level, generates synthetic telemetry data, fits and evaluates the RSE and AAG detectors, collects metrics, aggregates across repetitions, and writes results.csv."""
import parameters as params
import os
import numpy as np
import pandas as pd
from parameters import N_CHANNELS, BASELINE_LENGTH, N_REPETITIONS, SEEDS, N_ANOMALY_FRACTIONS, ANOMALY_FRACTION_LEVELS, ANOMALY_TYPES, SMOKE_OVERRIDES
from data_generator import generate_dataset
from baseline_detector import AAGDetector
from rse_detector import RSEDetector
from evaluator import compute_metrics, aggregate_results
RESULTS_FILENAME: str = 'results.csv'
SETTING_ANOMALY_FRACTION_KEY: str = 'anomaly_fraction'
METHOD_RSE: str = 'rse'
METHOD_AAG: str = 'aag'
_METRICS: list[str] = ['f1_score', 'precision', 'recall', 'f1_std']

def run_experiment() -> None:
    """Orchestrates the full anomaly-detection experiment and writes results.csv in the workspace root."""
    raw_seeds = params.SEEDS
    if isinstance(raw_seeds, (list, tuple)):
        seeds: list[int] = list(raw_seeds)
    else:
        seeds = [int(raw_seeds) + i for i in range(params.N_REPETITIONS)]
    levels: list[float] = list(params.ANOMALY_FRACTION_LEVELS)
    n_reps = params.SMOKE_OVERRIDES.get('N_REPETITIONS')
    if n_reps is not None:
        seeds = seeds[:int(n_reps)]
    n_af = params.SMOKE_OVERRIDES.get('N_ANOMALY_FRACTIONS')
    if n_af is not None:
        levels = levels[:int(n_af)]
    raw: dict[tuple[str, float], list[dict[str, float]]] = {}
    for level in levels:
        for method in [METHOD_RSE, METHOD_AAG]:
            raw[method, level] = []
    for level in levels:
        for seed in seeds:
            data, labels = generate_dataset(seed, params.N_CHANNELS, params.BASELINE_LENGTH, level, params.ANOMALY_TYPES)
            split: int = params.BASELINE_LENGTH // 2
            train_data = data[:split]
            eval_data = data[split:]
            eval_labels = [int(v) for v in labels[split:]]
            aag = AAGDetector()
            aag.fit(train_data)
            aag_pred = aag.predict(eval_data)
            aag_metrics = compute_metrics(eval_labels, aag_pred)
            raw[METHOD_AAG, level].append(aag_metrics)
            rse = RSEDetector()
            rse.fit(train_data)
            rse_pred = rse.predict(eval_data)
            rse_metrics = compute_metrics(eval_labels, rse_pred)
            raw[METHOD_RSE, level].append(rse_metrics)
    rows: list[dict[str, object]] = []
    for method in [METHOD_RSE, METHOD_AAG]:
        all_metrics: list[dict[str, float]] = []
        for level in levels:
            setting_str = f'{SETTING_ANOMALY_FRACTION_KEY}={level}'
            agg = aggregate_results(raw[method, level])
            for metric in ['f1_score', 'precision', 'recall']:
                rows.append({'method': method, 'metric': metric, 'value': agg[f'{metric}_mean'], 'std_dev': agg[f'{metric}_std'], 'n_runs': len(raw[method, level]), 'setting': setting_str})
            rows.append({'method': method, 'metric': 'f1_std', 'value': agg['f1_score_std'], 'std_dev': None, 'n_runs': len(raw[method, level]), 'setting': setting_str})
            all_metrics.extend(raw[method, level])
        overall = aggregate_results(all_metrics)
        for metric in ['f1_score', 'precision', 'recall']:
            rows.append({'method': method, 'metric': metric, 'value': overall[f'{metric}_mean'], 'std_dev': overall[f'{metric}_std'], 'n_runs': len(all_metrics), 'setting': ''})
        rows.append({'method': method, 'metric': 'f1_std', 'value': overall['f1_score_std'], 'std_dev': None, 'n_runs': len(all_metrics), 'setting': ''})
    df = pd.DataFrame(rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df['value'] = df['value'].astype(float)
    df['n_runs'] = df['n_runs'].astype(int)
    df = df.astype({'std_dev': str})
    df.to_csv(RESULTS_FILENAME, index=False)
