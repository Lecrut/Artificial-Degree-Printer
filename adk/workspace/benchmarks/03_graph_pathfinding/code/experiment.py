"""Runs the full experimental protocol: iterates over grid sizes, obstacle densities, weight values, seeds and repetitions, invokes both Dijkstra and weighted A* on each configuration, computes a paired Wilcoxon signed-rank test per configuration, and writes results.csv with aggregated metrics including statistical_significance."""
import numpy as np
import pandas as pd
import config
import math
import random
from core import generate_obstacle_grid, search_grid, FREE
from weighted_astar import weighted_astar

MAX_WA_STAR_EXPANSIONS: int = -1
MAX_DIJKSTRA_EXPANSIONS: int = -1
UNREACHABLE_MARKER_COST: float = float('inf')
UNREACHABLE_MARKER_EXPANSIONS: int = -1
METRIC_NODE_EXPANSIONS: str = 'node_expansions'
METRIC_PATH_COST: str = 'path_cost'
METRIC_SUBOPTIMALITY_RATIO: str = 'path_cost_suboptimality_ratio'
METRIC_STATISTICAL_SIGNIFICANCE: str = 'statistical_significance'
METHOD_WA_STAR: str = 'weighted_astar'
METHOD_DIJKSTRA: str = 'dijkstra'
SETTING_SEPARATOR: str = ';'
_TOLERANCE: float = 1e-09
_EMPTY: str = ''
_MIN_WILCOXON_SAMPLES: int = 3


def _wilcoxon_pvalue(dijkstra_exp: list[float], wa_star_exp: list[float]) -> float:
    """Returns the two-sided Wilcoxon signed-rank p-value for paired expansions, or 1.0 when undefined."""
    if len(dijkstra_exp) < _MIN_WILCOXON_SAMPLES or len(dijkstra_exp) != len(wa_star_exp):
        return 1.0
    diffs = np.array(wa_star_exp, dtype=float) - np.array(dijkstra_exp, dtype=float)
    nonzero_mask = diffs != 0
    if not np.any(nonzero_mask):
        return 1.0
    filtered = diffs[nonzero_mask]
    n = len(filtered)
    abs_diffs = np.abs(filtered)
    ranks = np.empty(n, dtype=float)
    order = np.argsort(abs_diffs)
    i = 0
    while i < n:
        j = i + 1
        while j < n and abs_diffs[order[j]] == abs_diffs[order[i]]:
            j += 1
        avg_rank = (i + j + 1) / 2.0
        for k in range(i, j):
            ranks[order[k]] = avg_rank
        i = j
    signed_ranks = np.where(filtered > 0, ranks, 0.0)
    W_plus = float(np.sum(signed_ranks))
    W_minus = float(np.sum(np.where(filtered < 0, ranks, 0.0)))
    n_eff = int(np.sum(nonzero_mask))
    n_pairs = n_eff * (n_eff + 1) // 2
    sum_r_sq = n_eff * (n_eff + 1) * (2 * n_eff + 1) / 6.0
    tie_groups: dict[float, int] = {}
    for v in abs_diffs:
        tie_groups[float(v)] = tie_groups.get(float(v), 0) + 1
    tie_correction = 0.0
    for cnt in tie_groups.values():
        if cnt > 1:
            tie_correction += cnt * (cnt + 1) * (2 * cnt + 1)
    tie_correction = tie_correction / 48.0
    var_W = (sum_r_sq - tie_correction) / 4.0
    if var_W <= 0.0:
        return 1.0
    z_stat = (min(W_plus, W_minus) - n_pairs / 2.0) / math.sqrt(var_W)
    p = 2.0 * _norm_cdf(z_stat)
    p = max(0.0, min(1.0, p))
    if math.isnan(p):
        return 1.0
    return float(p)


def _add_mean_rows(rows: list[dict[str, float | str | int]], method: str, values: list[float], metric: str, setting: str) -> None:
    """Appends mean, std_dev, and n_runs for the given values and metric to *rows*."""
    if len(values) == 0:
        return
    arr = np.array(values)
    rows.append({'method': method, 'metric': metric, 'value': float(np.mean(arr)), 'std_dev': float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0, 'n_runs': len(values), 'setting': setting})


def run_experiment() -> None:
    """Runs the full experimental protocol and writes results.csv in the workspace root."""
    records: list[dict[str, float | str | int]] = []
    per_config: dict[tuple[int, float, float], dict[str, list[float]]] = {}
    for grid_size in config.GRID_SIZES:
        for obstacle_density in config.OBSTACLE_DENSITIES:
            for epsilon in config.WEIGHT_VALUES:
                dijkstra_expansions_list: list[float] = []
                wa_star_expansions_list: list[float] = []
                dijkstra_costs: list[float] = []
                wa_star_costs: list[float] = []
                suboptimality_list: list[float] = []
                for si in range(config.SEEDS_PER_PROFILE):
                    seed_val = config.SEED + si
                    for rep in range(config.NUM_REPETITIONS):
                        grid = generate_obstacle_grid(size=grid_size, density=obstacle_density, seed=seed_val + rep)
                        free_cells: list[tuple[int, int]] = [(r, c) for r in range(grid_size) for c in range(grid_size) if grid[r][c] == FREE]
                        if len(free_cells) < 2:
                            continue
                        start_rng = random.Random(seed_val * 1000 + rep)
                        start = start_rng.choice(free_cells)
                        goal_rng = random.Random(seed_val * 1000 + rep + 1)
                        goal = goal_rng.choice(free_cells)
                        if start == goal:
                            continue
                        d_cost, d_exp, _ = search_grid(grid, start, goal)
                        w_cost, w_exp, _ = weighted_astar(grid, start, goal, epsilon)
                        if d_cost >= UNREACHABLE_MARKER_COST:
                            continue
                        if w_cost >= UNREACHABLE_MARKER_COST:
                            continue
                        if d_exp == UNREACHABLE_MARKER_EXPANSIONS:
                            continue
                        if w_exp == UNREACHABLE_MARKER_EXPANSIONS:
                            continue
                        subopt = w_cost / d_cost if abs(d_cost) > _TOLERANCE else 1.0
                        setting_str = f'grid_size={grid_size}{SETTING_SEPARATOR}obstacle_density={obstacle_density}{SETTING_SEPARATOR}epsilon={epsilon}'
                        records.append({'method': METHOD_DIJKSTRA, 'metric': METRIC_NODE_EXPANSIONS, 'value': float(d_exp), 'setting': setting_str})
                        records.append({'method': METHOD_DIJKSTRA, 'metric': METRIC_PATH_COST, 'value': d_cost, 'setting': setting_str})
                        records.append({'method': METHOD_WA_STAR, 'metric': METRIC_NODE_EXPANSIONS, 'value': float(w_exp), 'setting': setting_str})
                        records.append({'method': METHOD_WA_STAR, 'metric': METRIC_PATH_COST, 'value': w_cost, 'setting': setting_str})
                        records.append({'method': METHOD_WA_STAR, 'metric': METRIC_SUBOPTIMALITY_RATIO, 'value': subopt, 'setting': setting_str})
                        dijkstra_expansions_list.append(float(d_exp))
                        wa_star_expansions_list.append(float(w_exp))
                        dijkstra_costs.append(d_cost)
                        wa_star_costs.append(w_cost)
                        suboptimality_list.append(subopt)
                key = (grid_size, obstacle_density, epsilon)
                per_config[key] = {'dijkstra_exp': dijkstra_expansions_list, 'wa_star_exp': wa_star_expansions_list, 'dijkstra_cost': dijkstra_costs, 'wa_star_cost': wa_star_costs, 'subopt': suboptimality_list}
    all_d_exp: list[float] = []
    all_w_exp: list[float] = []
    all_d_cost: list[float] = []
    all_w_cost: list[float] = []
    all_subopt: list[float] = []
    for key in sorted(per_config.keys()):
        bucket = per_config[key]
        all_d_exp.extend(bucket['dijkstra_exp'])
        all_w_exp.extend(bucket['wa_star_exp'])
        all_d_cost.extend(bucket['dijkstra_cost'])
        all_w_cost.extend(bucket['wa_star_cost'])
        all_subopt.extend(bucket['subopt'])
    rows: list[dict[str, float | str | int]] = []
    for key in sorted(per_config.keys()):
        bucket = per_config[key]
        grid_size_s, obstacle_density_s, epsilon_s = key
        setting = f'grid_size={grid_size_s}{SETTING_SEPARATOR}obstacle_density={obstacle_density_s}{SETTING_SEPARATOR}epsilon={epsilon_s}'
        _add_mean_rows(rows, METHOD_DIJKSTRA, bucket['dijkstra_exp'], METRIC_NODE_EXPANSIONS, setting)
        _add_mean_rows(rows, METHOD_DIJKSTRA, bucket['dijkstra_cost'], METRIC_PATH_COST, setting)
        _add_mean_rows(rows, METHOD_WA_STAR, bucket['wa_star_exp'], METRIC_NODE_EXPANSIONS, setting)
        _add_mean_rows(rows, METHOD_WA_STAR, bucket['wa_star_cost'], METRIC_PATH_COST, setting)
        _add_mean_rows(rows, METHOD_WA_STAR, bucket['subopt'], METRIC_SUBOPTIMALITY_RATIO, setting)
        p_value = _wilcoxon_pvalue(bucket['dijkstra_exp'], bucket['wa_star_exp'])
        rows.append({'method': METHOD_WA_STAR, 'metric': METRIC_STATISTICAL_SIGNIFICANCE, 'value': p_value, 'std_dev': '', 'n_runs': len(bucket['dijkstra_exp']), 'setting': setting})
    _add_mean_rows(rows, METHOD_DIJKSTRA, all_d_exp, METRIC_NODE_EXPANSIONS, _EMPTY)
    _add_mean_rows(rows, METHOD_DIJKSTRA, all_d_cost, METRIC_PATH_COST, _EMPTY)
    _add_mean_rows(rows, METHOD_WA_STAR, all_w_exp, METRIC_NODE_EXPANSIONS, _EMPTY)
    _add_mean_rows(rows, METHOD_WA_STAR, all_w_cost, METRIC_PATH_COST, _EMPTY)
    _add_mean_rows(rows, METHOD_WA_STAR, all_subopt, METRIC_SUBOPTIMALITY_RATIO, _EMPTY)
    p_overall = _wilcoxon_pvalue(all_d_exp, all_w_exp)
    rows.append({'method': METHOD_WA_STAR, 'metric': METRIC_STATISTICAL_SIGNIFICANCE, 'value': p_overall, 'std_dev': '', 'n_runs': len(all_d_exp), 'setting': _EMPTY})
    df = pd.DataFrame(rows)
    df.to_csv('results.csv', index=False)


def _norm_cdf(x: float) -> float:
    """Standard normal cumulative distribution function via math.erfc."""
    return 0.5 * math.erfc(-x / math.sqrt(2.0))
