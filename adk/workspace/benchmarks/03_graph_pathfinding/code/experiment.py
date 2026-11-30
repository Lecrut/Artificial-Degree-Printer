"""Orchestrates the pathfinding experiment by iterating over grid configurations and weights, comparing methods, and writing the aggregated results to results.csv."""
from scipy.stats import mannwhitneyu
import math
import random
from collections import defaultdict
from typing import Any
import pandas as pd
import config
from core import generate_obstacle_grid, search_grid
from octile import weighted_a_star
_SEED_RANGE: int = 10000000
_START_GOAL_GAP: int = 2

def run_experiment() -> None:
    """Executes the full experimental protocol and writes aggregated results to results.csv."""
    raw_metrics: dict[tuple[str, str, int, float], list[float]] = defaultdict(list)
    dijkstra_samples: dict[tuple[int, float], list[float]] = defaultdict(list)
    astar_w1_samples: dict[tuple[int, float], list[float]] = defaultdict(list)
    rng = random.Random(config.SEED)
    for size in config.GRID_SIZES:
        for density in config.OBSTACLE_DENSITIES:
            for _seed_i in range(config.NUM_SEEDS):
                for _rep_i in range(config.REPS_PER_CONFIG):
                    grid_seed = rng.randint(0, _SEED_RANGE)
                    grid = generate_obstacle_grid(size=size, density=density, seed=grid_seed)
                    free_cells: list[tuple[int, int]] = []
                    for r in range(size):
                        for c in range(size):
                            if grid[r][c] == 0:
                                free_cells.append((r, c))
                    if len(free_cells) < _START_GOAL_GAP:
                        continue
                    start, goal = rng.sample(free_cells, _START_GOAL_GAP)
                    dijkstra_cost, dijkstra_exp = search_grid(grid, start, goal)
                    if not math.isinf(dijkstra_cost):
                        raw_metrics['dijkstra', 'expanded_nodes', size, density].append(float(dijkstra_exp))
                        raw_metrics['dijkstra', 'path_cost', size, density].append(float(dijkstra_cost))
                        dijkstra_samples[size, density].append(float(dijkstra_exp))
                    for weight in config.WEIGHTS:
                        astar_cost, astar_exp = weighted_a_star(grid, start, goal, weight)
                        if not math.isinf(astar_cost):
                            method_name = f'astar_w{weight}'
                            raw_metrics[method_name, 'expanded_nodes', size, density].append(float(astar_exp))
                            raw_metrics[method_name, 'path_cost', size, density].append(float(astar_cost))
                            if weight == 1.0:
                                astar_w1_samples[size, density].append(float(astar_exp))
    rows: list[dict[str, Any]] = []
    for (method, metric, size, density), values in raw_metrics.items():
        if not values:
            continue
        n = len(values)
        mean_val = sum(values) / n
        if n > 1:
            variance = sum(((x - mean_val) ** 2 for x in values)) / (n - 1)
            std_val = math.sqrt(variance)
        else:
            std_val = 0.0
        method_label = f'{method}_size{size}_dens{density}'
        rows.append({'method': method_label, 'metric': metric, 'value': mean_val, 'std_dev': std_val, 'n_runs': n})
    for size, density in sorted(dijkstra_samples.keys()):
        dijk_vals = dijkstra_samples[size, density]
        astar_vals = astar_w1_samples.get((size, density), [])
        if len(dijk_vals) > 0 and len(astar_vals) > 0:
            try:
                stat, p_val = mannwhitneyu(dijk_vals, astar_vals, alternative='two-sided')
                method_label = f'dijkstra_vs_astar_w1.0_size{size}_dens{density}'
                rows.append({'method': method_label, 'metric': 'p_value', 'value': float(p_val), 'std_dev': 0.0, 'n_runs': len(dijk_vals)})
            except Exception:
                pass
    df = pd.DataFrame(rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs'])
    if not df.empty:
        df = df.sort_values(['method', 'metric']).reset_index(drop=True)
    df.to_csv('results.csv', index=False)
