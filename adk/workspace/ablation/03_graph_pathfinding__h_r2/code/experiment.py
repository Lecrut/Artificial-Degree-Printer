"""Run the full experiment sweep over weight, grid size and density factors, measure expansions and path cost for each method, aggregate results across repetitions and seeds, and write results.csv."""
import os
import numpy as np
import pandas as pd
from parameters import WEIGHT_LEVELS, GRID_SIZES, DENSITY_LEVELS, REPETITIONS, SEEDS, SMOKE_OVERRIDES, NO_SOLUTION_SENTINEL
from weighted_astar import weighted_astar
from baseline import count_expanding_search_grid
from core import generate_obstacle_grid

def run() -> None:
    """Run the full experiment sweep and write results.csv in the current working directory."""
    _grid_sizes = GRID_SIZES.copy()
    _density_levels = DENSITY_LEVELS.copy()
    _repetitions = REPETITIONS
    if 'GRID_SIZES' in SMOKE_OVERRIDES:
        _grid_sizes = SMOKE_OVERRIDES['GRID_SIZES']
    if 'DENSITY_LEVELS' in SMOKE_OVERRIDES:
        _density_levels = SMOKE_OVERRIDES['DENSITY_LEVELS']
    if 'REPETITIONS' in SMOKE_OVERRIDES:
        _repetitions = SMOKE_OVERRIDES['REPETITIONS']
    _expansions: dict[str, dict[str, list[float]]] = {}
    _path_costs: dict[str, dict[str, list[float]]] = {}
    for gs in _grid_sizes:
        for dn in _density_levels:
            for sd in SEEDS:
                for rep in range(_repetitions):
                    effective_seed = sd + rep * 10000
                    grid = generate_obstacle_grid(gs, dn, effective_seed)
                    start = (0, 0)
                    goal = (gs - 1, gs - 1)
                    dp_cost, dp_exp = count_expanding_search_grid(grid, start, goal)
                    if dp_cost != NO_SOLUTION_SENTINEL:
                        _sk_dp = f'grid_size={gs};density={dn}'
                        _expansions.setdefault('dijkstra', {}).setdefault(_sk_dp, []).append(float(dp_exp))
                        _path_costs.setdefault('dijkstra', {}).setdefault(_sk_dp, []).append(float(dp_cost))
                    for wt in WEIGHT_LEVELS:
                        _path, _exp = weighted_astar(grid, start, goal, wt)
                        if len(_path) > 0:
                            _pc = float(sum((np.hypot(_path[i][0] - _path[i + 1][0], _path[i][1] - _path[i + 1][1]) for i in range(len(_path) - 1))))
                            sk = f'grid_size={gs};density={dn};weight={wt}'
                            _expansions.setdefault('weighted_astar', {}).setdefault(sk, []).append(float(_exp))
                            _path_costs.setdefault('weighted_astar', {}).setdefault(sk, []).append(_pc)
    _rows: list[dict[str, str | float | int]] = []
    for _mn in ['dijkstra', 'weighted_astar']:
        for _mk, _dv in [('expansions', _expansions), ('path_cost', _path_costs)]:
            _md = _dv[_mn]
            _sk = sorted(_md.keys())
            for _s in _sk:
                _v = _md[_s]
                _rows.append({'method': _mn, 'metric': _mk, 'value': float(np.mean(_v)), 'std_dev': float(np.std(_v, ddof=1)) if len(_v) > 1 else 0.0, 'n_runs': len(_v), 'setting': _s})
            _a = [x for _s in _sk for x in _md[_s]]
            _rows.append({'method': _mn, 'metric': _mk, 'value': float(np.mean(_a)), 'std_dev': float(np.std(_a, ddof=1)) if len(_a) > 1 else 0.0, 'n_runs': len(_a), 'setting': ''})
    _df = pd.DataFrame(_rows)
    _ms = {'dijkstra': 0, 'weighted_astar': 1}
    _mt = {'expansions': 0, 'path_cost': 1}
    _df['_m'] = _df['method'].map(_ms)
    _df['_k'] = _df['metric'].map(_mt)
    _df['_s'] = (_df['setting'] != '').astype(int)
    _df = _df.sort_values(['_m', '_k', '_s', 'setting']).drop(columns=['_m', '_k', '_s'])
    _df.to_csv('results.csv', index=False)
