"""Entrypoint that orchestrates the full experimental sweep over grid sizes, obstacle densities, and WA* weight levels, runs Dijkstra and Weighted A* on identical grids, and writes aggregated per-instance and summary metrics to results.csv."""
import csv
import os
import numpy as np
from grid_env import generate_grid, find_start_goal
from weighted_astar import weighted_astar
from core import search_grid
from parameters import GRID_SIZES, DENSITY_LEVELS, WEIGHT_LEVELS, NUM_REPEATS, SEEDS, SMOKE_OVERRIDES
_RESULTS_FILE: str = 'results.csv'

def run_experiment() -> None:
    """Entrypoint for the full experimental sweep. Iterates over every combination of grid size from GRID_SIZES, obstacle density from DENSITY_LEVELS, and heuristic weight from WEIGHT_LEVELS. For each (size, density) pair, generates NUM_REPEATS grids using the seed sequence SEEDS (seed = SEEDS[rep % len(SEEDS)] for repetition rep). For each grid, calls find_start_goal to obtain start and goal coordinates, then runs core.search_grid(grid, start, goal) to obtain the Dijkstra baseline (optimal cost and expanded-node count) and weighted_astar(grid, start, goal, weight) to obtain the WA* result (path cost, expanded-node count, path). If either algorithm fails to find a path (cost is None or cost is infinity), that instance is skipped. Otherwise computes per-instance metrics: expansion_ratio = astar_expanded / dijkstra_expanded (float in (0, inf]; lower is better for WA*) and cost_ratio = astar_cost / dijkstra_cost (float >= 1.0; 1.0 means optimal). All rows are collected and written to results.csv in the workspace root. The CSV has columns: method (str), metric (str), value (float), std_dev (float), n_runs (int), setting (str). For each unique (method, metric) pair, one row contains the aggregated statistics across all settings and repetitions (setting column is empty). Additional rows break down by setting, where setting is a semicolon-delimited string of key=value pairs with keys 'grid_size', 'density', 'weight' in that order, e.g. 'grid_size=64;density=0.2;weight=1.5'. The two methods written are 'weighted_astar' and 'dijkstra'. The two metrics written are 'expansion_ratio' and 'cost_ratio'. For method 'dijkstra', expansion_ratio is 1.0 (reference) and cost_ratio is 1.0 (by definition optimal); both are recorded so consumers have a complete comparison frame. Dijkstra's own expanded count is recorded via expansion_ratio only (its value is always 1.0 relative to itself); the raw Dijkstra cost and expanded counts are not separate metrics. Aggregation uses median as value and standard deviation as std_dev. n_runs counts the number of successful instances contributing to each row. When SMOKE_OVERRIDES contains 'NUM_REPEATS', that value replaces NUM_REPEATS for the duration of the sweep; likewise for 'NUM_SEEDS' replacing len(SEEDS). This allows a fast smoke run. The function produces no return value; it writes results.csv and has no side effects beyond that file."""
    import math
    from collections import defaultdict
    num_repeats = SMOKE_OVERRIDES.get('NUM_REPEATS', NUM_REPEATS)
    num_seeds = SMOKE_OVERRIDES.get('NUM_SEEDS', len(SEEDS))
    raw: list[dict[str, object]] = []
    for gs in GRID_SIZES:
        for dn in DENSITY_LEVELS:
            for wt in WEIGHT_LEVELS:
                for rep in range(num_repeats):
                    seed = SEEDS[rep % num_seeds]
                    grid = generate_grid(gs, dn, seed)
                    start, goal = find_start_goal(grid)
                    dijkstra_cost, dijkstra_expanded = search_grid(grid, start, goal)
                    astar_cost, astar_expanded, _ = weighted_astar(grid, start, goal, wt)
                    if dijkstra_cost is None or math.isinf(dijkstra_cost):
                        continue
                    if astar_cost is None or math.isinf(astar_cost):
                        continue
                    exp_ratio = astar_expanded / dijkstra_expanded
                    cost_r = astar_cost / dijkstra_cost
                    setting = f'grid_size={gs};density={dn};weight={wt}'
                    raw.append({'method': 'weighted_astar', 'metric': 'expansion_ratio', 'value': exp_ratio, 'setting': setting})
                    raw.append({'method': 'weighted_astar', 'metric': 'cost_ratio', 'value': cost_r, 'setting': setting})
                    raw.append({'method': 'dijkstra', 'metric': 'expansion_ratio', 'value': 1.0, 'setting': setting})
                    raw.append({'method': 'dijkstra', 'metric': 'cost_ratio', 'value': 1.0, 'setting': setting})
    grouped: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    for row in raw:
        key = (str(row['method']), str(row['metric']), str(row['setting']))
        grouped[key].append(float(row['value']))
    fieldnames = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
    with open(_RESULTS_FILE, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        seen_overall: set[tuple[str, str]] = set()
        for (method, metric, setting), values in sorted(grouped.items()):
            arr = np.array(values)
            writer.writerow({'method': method, 'metric': metric, 'value': float(np.median(arr)), 'std_dev': float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0, 'n_runs': len(arr), 'setting': setting})
            if (method, metric) not in seen_overall:
                seen_overall.add((method, metric))
        for method, metric in sorted(seen_overall):
            all_vals = [v for (m, me, _), vs in grouped.items() if m == method and me == metric for v in vs]
            arr = np.array(all_vals)
            writer.writerow({'method': method, 'metric': metric, 'value': float(np.median(arr)), 'std_dev': float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0, 'n_runs': len(arr), 'setting': ''})
