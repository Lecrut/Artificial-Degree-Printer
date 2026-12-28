"""Generate obstacle grids, run Dijkstra and Weighted A* on every combination of grid size, obstacle density, WA* weight, and random seed, aggregate expansion_ratio and cost_ratio metrics, and write results.csv."""
import statistics
import csv
from core import generate_obstacle_grid, search_grid
from weighted_astar import WeightedAStar
import parameters
RESULTS_PATH: str = 'results.csv'

def run_experiment() -> None:
    """Run the full experiment and write results.csv to the workspace root."""
    import math
    from collections import defaultdict

    def _safe_stdev(data: list[float]) -> float:
        if len(data) <= 1:
            return 0.0
        if not all(math.isfinite(v) for v in data):
            return 0.0
        return statistics.stdev(data)
    seeds = parameters.SEEDS
    sizes = parameters.GRID_SIZE_LEVELS
    densities = parameters.DENSITY_LEVELS
    weights = parameters.WEIGHT_LEVELS
    dijkstra_raw: list[tuple[tuple[int, float], int, float]] = []
    wa_star_raw: dict[tuple[int, float, float], list[tuple[float, float]]] = defaultdict(list)
    for size in sizes:
        for density in densities:
            for seed in seeds:
                grid = generate_obstacle_grid(size, density, seed)
                start: tuple[int, int] = (1, 1)
                goal: tuple[int, int] = (size - 2, size - 2)
                d_cost, d_expanded = search_grid(grid, start, goal)
                if math.isinf(d_cost) or d_expanded <= 0:
                    continue
                dijkstra_raw.append(((size, density), d_expanded, d_cost))
                for weight in weights:
                    solver = WeightedAStar(grid, weight)
                    path, w_cost, w_expanded = solver.search(start, goal)
                    if path is None or math.isinf(w_cost):
                        continue
                    exp_ratio: float = float(w_expanded) / float(d_expanded) if d_expanded > 0 else 0.0
                    cost_ratio: float = float(w_cost) / float(d_cost) if d_cost > 0 else 0.0
                    setting_key = (size, density, weight)
                    wa_star_raw[setting_key].append((exp_ratio, cost_ratio))
    fieldnames: list[str] = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
    with open(RESULTS_PATH, 'w', newline='') as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for metric_name in parameters.METRICS:
            d_all_vals: list[float] = []
            d_setting_vals: dict[tuple[int, float], list[float]] = defaultdict(list)
            for (sz, dn), d_expanded, d_cost in dijkstra_raw:
                if metric_name == 'expansion_ratio':
                    self_ratio = float(d_expanded) / float(d_expanded) if d_expanded > 0 else 0.0
                else:
                    self_ratio = float(d_cost) / float(d_cost) if d_cost > 0 else 0.0
                d_all_vals.append(self_ratio)
                d_setting_vals[sz, dn].append(self_ratio)
            for (sz, dn), vals in sorted(d_setting_vals.items()):
                setting_str = f'density={dn};grid_size={sz}'
                writer.writerow({'method': 'dijkstra', 'metric': metric_name, 'value': statistics.mean(vals), 'std_dev': _safe_stdev(vals), 'n_runs': len(vals), 'setting': setting_str})
            if d_all_vals:
                writer.writerow({'method': 'dijkstra', 'metric': metric_name, 'value': statistics.mean(d_all_vals), 'std_dev': _safe_stdev(d_all_vals), 'n_runs': len(d_all_vals), 'setting': ''})
            wa_all_vals: list[float] = []
            wa_setting_vals: dict[tuple[int, float, float], list[float]] = defaultdict(list)
            metric_idx: int = parameters.METRICS.index(metric_name)
            for (sz, dn, w), ratios in wa_star_raw.items():
                for r in ratios:
                    wa_all_vals.append(r[metric_idx])
                    wa_setting_vals[sz, dn, w].append(r[metric_idx])
            for (sz, dn, w), vals in sorted(wa_setting_vals.items()):
                setting_str = f'density={dn};grid_size={sz};weight={w}'
                writer.writerow({'method': 'weighted_astar', 'metric': metric_name, 'value': statistics.mean(vals), 'std_dev': _safe_stdev(vals), 'n_runs': len(vals), 'setting': setting_str})
            if wa_all_vals:
                writer.writerow({'method': 'weighted_astar', 'metric': metric_name, 'value': statistics.mean(wa_all_vals), 'std_dev': _safe_stdev(wa_all_vals), 'n_runs': len(wa_all_vals), 'setting': ''})
