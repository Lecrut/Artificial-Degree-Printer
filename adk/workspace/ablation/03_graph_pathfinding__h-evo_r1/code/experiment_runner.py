"""Orchestrates the experiment: generates grids, runs the Dijkstra baseline and weighted A* on identical grids, aggregates nodes_expanded, path_cost and suboptimality_ratio into tidy CSV rows and writes results.csv."""
import sys
import math
import random
import pandas as pd
from typing import Any
from core import generate_obstacle_grid, search_grid
from weighted_astar import WeightedAStar
from params import GRID_SIZES_LEVELS, DENSITY_LEVELS, WEIGHT_LEVELS, N_REPS, SEEDS, SMOKE_OVERRIDES
CSV_FILENAME: str = 'results.csv'
_SUBOPTIMALITY_EPS: float = 1e-09
_SEED_START: int = 42

def _select_start_goal(grid: list[list[int]], rng: random.Random) -> tuple[tuple[int, int], tuple[int, int]] | None:
    """Select deterministic start (top row) and goal (last column) free cells using the given RNG.

    Returns None if no valid free cell exists in the required regions.
    """
    size = len(grid)
    free_top = [(0, c) for c in range(size) if grid[0][c] == 0]
    free_right = [(r, size - 1) for r in range(size) if grid[r][size - 1] == 0]
    if not free_top or not free_right:
        return None
    start = rng.choice(free_top)
    goal = rng.choice(free_right)
    return (start, goal)

def run_experiment() -> None:
    """Entrypoint that orchestrates the full comparison experiment and writes results.csv."""
    smoke = '--smoke' in sys.argv
    seeds_list: list[int] = list(SEEDS)
    if smoke:
        n_smoke_seeds: int = SMOKE_OVERRIDES.get('SEEDS', len(seeds_list))
        seeds_list = seeds_list[:n_smoke_seeds]
        _n_reps: int = SMOKE_OVERRIDES.get('N_REPS', N_REPS)
    else:
        _n_reps = N_REPS
    records: list[dict[str, Any]] = []
    for grid_size in GRID_SIZES_LEVELS:
        for density in DENSITY_LEVELS:
            for seed in seeds_list:
                for rep in range(_n_reps):
                    rep_seed = seed + rep
                    grid = generate_obstacle_grid(size=grid_size, density=density, seed=rep_seed)
                    rng = random.Random(rep_seed)
                    selection = _select_start_goal(grid, rng)
                    if selection is None:
                        continue
                    start: tuple[int, int] = selection[0]
                    goal: tuple[int, int] = selection[1]
                    dijkstra_cost, dijkstra_nodes = search_grid(grid, start, goal)
                    if math.isinf(dijkstra_cost):
                        continue
                    records.append({'method': 'dijkstra', 'metric': 'nodes_expanded', 'value': float(dijkstra_nodes), 'grid_size': grid_size, 'density': density})
                    records.append({'method': 'dijkstra', 'metric': 'path_cost', 'value': float(dijkstra_cost), 'grid_size': grid_size, 'density': density})
                    for weight in WEIGHT_LEVELS:
                        solver = WeightedAStar()
                        path, wa_cost, wa_nodes = solver.find_path(grid, start, goal, weight)
                        if not path:
                            continue
                        if dijkstra_cost < _SUBOPTIMALITY_EPS:
                            continue
                        ratio = wa_cost / dijkstra_cost
                        ratio = max(ratio, 1.0)
                        records.append({'method': 'weighted_astar', 'metric': 'nodes_expanded', 'value': float(wa_nodes), 'grid_size': grid_size, 'density': density, 'weight': weight})
                        records.append({'method': 'weighted_astar', 'metric': 'path_cost', 'value': float(wa_cost), 'grid_size': grid_size, 'density': density, 'weight': weight})
                        records.append({'method': 'weighted_astar', 'metric': 'suboptimality_ratio', 'value': float(ratio), 'grid_size': grid_size, 'density': density, 'weight': weight})
    _cols = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
    if not records:
        pd.DataFrame(columns=_cols).to_csv(CSV_FILENAME, index=False)
        return
    df_raw = pd.DataFrame(records)
    result_rows: list[dict[str, Any]] = []
    df_dij = df_raw[df_raw['method'] == 'dijkstra']
    for (metric, grid_size, density), grp in df_dij.groupby(['metric', 'grid_size', 'density']):
        vals = grp['value'].values.astype(float)
        result_rows.append({'method': 'dijkstra', 'metric': metric, 'value': float(vals.mean()), 'std_dev': float(vals.std(ddof=0)) if len(vals) > 1 else 0.0, 'n_runs': int(len(vals)), 'setting': f'grid_size={int(grid_size)};density={density}'})
    df_wa = df_raw[df_raw['method'] == 'weighted_astar']
    for (metric, grid_size, density, weight), grp in df_wa.groupby(['metric', 'grid_size', 'density', 'weight']):
        vals = grp['value'].values.astype(float)
        result_rows.append({'method': 'weighted_astar', 'metric': metric, 'value': float(vals.mean()), 'std_dev': float(vals.std(ddof=0)) if len(vals) > 1 else 0.0, 'n_runs': int(len(vals)), 'setting': f'grid_size={int(grid_size)};density={density};weight={weight}'})
    for (method, metric), grp in df_raw.groupby(['method', 'metric']):
        vals = grp['value'].values.astype(float)
        result_rows.append({'method': method, 'metric': metric, 'value': float(vals.mean()), 'std_dev': float(vals.std(ddof=0)) if len(vals) > 1 else 0.0, 'n_runs': int(len(vals)), 'setting': ''})
    df_result = pd.DataFrame(result_rows, columns=_cols)
    df_result.to_csv(CSV_FILENAME, index=False)
