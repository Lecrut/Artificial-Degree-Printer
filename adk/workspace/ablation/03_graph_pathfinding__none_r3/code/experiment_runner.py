"""Orchestrate the full experiment: iterate over all grid sizes, densities, weights and seeds, generate grids via core.generate_obstacle_grid, run Dijkstra (baseline) and Weighted A* on each grid, aggregate metrics into results.csv (tidy format: method, metric, value, std_dev, n_runs, setting), writing results_smoke.csv when results_smoke.csv exists (smoke mode)."""
import statistics
import math
import os
import pandas as pd
import core
import baseline_dijkstra
import weighted_astar
from parameters import GRID_SIZES, DENSITY_LEVELS, WEIGHT_LEVELS, N_REPEATS, SEEDS, START_FRACTION, GOAL_FRACTION, SMOKE_OVERRIDES, RESULTS_FILENAME, SMOKE_RESULTS_FILENAME

def _find_free_cell_spiral(grid: list[list[int]], r: int, c: int, size: int) -> tuple[int, int] | None:
    """Scan in expanding row-major order from (r, c) to find the nearest free cell (grid value 0)."""
    for d in range(size):
        row_lo = max(0, r - d)
        row_hi = min(size - 1, r + d)
        col_lo = max(0, c - d)
        col_hi = min(size - 1, c + d)
        for row in range(row_lo, row_hi + 1):
            for col in range(col_lo, col_hi + 1):
                if max(abs(row - r), abs(col - c)) == d:
                    if grid[row][col] == 0:
                        return (row, col)
    return None

def run_experiment() -> None:
    """Run the full experiment and write the results file.

    Detects smoke mode: if the file named by SMOKE_RESULTS_FILENAME exists in the working directory, run in smoke mode; otherwise run in full mode. In smoke mode, override GRID_SIZES, N_REPEATS and SEEDS with the corresponding values from SMOKE_OVERRIDES. Iterates over all combinations of grid size, density, weight, and seed, generating grids via core.generate_obstacle_grid, running Dijkstra (baseline) and Weighted A*, and aggregating metrics into results.csv in tidy format.

    Args: none. Writes results.csv (or SMOKE_RESULTS_FILENAME in smoke mode) with columns: method, metric, value, std_dev, n_runs, setting.
    """
    smoke_mode = os.path.exists(SMOKE_RESULTS_FILENAME)
    if smoke_mode:
        grid_sizes = list(SMOKE_OVERRIDES['GRID_SIZES'])
        n_repeats = int(SMOKE_OVERRIDES['N_REPEATS'])
        seeds = list(SMOKE_OVERRIDES['SEEDS'])
    else:
        grid_sizes = list(GRID_SIZES)
        n_repeats = int(N_REPEATS)
        seeds = list(SEEDS)
    density_levels = list(DENSITY_LEVELS)
    weight_levels = list(WEIGHT_LEVELS)
    METRICS = ['nodes_expanded', 'cost_ratio', 'path_length', 'success_rate']
    dijkstra_raw: dict[tuple, list] = {}
    astar_raw: dict[tuple, list] = {}
    failure_records: list[dict] = []
    for grid_size in grid_sizes:
        for density in density_levels:
            for seed in seeds:
                grid = core.generate_obstacle_grid(size=grid_size, density=density, seed=seed)
                sr = max(0, min(int(START_FRACTION * grid_size), grid_size - 1))
                sc = max(0, min(int(START_FRACTION * grid_size), grid_size - 1))
                gr = max(0, min(int(GOAL_FRACTION * grid_size), grid_size - 1))
                gc = max(0, min(int(GOAL_FRACTION * grid_size), grid_size - 1))
                if grid[sr][sc] != 0:
                    free = _find_free_cell_spiral(grid, sr, sc, grid_size)
                    if free is None:
                        failure_records.append({'method': 'dijkstra', 'setting_keys': ('grid_size', 'density'), 'setting_vals': (grid_size, density), 'seed': seed})
                        for wl in weight_levels:
                            failure_records.append({'method': 'weighted_astar', 'setting_keys': ('grid_size', 'density', 'weight'), 'setting_vals': (grid_size, density, wl), 'seed': seed})
                        continue
                    sr, sc = free
                if grid[gr][gc] != 0:
                    free = _find_free_cell_spiral(grid, gr, gc, grid_size)
                    if free is None:
                        failure_records.append({'method': 'dijkstra', 'setting_keys': ('grid_size', 'density'), 'setting_vals': (grid_size, density), 'seed': seed})
                        for wl in weight_levels:
                            failure_records.append({'method': 'weighted_astar', 'setting_keys': ('grid_size', 'density', 'weight'), 'setting_vals': (grid_size, density, wl), 'seed': seed})
                        continue
                    gr, gc = free
                start = (sr, sc)
                goal = (gr, gc)
                dijk_result = baseline_dijkstra.run(grid, start, goal)
                dijk_success = bool(dijk_result['success'])
                dijk_cost = float(dijk_result['path_cost']) if dijk_success else math.nan
                dijkstra_raw[grid_size, density, seed] = [int(dijk_result['nodes_expanded']), 1.0, dijk_cost, 1.0 if dijk_success else 0.0]
                for weight in weight_levels:
                    astar_result = weighted_astar.run(grid, start, goal, weight=weight)
                    astar_success = bool(astar_result['success'])
                    if astar_success and dijk_success and math.isfinite(dijk_cost) and (dijk_cost > 0):
                        cost_ratio_val = float(astar_result['path_cost']) / dijk_cost
                    elif astar_success and dijk_success and (dijk_cost <= 0):
                        cost_ratio_val = 0.0
                    else:
                        cost_ratio_val = math.nan
                    astar_raw[grid_size, density, weight, seed] = [int(astar_result['nodes_expanded']), cost_ratio_val, float(astar_result['path_cost']) if astar_success else math.nan, 1.0 if astar_success else 0.0]
    for rec in failure_records:
        sv = rec['setting_vals']
        method = rec['method']
        seed = rec['seed']
        if method == 'dijkstra':
            dijkstra_raw[sv[0], sv[1], seed] = [0, math.nan, math.nan, 0.0]
        else:
            astar_raw[sv[0], sv[1], sv[2], seed] = [0, math.nan, math.nan, 0.0]

    def _make_setting(keys: tuple, vals: tuple) -> str:
        return ';'.join((f'{k}={repr(v)}' for k, v in zip(keys, vals)))

    def _safe_mean_std(values: list[float]) -> tuple[float, float]:
        if not values:
            return (math.nan, 0.0)
        mean_val = sum(values) / len(values)
        std_val = statistics.stdev(values) if len(values) >= 2 else 0.0
        return (mean_val, std_val)
    rows: list[dict[str, object]] = []
    for method_name in ['dijkstra', 'weighted_astar']:
        if method_name == 'dijkstra':
            groups: dict[tuple, list[list]] = {}
            for key, vals in dijkstra_raw.items():
                grp_key = (key[0], key[1])
                if grp_key not in groups:
                    groups[grp_key] = []
                groups[grp_key].append(vals)
        else:
            groups = {}
            for key, vals in astar_raw.items():
                grp_key = (key[0], key[1], key[2])
                if grp_key not in groups:
                    groups[grp_key] = []
                groups[grp_key].append(vals)
        all_vals: list[list] = []
        for grp_key, obs_list in sorted(groups.items()):
            all_vals.extend(obs_list)
            if method_name == 'dijkstra':
                keys = ('grid_size', 'density')
                vals_t = (grp_key[0], grp_key[1])
            else:
                keys = ('grid_size', 'density', 'weight')
                vals_t = (grp_key[0], grp_key[1], grp_key[2])
            setting_str = _make_setting(keys, vals_t)
            for mi, metric_name in enumerate(METRICS):
                clean = [float(row[mi]) for row in obs_list if not math.isnan(row[mi])]
                value, std_dev = _safe_mean_std(clean)
                n_runs = len(clean)
                rows.append({'method': method_name, 'metric': metric_name, 'value': value, 'std_dev': std_dev, 'n_runs': n_runs, 'setting': setting_str})
        for mi, metric_name in enumerate(METRICS):
            clean = [float(row[mi]) for row in all_vals if not math.isnan(row[mi])]
            value, std_dev = _safe_mean_std(clean)
            n_runs = len(clean)
            rows.append({'method': method_name, 'metric': metric_name, 'value': value, 'std_dev': std_dev, 'n_runs': n_runs, 'setting': ''})
    df = pd.DataFrame(rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    output_path = SMOKE_RESULTS_FILENAME if smoke_mode else RESULTS_FILENAME
    df.to_csv(output_path, index=False)
