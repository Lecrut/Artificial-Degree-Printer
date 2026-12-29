"""Entrypoint that sweeps the factorial grid of exploration parameters (initial epsilon x decay schedule), runs train_agent for each configuration and seed, and writes aggregated results to results.csv."""
from __future__ import annotations
import itertools
import os
import numpy as np
import pandas as pd
from parameters import EPSILON_INITIAL_LEVELS, DECAY_SCHEDULE_LEVELS, SEEDS, TRAINING_EPISODES, LABELS, SMOKE_OVERRIDES, NUM_REPETITIONS
from trainer import train_agent
RESULT_METRICS: list[str] = ['win_rate', 'episodes_to_80pct', 'mean_reward', 'avg_episode_length']
_HYPOTHESIS_METHOD: str = 'decaying_epsilon'
_BASELINE_METHOD: str = 'fixed_epsilon'
_HYPOTHESIS_METRIC: str = 'win_rate'
_RESULTS_FILENAME: str = 'results.csv'

def _get_smoke_override(key: str, default: object) -> object:
    """Returns SMOKE_OVERRIDES[key] when present, otherwise *default*."""
    if SMOKE_OVERRIDES and key in SMOKE_OVERRIDES:
        return SMOKE_OVERRIDES[key]
    return default

def run() -> None:
    """Sweeps the full factorial grid of EPSILON_INITIAL_LEVELS x DECAY_SCHEDULE_LEVELS,
    runs train_agent for every (epsilon_initial, decay_schedule, seed) triple, and
    writes aggregated results to results.csv.
    """
    training_episodes: int = int(_get_smoke_override('TRAINING_EPISODES', TRAINING_EPISODES))
    num_repetitions: int = int(_get_smoke_override('NUM_REPETITIONS', NUM_REPETITIONS))
    seeds: list[int] = SEEDS[:num_repetitions] if num_repetitions < len(SEEDS) else SEEDS
    records: list[dict[str, object]] = []
    for epsilon_initial, decay_schedule in itertools.product(EPSILON_INITIAL_LEVELS, DECAY_SCHEDULE_LEVELS):
        method: str = _BASELINE_METHOD if decay_schedule == 'none' else _HYPOTHESIS_METHOD
        setting_dict: dict[str, object] = {'epsilon_initial': epsilon_initial, 'decay_schedule': decay_schedule}
        setting_str: str = ';'.join((f'{k}={setting_dict[k]}' for k in sorted(setting_dict)))
        per_seed_metrics: dict[str, list[float]] = {m: [] for m in RESULT_METRICS}
        for seed in seeds:
            metrics_dict, _history = train_agent(epsilon_initial=epsilon_initial, decay_schedule=decay_schedule, seed=seed, training_episodes=training_episodes)
            for metric_name in RESULT_METRICS:
                per_seed_metrics[metric_name].append(float(metrics_dict[metric_name]))
        for metric_name in RESULT_METRICS:
            values = np.array(per_seed_metrics[metric_name])
            mean_val = float(np.mean(values))
            std_val = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
            n_runs = len(values)
            if metric_name == 'episodes_to_80pct':
                if np.all(values == -1):
                    records.append({'method': method, 'metric': metric_name, 'value': LABELS['episodes_to_80pct_noreached'], 'std_dev': '', 'n_runs': n_runs, 'setting': setting_str})
                    continue
            records.append({'method': method, 'metric': metric_name, 'value': mean_val, 'std_dev': std_val, 'n_runs': n_runs, 'setting': setting_str})
    method_metric_groups: dict[tuple[str, str], list[dict[str, object]]] = {}
    for rec in records:
        key = (str(rec['method']), str(rec['metric']))
        method_metric_groups.setdefault(key, []).append(rec)
    aggregate_records: list[dict[str, object]] = []
    for (method_name, metric_name), group in method_metric_groups.items():
        if metric_name == 'episodes_to_80pct':
            has_noreached = any((isinstance(r['value'], str) for r in group))
            numeric_vals = [float(r['value']) for r in group if not isinstance(r['value'], str)]
            if has_noreached and (not numeric_vals):
                agg_value: object = LABELS['episodes_to_80pct_noreached']
                std_agg: float = 0.0
            elif has_noreached and numeric_vals:
                agg_value = float(np.mean(numeric_vals))
                numeric_for_std = numeric_vals
                std_agg = float(np.std(numeric_for_std, ddof=1)) if len(numeric_for_std) > 1 else 0.0
            else:
                numeric_vals = [float(r['value']) for r in group]
                agg_value = float(np.mean(numeric_vals))
                numeric_for_std = numeric_vals
                std_agg = float(np.std(numeric_for_std, ddof=1)) if len(numeric_for_std) > 1 else 0.0
            total_n = sum((int(r['n_runs']) for r in group))
        else:
            numeric_vals = [float(r['value']) for r in group]
            agg_value = float(np.mean(numeric_vals))
            std_agg = float(np.std(numeric_vals, ddof=1)) if len(numeric_vals) > 1 else 0.0
            total_n = sum((int(r['n_runs']) for r in group))
        aggregate_records.append({'method': method_name, 'metric': metric_name, 'value': agg_value, 'std_dev': std_agg, 'n_runs': total_n, 'setting': ''})
    all_records = records + aggregate_records
    df = pd.DataFrame(all_records)
    column_order = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
    df = df[column_order]
    output_path = os.path.join(os.getcwd(), _RESULTS_FILENAME)
    df.to_csv(output_path, index=False)
