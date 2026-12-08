"""Runs the comparative experiment of weighted A* versus Dijkstra on 8-connected grids, aggregating metrics and writing the results to results.csv."""
import math
import pandas as pd
from config import SEEDS, WEIGHTS, REPETITIONS, GRID_SIZE, OBSTACLE_DENSITY, MAX_RETRIES
from core import generate_obstacle_grid, search_grid
from weighted_astar import weighted_astar_search


def run_experiment() -> None:
    """Executes the comparative pathfinding experiment and writes the aggregated results to 'results.csv' in the current working directory.

    Uses parameters from config.py: GRID_SIZE, OBSTACLE_DENSITY, REPETITIONS, SEEDS, WEIGHTS, and MAX_RETRIES.
    For each weight in WEIGHTS and each seed in SEEDS, generates a grid of size GRID_SIZE with
    OBSTACLE_DENSITY density, runs Dijkstra and weighted A*, and records expansions, path_cost,
    and suboptimality_ratio. Aggregates across repetitions (REPETITIONS runs per seed-weight combination)
    and seeds. Writes one row per method, metric, and setting (grid_size=32;density=0.3), plus
    an aggregate row with an empty setting. Method names are 'dijkstra' and 'weighted_astar'.
    If a path cannot be found, retries with a new seed until success or the MAX_RETRIES limit is reached.
    """
    setting_str: str = f'grid_size={GRID_SIZE};density={OBSTACLE_DENSITY}'
    all_values: dict[tuple[str, str, str], list[float]] = {}
    for method in ['dijkstra', 'weighted_astar']:
        for metric in ['expansions', 'path_cost', 'suboptimality_ratio']:
            key = (method, metric, setting_str)
            all_values[key] = []
    
    for weight in WEIGHTS:
        for seed in SEEDS:
            for rep in range(REPETITIONS):
                base_seed: int = seed + rep
                grid: list[list[int]] = generate_obstacle_grid(size=GRID_SIZE, density=OBSTACLE_DENSITY, seed=base_seed)
                start: tuple[int, int] = (0, 0)
                goal: tuple[int, int] = (GRID_SIZE - 1, GRID_SIZE - 1)
                
                # Run Dijkstra with retry logic if path is not found
                d_cost: float = float('inf')
                d_expansions: int = 0
                
                for retry in range(MAX_RETRIES):
                    if retry > 0:
                        new_seed: int = base_seed + retry
                        grid = generate_obstacle_grid(size=GRID_SIZE, density=OBSTACLE_DENSITY, seed=new_seed)
                    d_cost, d_expansions = search_grid(grid, start, goal)
                    if d_cost != float('inf'):
                        break
                
                if d_cost == float('inf'):
                    continue

                # Run Weighted A*
                w_cost: float
                w_expansions: int
                found: bool
                w_cost, w_expansions, found = weighted_astar_search(grid, start, goal, weight=weight)
                
                if not found:
                    continue

                # Record metrics
                # Dijkstra is the optimal baseline, so its suboptimality_ratio is always 1.0
                all_values['dijkstra', 'expansions', setting_str].append(float(d_expansions))
                all_values['dijkstra', 'path_cost', setting_str].append(float(d_cost))
                all_values['dijkstra', 'suboptimality_ratio', setting_str].append(1.0)
                
                # Weighted A* suboptimality_ratio is w_cost / d_cost
                all_values['weighted_astar', 'expansions', setting_str].append(float(w_expansions))
                all_values['weighted_astar', 'path_cost', setting_str].append(float(w_cost))
                all_values['weighted_astar', 'suboptimality_ratio', setting_str].append(float(w_cost / d_cost))

    def _calc_stats(values: list[float]) -> tuple[float, float, int]:
        """Calculates mean, standard deviation, and count for a list of values."""
        if not values:
            return (0.0, 0.0, 0)
        n: int = len(values)
        mean_val: float = sum(values) / n
        if n > 1:
            variance: float = sum(((v - mean_val) ** 2 for v in values)) / (n - 1)
            std_val: float = math.sqrt(variance)
        else:
            std_val: float = 0.0
        return (mean_val, std_val, n)

    records: list[dict[str, str | float]] = []
    
    # Add rows for specific settings
    for (method, metric, setting), values in all_values.items():
        if not values:
            continue
        mean_val, std_val, n_runs = _calc_stats(values)
        records.append({
            'method': method,
            'metric': metric,
            'value': mean_val,
            'std_dev': std_val,
            'n_runs': n_runs,
            'setting': setting
        })

    # Add aggregate rows (empty setting)
    methods_in_results: set[str] = set()
    metrics_in_results: set[str] = set()
    for m, met, _ in all_values.keys():
        methods_in_results.add(m)
        metrics_in_results.add(met)

    for method in sorted(methods_in_results):
        for metric in sorted(metrics_in_results):
            agg_values: list[float] = []
            for (m, met, s), v in all_values.items():
                if m == method and met == metric:
                    agg_values.extend(v)
            if not agg_values:
                continue
            mean_val, std_val, n_runs = _calc_stats(agg_values)
            records.append({
                'method': method,
                'metric': metric,
                'value': mean_val,
                'std_dev': std_val,
                'n_runs': n_runs,
                'setting': ''
            })

    df: pd.DataFrame = pd.DataFrame(records)
    df = df.sort_values(by=['method', 'metric', 'setting'], kind='mergesort').reset_index(drop=True)
    df.to_csv('results.csv', index=False)
