"""Runs the comparison experiment between weighted A* and Dijkstra on fixed opposite-corner start-goal pairs, aggregating results into a CSV file."""
import math
import csv
import config
from core import generate_obstacle_grid, search_grid
from weighted_astar import weighted_astar
METRICS: list[str] = ['expanded_nodes', 'path_cost', 'suboptimality']
CSV_FIELDNAMES: list[str] = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
RESULTS_FILENAME: str = 'results.csv'

def run_experiment() -> None:
    """Executes the comparison experiment for all combinations of grid sizes, obstacle densities, weights, and seeds.

    For each combination, it generates a grid and fixes the start at (0, 0) and the goal at (size - 1, size - 1). It runs the Dijkstra baseline once per grid (method 'dijkstra') and weighted A* once per weight in config.WEIGHTS (method 'astar_w<weight>').

    It computes three metrics: 'expanded_nodes' (int), 'path_cost' (float), and 'suboptimality' (float, defined as (path_cost - dijkstra_cost) / dijkstra_cost when both are finite, otherwise 0.0). The results are aggregated across all seeds and settings. The function writes the results to 'results.csv' in the current working directory. The CSV has columns 'method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'. Each row aggregates the metric for a method across a specific 'size=<int>;density=<float>' setting, plus an aggregate row per method with an empty 'setting' string. Non-finite values (inf/nan) for 'path_cost' and 'suboptimality' are excluded from aggregation.
    """
    method_data: dict[str, dict[str, dict[str, list[float]]]] = {}
    for size in config.GRID_SIZES:
        for density in config.OBSTACLE_DENSITIES:
            setting_str = f'size={size};density={density}'
            for seed in config.SEEDS:
                grid = generate_obstacle_grid(size, density, seed)
                start = (0, 0)
                goal = (size - 1, size - 1)
                d_cost, d_nodes = search_grid(grid, start, goal)
                d_data = method_data.setdefault('dijkstra', {}).setdefault(setting_str, {m: [] for m in METRICS})
                d_data['expanded_nodes'].append(float(d_nodes))
                d_data['path_cost'].append(float(d_cost))
                d_data['suboptimality'].append(0.0)
                for w in config.WEIGHTS:
                    a_cost, a_nodes = weighted_astar(grid, start, goal, w)
                    method_name = f'astar_w{w}'
                    a_data = method_data.setdefault(method_name, {}).setdefault(setting_str, {m: [] for m in METRICS})
                    a_data['expanded_nodes'].append(float(a_nodes))
                    a_data['path_cost'].append(float(a_cost))
                    if d_cost != float('inf') and a_cost != float('inf') and (d_cost > config.EPS):
                        subopt = (a_cost - d_cost) / d_cost
                    else:
                        subopt = 0.0
                    a_data['suboptimality'].append(subopt)
    rows: list[dict[str, object]] = []
    for method, settings in method_data.items():
        for setting, metrics_dict in settings.items():
            for metric in METRICS:
                values = metrics_dict[metric]
                if not values:
                    continue
                if metric in ['path_cost', 'suboptimality']:
                    finite_values = [x for x in values if math.isfinite(x)]
                    if not finite_values:
                        continue
                    values = finite_values
                n = len(values)
                mean_val = sum(values) / n
                variance = sum(((x - mean_val) ** 2 for x in values)) / n
                std_val = variance ** 0.5
                rows.append({'method': method, 'metric': metric, 'value': mean_val, 'std_dev': std_val, 'n_runs': n, 'setting': setting})
        for metric in METRICS:
            all_values: list[float] = []
            for metrics_dict in settings.values():
                all_values.extend(metrics_dict[metric])
            if not all_values:
                continue
            if metric in ['path_cost', 'suboptimality']:
                finite_values = [x for x in all_values if math.isfinite(x)]
                if not finite_values:
                    continue
                all_values = finite_values
            n = len(all_values)
            mean_val = sum(all_values) / n
            variance = sum(((x - mean_val) ** 2 for x in all_values)) / n
            std_val = variance ** 0.5
            rows.append({'method': method, 'metric': metric, 'value': mean_val, 'std_dev': std_val, 'n_runs': n, 'setting': ''})
    with open(RESULTS_FILENAME, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)
