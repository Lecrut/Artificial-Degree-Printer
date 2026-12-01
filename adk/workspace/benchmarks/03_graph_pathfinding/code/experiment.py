"""Orchestrates the experimental evaluation of Dijkstra and weighted A* pathfinding algorithms on spatial grids and saves the aggregated metrics to a CSV file."""
import csv
import itertools
import math
import numpy as np
from params import SIZES, DENSITIES, WEIGHTS, START, GOAL, REPS, SEEDS
from core import generate_obstacle_grid, search_grid
from octile_a_star import weighted_octile_a_star
RESULTS_FILENAME: str = 'results.csv'

def run_experiment() -> None:
    """Runs the full experimental evaluation and writes aggregated metrics to results.csv."""
    records: dict[tuple[str, str, str], list[float]] = {}
    for size, density, weight, seed in itertools.product(SIZES, DENSITIES, WEIGHTS, SEEDS):
        grid = generate_obstacle_grid(size=size, density=density, seed=seed)
        base_path_cost, base_expanded = search_grid(grid, START, GOAL)
        if math.isinf(base_path_cost):
            continue
        method = 'dijkstra'
        setting = f'size={size};density={density}'
        records.setdefault((method, 'expanded_nodes', setting), []).append(float(base_expanded))
        records.setdefault((method, 'suboptimality', setting), []).append(0.0)
        for w in WEIGHTS:
            ws_path_cost, ws_expanded = weighted_octile_a_star(grid, START, GOAL, w)
            if math.isinf(ws_path_cost):
                continue
            ws_method = f'astar_w{w}'
            ws_setting = f'size={size};density={density};weight={w}'
            suboptimality = ws_path_cost / base_path_cost - 1.0
            records.setdefault((ws_method, 'expanded_nodes', ws_setting), []).append(float(ws_expanded))
            records.setdefault((ws_method, 'suboptimality', ws_setting), []).append(suboptimality)
    rows: list[tuple[str, str, float, float, str]] = []
    agg_accum: dict[tuple[str, str], list[float]] = {}
    for (method, metric, setting), values in sorted(records.items()):
        mean_val = float(np.mean(values))
        std_val = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
        rows.append((method, metric, mean_val, std_val, setting))
        key = (method, metric)
        if key not in agg_accum:
            agg_accum[key] = []
        agg_accum[key].extend(values)
    for (method, metric), values in sorted(agg_accum.items()):
        mean_val = float(np.mean(values))
        std_val = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
        rows.append((method, metric, mean_val, std_val, ''))
    with open(RESULTS_FILENAME, mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['method', 'metric', 'value', 'std_dev', 'setting'])
        for row in rows:
            writer.writerow(row)
