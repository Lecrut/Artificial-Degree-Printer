"""Orchestrates the full experimental campaign by iterating over grid sizes, obstacle densities, epsilon weights, and seeds, collecting metrics and writing results.csv."""
import math
from config import GRID_SIZES, OBSTACLE_DENSITY, EPSILON_VALUES, NUM_REPETITIONS, NUM_SEEDS, SEED, RESULTS_FILE
from core import generate_obstacle_grid, search_grid, shortest_path_cost
from weighted_astar import weighted_astar_search
import pandas as pd

def run_experiment() -> None:
    """Runs the full experimental campaign and writes results.csv to the workspace root."""
    start: tuple[int, int] = (0, 0)
    records: list[dict[str, object]] = []
    for grid_size in GRID_SIZES:
        goal: tuple[int, int] = (grid_size - 1, grid_size - 1)
        density_str: str = str(OBSTACLE_DENSITY)
        for epsilon in EPSILON_VALUES:
            for seed_idx in range(NUM_SEEDS):
                seed_i: int = SEED + seed_idx
                for rep in range(NUM_REPETITIONS):
                    grid_seed: int = seed_i + rep * NUM_SEEDS
                    grid: list[list[int]] = generate_obstacle_grid(grid_size, OBSTACLE_DENSITY, grid_seed)
                    baseline_cost, baseline_exp = search_grid(grid, start, goal)
                    wa_cost, wa_exp = weighted_astar_search(grid, start, goal, epsilon)
                    if math.isinf(baseline_cost):
                        subopt_ratio: float = float('nan')
                    else:
                        subopt_ratio = wa_cost / baseline_cost
                    setting: str = f'grid_size={grid_size};density={density_str}'
                    records.append({'method': 'dijkstra', 'metric': 'node_expansions', 'value': float(baseline_exp), 'setting': setting})
                    records.append({'method': 'dijkstra', 'metric': 'suboptimality_ratio', 'value': 1.0, 'setting': setting})
                    records.append({'method': 'weighted_astar', 'metric': 'node_expansions', 'value': float(wa_exp), 'setting': setting})
                    records.append({'method': 'weighted_astar', 'metric': 'suboptimality_ratio', 'value': subopt_ratio, 'setting': setting})
    df: pd.DataFrame = pd.DataFrame(records)
    result_rows: list[dict[str, object]] = []
    for method in ('dijkstra', 'weighted_astar'):
        for metric in ('node_expansions', 'suboptimality_ratio'):
            mask: pd.Series = (df['method'] == method) & (df['metric'] == metric)
            method_df: pd.DataFrame = df[mask]
            per_setting_means: list[float] = []
            for setting_val, setting_df in method_df.groupby('setting', sort=True):
                values: pd.Series = setting_df['value'].dropna()
                n: int = len(setting_df)
                setting_mean: float = float(values.mean()) if len(values) > 0 else float('nan')
                result_rows.append({'method': method, 'metric': metric, 'value': setting_mean, 'std_dev': float(values.std(ddof=0)) if len(values) > 0 else float('nan'), 'n_runs': n, 'setting': setting_val})
                if len(values) > 0:
                    per_setting_means.append(setting_mean)
            if len(per_setting_means) > 0:
                agg_values: pd.Series = pd.Series(per_setting_means)
                result_rows.append({'method': method, 'metric': metric, 'value': float(agg_values.mean()), 'std_dev': float(agg_values.std(ddof=0)), 'n_runs': len(method_df), 'setting': ''})
            else:
                result_rows.append({'method': method, 'metric': metric, 'value': float('nan'), 'std_dev': float('nan'), 'n_runs': len(method_df), 'setting': ''})
    results_df: pd.DataFrame = pd.DataFrame(result_rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    results_df.to_csv(RESULTS_FILE, index=False)
