"""Experiment entrypoint that iterates over all factor combinations (grid size, density, weight), runs Dijkstra and Weighted A* on each generated grid, computes per-run metrics, aggregates results across repetitions, and writes results.csv with columns method, metric, value, std_dev, n_runs, setting."""
from dataclasses import dataclass
import itertools
import math
import numpy as np
import pandas as pd
from core import generate_obstacle_grid, search_grid
from heuristic import octile_distance
from parameters import GRID_SIZES, DENSITY_LEVELS, WEIGHT_LEVELS, N_REPEATS, SEEDS, SMOKE_OVERRIDES, OPTIMALITY_TOLERANCE
from weighted_astar import weighted_astar

METRICS: list[str] = ['expansion_ratio', 'cost_ratio', 'optimality_rate', 'mean_expansions']


@dataclass
class _RunResult:
    """Per-seed metrics collected for one grid configuration after both Dijkstra and Weighted A* have been run on the same grid."""
    expansion_ratio: float
    cost_ratio: float
    optimality: float
    astar_expansions: int
    dijkstra_expansions: int


def _compute_search_diagnostics(grid: tuple[tuple[int, ...], ...], start: tuple[int, int], goal: tuple[int, int]) -> float:
    """Return the octile distance (heuristic value) from start to goal on the given grid, computed via the octile_distance function from the heuristic module. This value is the baseline heuristic estimate used for diagnostics. Returns a float >= 0. The function is deterministic: identical inputs always produce the same output."""
    return octile_distance(start, goal)


def run_experiment() -> None:
    """Run the full grid-pathfinding experiment and write results to results.csv in the working directory."""
    n_reps = SMOKE_OVERRIDES.get('N_REPEATS', N_REPEATS)
    seeds = SEEDS[:n_reps]
    _METHOD_ASTAR = 'weighted_astar'
    _METHOD_DIJKSTRA = 'dijkstra'
    _METRIC_KEYS: list[tuple[str, str]] = [
        ('expansion_ratio', 'expansion_ratio'),
        ('cost_ratio', 'cost_ratio'),
        ('optimality_rate', 'optimality'),
    ]

    config_rows: list[dict[str, object]] = []
    all_astar: list[_RunResult] = []
    all_dijkstra_exp: list[int] = []

    # Deduplicate Dijkstra expansions by (grid_size, density, seed) so that
    # each unique grid contributes exactly one observation regardless of weight.
    dijkstra_exp_by_setting: dict[tuple[int, float], dict[int, int]] = {}

    for grid_size, density, weight in itertools.product(GRID_SIZES, DENSITY_LEVELS, WEIGHT_LEVELS):
        combo_results: list[_RunResult] = []
        for seed in seeds:
            grid = generate_obstacle_grid(size=grid_size, density=density, seed=seed)
            grid_tuple: tuple[tuple[int, ...], ...] = tuple((tuple(row) for row in grid))
            start: tuple[int, int] = (0, 0)
            goal: tuple[int, int] = (grid_size - 1, grid_size - 1)

            dijkstra_path, dijkstra_cost, dijkstra_expansions = search_grid(grid, start, goal)
            if math.isinf(dijkstra_cost):
                continue
            if dijkstra_cost == 0.0:
                continue

            wa_path, wa_cost, wa_expansions = weighted_astar(grid_tuple, start, goal, weight)
            if not wa_path:
                continue

            expansion_ratio = wa_expansions / dijkstra_expansions if dijkstra_expansions > 0 else 1.0
            cost_ratio = wa_cost / dijkstra_cost
            optimality = 1.0 if abs(wa_cost - dijkstra_cost) <= OPTIMALITY_TOLERANCE * dijkstra_cost else 0.0

            combo_results.append(_RunResult(
                expansion_ratio=expansion_ratio,
                cost_ratio=cost_ratio,
                optimality=optimality,
                astar_expansions=wa_expansions,
                dijkstra_expansions=dijkstra_expansions,
            ))

            # Deduplicate: store only the first expansion value per (grid_size, density, seed).
            setting_key = (grid_size, density)
            if setting_key not in dijkstra_exp_by_setting:
                dijkstra_exp_by_setting[setting_key] = {}
            if seed not in dijkstra_exp_by_setting[setting_key]:
                dijkstra_exp_by_setting[setting_key][seed] = dijkstra_expansions

        all_astar.extend(combo_results)

        if combo_results:
            setting = f'grid_size={grid_size};density={density};weight={weight}'
            for metric_name, metric_key in _METRIC_KEYS:
                values = [getattr(r, metric_key) for r in combo_results]
                config_rows.append({
                    'method': _METHOD_ASTAR,
                    'metric': metric_name,
                    'value': float(np.mean(values)),
                    'std_dev': float(np.std(values, ddof=0)) if len(values) >= 2 else float('nan'),
                    'n_runs': len(values),
                    'setting': setting,
                })

            astar_exps = [r.astar_expansions for r in combo_results]
            config_rows.append({
                'method': _METHOD_ASTAR,
                'metric': 'mean_expansions',
                'value': float(np.mean(astar_exps)),
                'std_dev': float(np.std(astar_exps, ddof=0)) if len(astar_exps) >= 2 else float('nan'),
                'n_runs': len(astar_exps),
                'setting': setting,
            })

    # Emit per-configuration Dijkstra rows using deduplicated data.
    for (gs, dens), seed_exp_map in dijkstra_exp_by_setting.items():
        exps = list(seed_exp_map.values())
        if not exps:
            continue
        setting = f'grid_size={gs};density={dens}'
        config_rows.append({
            'method': _METHOD_DIJKSTRA,
            'metric': 'mean_expansions',
            'value': float(np.mean(exps)),
            'std_dev': float(np.std(exps, ddof=0)) if len(exps) >= 2 else float('nan'),
            'n_runs': len(exps),
            'setting': setting,
        })
        all_dijkstra_exp.extend(exps)

    rows: list[dict[str, object]] = list(config_rows)

    if all_astar:
        for metric_name, key in _METRIC_KEYS:
            vals = [getattr(r, key) for r in all_astar]
            rows.append({
                'method': _METHOD_ASTAR,
                'metric': metric_name,
                'value': float(np.mean(vals)),
                'std_dev': float(np.std(vals, ddof=0)) if len(vals) >= 2 else float('nan'),
                'n_runs': len(vals),
                'setting': '',
            })
        astar_exps_all = [r.astar_expansions for r in all_astar]
        rows.append({
            'method': _METHOD_ASTAR,
            'metric': 'mean_expansions',
            'value': float(np.mean(astar_exps_all)),
            'std_dev': float(np.std(astar_exps_all, ddof=0)) if len(astar_exps_all) >= 2 else float('nan'),
            'n_runs': len(astar_exps_all),
            'setting': '',
        })

    if all_dijkstra_exp:
        rows.append({
            'method': _METHOD_DIJKSTRA,
            'metric': 'mean_expansions',
            'value': float(np.mean(all_dijkstra_exp)),
            'std_dev': float(np.std(all_dijkstra_exp, ddof=0)) if len(all_dijkstra_exp) >= 2 else float('nan'),
            'n_runs': len(all_dijkstra_exp),
            'setting': '',
        })

    df = pd.DataFrame(rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df.to_csv('results.csv', index=False)
