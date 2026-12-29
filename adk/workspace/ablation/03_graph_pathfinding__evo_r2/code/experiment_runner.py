"""Run the full experimental sweep over all combinations of grid size, obstacle density, weight W and seeds, using the grid generator and Dijkstra baseline from core.py and weighted A* from weighted_astar.py, and write tidy results.csv."""
import math
import os
import random
import pandas as pd
from core import generate_obstacle_grid, search_grid
from weighted_astar import weighted_astar
from academic_blueprint import GRID_SIZE_LEVELS, DENSITY_LEVELS, WEIGHT_LEVELS, N_REPEATS, N_SEEDS, SMOKE_OVERRIDES, RESULTS_PATH
METHOD_DIJKSTRA: str = 'dijkstra'
METHOD_WEIGHTED_ASTAR: str = 'weighted_astar'
METRIC_NODES_EXPANDED: str = 'nodes_expanded'
METRIC_EXPANSION_RATIO: str = 'expansion_ratio'
METRIC_PATH_COST_RATIO: str = 'path_cost_ratio'
METRIC_PATH_FOUND: str = 'path_found'

def _pick_start_goal(grid: list[list[int]], rng: random.Random) -> tuple[tuple[int, int], tuple[int, int]]:
    """Select a pair of distinct free (non-obstacle) cells from the grid to serve as start and goal positions. grid is a 2D list of integers where 0 is free and 1 is obstacle; rng is a seeded random.Random instance used for reproducibility. Returns a 2-tuple (start, goal) where start and goal are tuples (row, col) of non-negative integers with grid[start[0]][start[1]] == 0 and grid[goal[0]][goal[1]] == 0 and start != goal. Preference is given to cells in the top row (row 0) and right column (last column) which core.py's generate_obstacle_grid guarantees to be free, falling back to any free cell in the interior if needed. Raises ValueError if the grid contains fewer than two free cells. The function is deterministic: the same grid and same rng state produce the same (start, goal) pair."""
    rows = len(grid)
    cols = len(grid[0])
    preferred: list[tuple[int, int]] = []
    for c in range(cols):
        if grid[0][c] == 0:
            preferred.append((0, c))
    for r in range(rows):
        if grid[r][cols - 1] == 0:
            if (r, cols - 1) not in preferred:
                preferred.append((r, cols - 1))
    preferred_set = set(preferred)
    all_free: list[tuple[int, int]] = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 0 and (r, c) not in preferred_set:
                all_free.append((r, c))
    pool = preferred + all_free
    if len(pool) < 2:
        raise ValueError(f'Grid contains fewer than two free cells (found {len(pool)}).')
    idx_start = rng.randrange(len(pool))
    idx_goal = rng.choice([i for i in range(len(pool)) if i != idx_start])
    return (pool[idx_start], pool[idx_goal])

def run_experiment() -> None:
    """Execute the full experimental sweep and write results.csv to the workspace root (RESULTS_PATH from academic_blueprint). At the start, the function checks whether smoke mode is active by reading the environment variable EXPERIMENT_SMOKE; if it equals '1', the function applies SMOKE_OVERRIDES from academic_blueprint to reduce N_REPEATS and N_SEEDS to their smoke values, allowing the experiment to complete within the smoke time limit. Let n_repeats and n_seeds be the effective (possibly overridden) counts. The function iterates over every combination of grid_size from GRID_SIZE_LEVELS and density from DENSITY_LEVELS. For each such (grid_size, density) pair it iterates over seed indices s in range(n_seeds), generating exactly one grid per seed via core.generate_obstacle_grid(size=grid_size, density=density, seed=s), ensuring that each (grid_size, density) pair produces n_seeds unique grid topologies. Inside the seed loop, it iterates over repeat indices r in range(n_repeats). For each repeat r it calls _pick_start_goal(grid, random.Random(s * 1000 + r)) to sample a distinct start–goal pair on the same grid, so that the full set of observations per (grid_size, density) pair is n_seeds unique grids multiplied by n_repeats distinct start–goal pairs, without re-generating grids. For each (grid, start, goal) observation it: (1) runs Dijkstra via core.search_grid(grid, start, goal) once and stores the baseline (path_cost_dij, expanded_dij); (2) checks reachability of the Dijkstra result via math.isinf(path_cost_dij); if the goal is unreachable the observation is skipped entirely; (3) for each weight W from WEIGHT_LEVELS, runs weighted_astar(grid, start, goal, W) and computes expansion_ratio = astar_expanded / expanded_dij and path_cost_ratio = astar_path_cost / path_cost_dij when both methods found a path (math.isinf check on each path_cost value); otherwise those ratios are recorded as float('nan'). The Dijkstra baseline row (metric 'nodes_expanded') is replicated identically for each W value so that every row in the CSV carries the weight dimension in its setting string, allowing figures.py to plot any metric vs weight by filtering the setting column. weighted_astar rows carry metrics 'nodes_expanded', 'expansion_ratio', 'path_cost_ratio' and 'path_found'. The output CSV has columns: method (str, one of 'dijkstra' or 'weighted_astar'), metric (str, one of 'nodes_expanded', 'expansion_ratio', 'path_cost_ratio', 'path_found'), value (float), std_dev (float, empty string for aggregate rows), n_runs (int, empty string for aggregate rows), setting (str, semicolon-delimited key=value pairs 'grid_size=<int>;density=<float>;weight=<float>' for every per-condition row; empty string for aggregate rows). For every (method, metric) pair there is one aggregate row with empty setting whose value is the mean over all per-condition rows of that method and metric. The function writes the DataFrame to RESULTS_PATH using pandas to_csv with index=False. The metrics produced are 'nodes_expanded' (for both methods), 'expansion_ratio' (for weighted_astar only), 'path_cost_ratio' (for weighted_astar only), and 'path_found' (for weighted_astar only). The method values written to the CSV are 'dijkstra' and 'weighted_astar', matching the hypothesis method and baseline fields from the outline. The conditions varied are grid_size, density and weight, encoded as setting keys 'grid_size', 'density' and 'weight'."""
    n_repeats: int = N_REPEATS
    n_seeds: int = N_SEEDS
    if os.environ.get('EXPERIMENT_SMOKE') == '1':
        n_repeats = int(SMOKE_OVERRIDES['N_REPEATS'])
        n_seeds = int(SMOKE_OVERRIDES['N_SEEDS'])
    raw_rows: list[dict[str, object]] = []
    for grid_size in GRID_SIZE_LEVELS:
        for density in DENSITY_LEVELS:
            for s in range(n_seeds):
                grid = generate_obstacle_grid(size=grid_size, density=density, seed=s)
                for r in range(n_repeats):
                    start, goal = _pick_start_goal(grid, random.Random(s * 1000 + r))
                    path_cost_dij, expanded_dij = search_grid(grid, start, goal)
                    if math.isinf(path_cost_dij):
                        continue
                    for weight in WEIGHT_LEVELS:
                        setting = f'grid_size={grid_size};density={density};weight={weight}'
                        raw_rows.append({'method': METHOD_DIJKSTRA, 'metric': METRIC_NODES_EXPANDED, 'value': float(expanded_dij), 'setting': setting})
                        astar_cost, astar_expanded = weighted_astar(grid, start, goal, weight)
                        expansion_ratio: float = float(astar_expanded) / float(expanded_dij) if expanded_dij > 0 else float('nan')
                        if math.isinf(astar_cost):
                            path_cost_ratio: float = float('nan')
                            path_found: float = 0.0
                        else:
                            path_cost_ratio = float(astar_cost) / float(path_cost_dij)
                            path_found = 1.0
                        raw_rows.append({'method': METHOD_WEIGHTED_ASTAR, 'metric': METRIC_NODES_EXPANDED, 'value': float(astar_expanded), 'setting': setting})
                        raw_rows.append({'method': METHOD_WEIGHTED_ASTAR, 'metric': METRIC_EXPANSION_RATIO, 'value': expansion_ratio, 'setting': setting})
                        raw_rows.append({'method': METHOD_WEIGHTED_ASTAR, 'metric': METRIC_PATH_COST_RATIO, 'value': path_cost_ratio, 'setting': setting})
                        raw_rows.append({'method': METHOD_WEIGHTED_ASTAR, 'metric': METRIC_PATH_FOUND, 'value': path_found, 'setting': setting})
    df = pd.DataFrame(raw_rows)
    grouped = df.groupby(['method', 'metric', 'setting'])
    per_setting = grouped['value'].agg(['mean', 'std', 'count']).reset_index()
    per_setting.rename(columns={'mean': 'value', 'std': 'std_dev', 'count': 'n_runs'}, inplace=True)
    agg_rows = df.groupby(['method', 'metric'])['value'].agg(['mean', 'std', 'count']).reset_index().rename(columns={'mean': 'value', 'std': 'std_dev', 'count': 'n_runs'})
    agg_rows['setting'] = ''
    result = pd.concat([per_setting, agg_rows], ignore_index=True)
    result = result[['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']].reset_index(drop=True)
    result.to_csv(RESULTS_PATH, index=False)
