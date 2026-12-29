"""Entrypoint that iterates over all factor combinations (grid size × density × weight × seed), runs Dijkstra baseline and Weighted A* on each grid, skips unreachable goal pairs, computes symmetric metrics for both methods, and writes tidy results.csv."""
import itertools
import math
import os
import random
import pandas as pd
from parameters import GRID_SIZES_LEVELS, DENSITY_LEVELS, WEIGHT_LEVELS, NUM_REPETITIONS, SEED_BASE, SEED_MULTIPLIER, SMOKE_OVERRIDES
from grid_utils import generate_grid, pick_start_goal, run_dijkstra_baseline
from weighted_astar import weighted_astar

CSV_PATH: str = 'results.csv'
# Mirrors parameters.COST_RATIO_TOL; kept locally to preserve the declared module-level public name.
COST_RATIO_TOL: float = 1e-09
_METRIC_NAMES: list[str] = ['expansion_count', 'cost_ratio', 'optimal_found', 'path_length']
_METHODS: list[str] = ['dijkstra', 'weighted_astar']

def run_experiment() -> None:
    """Orchestrate the full experiment and write results.csv to the workspace root."""
    reps: int = NUM_REPETITIONS
    seed_base: int = SEED_BASE
    for _key, _value in SMOKE_OVERRIDES.items():
        if _key == 'NUM_REPETITIONS':
            reps = _value
        elif _key == 'SEED_BASE':
            seed_base = _value
    size_levels: list[int] = list(GRID_SIZES_LEVELS)
    density_levels: list[float] = list(DENSITY_LEVELS)
    weight_levels: list[float] = list(WEIGHT_LEVELS)
    records: list[dict[str, object]] = []
    for size, density, weight in itertools.product(size_levels, density_levels, weight_levels):
        setting_str: str = f'grid_size={size};density={density};weight={weight}'
        for r in range(reps):
            grid_seed: int = seed_base + r * SEED_MULTIPLIER
            random.seed(grid_seed)
            grid = generate_grid(size, density, grid_seed)
            start, goal = pick_start_goal(grid)
            dijkstra_path, optimal_cost, dijkstra_exp = run_dijkstra_baseline(grid, start, goal)
            wa_path, wa_cost, wa_exp = weighted_astar(grid, start, goal, weight)
            if optimal_cost == math.inf or wa_cost == math.inf:
                continue
            records.append({'method': 'dijkstra', 'metric': 'expansion_count', 'value': float(dijkstra_exp), 'setting': setting_str})
            records.append({'method': 'dijkstra', 'metric': 'cost_ratio', 'value': 1.0, 'setting': setting_str})
            records.append({'method': 'dijkstra', 'metric': 'optimal_found', 'value': 1.0, 'setting': setting_str})
            records.append({'method': 'dijkstra', 'metric': 'path_length', 'value': float(len(dijkstra_path)), 'setting': setting_str})
            ratio: float = wa_cost / optimal_cost
            records.append({'method': 'weighted_astar', 'metric': 'expansion_count', 'value': float(wa_exp), 'setting': setting_str})
            records.append({'method': 'weighted_astar', 'metric': 'cost_ratio', 'value': ratio, 'setting': setting_str})
            opt_flag: float = 1.0 if abs(wa_cost - optimal_cost) < COST_RATIO_TOL else 0.0
            records.append({'method': 'weighted_astar', 'metric': 'optimal_found', 'value': opt_flag, 'setting': setting_str})
            records.append({'method': 'weighted_astar', 'metric': 'path_length', 'value': float(len(wa_path)) if wa_path is not None else 0.0, 'setting': setting_str})
    df = pd.DataFrame(records)
    output_rows: list[dict[str, object]] = []
    for method in _METHODS:
        for metric in _METRIC_NAMES:
            subset = df[(df['method'] == method) & (df['metric'] == metric)]
            if subset.empty:
                continue
            for setting_val in sorted(subset['setting'].unique()):
                cond_vals = subset[subset['setting'] == setting_val]['value']
                n: int = len(cond_vals)
                mean_val: float = float(cond_vals.mean())
                std_val: float = float(cond_vals.std(ddof=1)) if n > 1 else float('nan')
                output_rows.append({'method': method, 'metric': metric, 'value': mean_val, 'std_dev': std_val, 'n_runs': n, 'setting': setting_val})
            all_vals = subset['value']
            n_total: int = len(all_vals)
            mean_total: float = float(all_vals.mean())
            std_total: float = float(all_vals.std(ddof=1)) if n_total > 1 else float('nan')
            output_rows.append({'method': method, 'metric': metric, 'value': mean_total, 'std_dev': std_total, 'n_runs': n_total, 'setting': ''})
    result_df = pd.DataFrame(output_rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    result_df.to_csv(CSV_PATH, index=False)
