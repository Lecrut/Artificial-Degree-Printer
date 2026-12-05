"""Orchestrates the experimental evaluation of Dijkstra and weighted A* and writes the aggregated results to results.csv."""
import math
import numpy as np
import config
from core import generate_obstacle_grid, search_grid
from octile_astar import weighted_octile_astar
import pandas as pd

RESULTS_FILE: str = 'results.csv'

def run_experiment() -> None:
    """Runs the complete experimental protocol by iterating over every combination of grid size, obstacle density, A* weight, and seed. For each trial, it generates a grid and measures Dijkstra (method 'dijkstra') and weighted A* (method 'weighted_astar') for the metrics 'expanded_nodes', 'path_cost', and 'sub_optimality_ratio'. It computes the sub_optimality_ratio as the path_cost divided by the Dijkstra path_cost (or 1.0 if Dijkstra is unreachable or path_cost is 0), and skips the row if Dijkstra is unreachable. It aggregates the results for all repetitions into tidy rows containing method, metric, value, std_dev, n_runs, and setting, then writes them to 'results.csv'. The 'setting' column for aggregate rows is empty; it contains 'grid_size=<size>;obstacle_density=<density>' for Dijkstra and 'grid_size=<size>;obstacle_density=<density>;weight=<weight>' for weighted A*. The function returns None."""
    start: tuple[int, int] = config.START_POS
    goal: tuple[int, int] = config.GOAL_POS
    
    # records: (method, metric, value, setting, std_dev, n_runs)
    records: list[tuple[str, str, float, str, float, int]] = []
    
    # Data structures to accumulate per-setting values for aggregation
    # Key: (method, metric, setting_str)
    # Value: list of float values
    raw_data: dict[tuple[str, str, str], list[float]] = {}
    
    for size in config.GRID_SIZES:
        for density in config.OBSTACLE_DENSITIES:
            # Dijkstra metrics for this (size, density)
            dij_expanded: list[float] = []
            dij_cost: list[float] = []
            
            # Weighted A* metrics for this (size, density, weight)
            # Key: weight -> {metric -> list of values}
            astar_metrics: dict[float, dict[str, list[float]]] = {
                w: {'expanded': [], 'cost': [], 'ratio': []} for w in config.WEIGHTS
            }
            
            for seed in config.SEEDS:
                grid: list[list[int]] = generate_obstacle_grid(size, density, seed)
                
                d_cost, d_expanded = search_grid(grid, start, goal)
                
                if math.isinf(d_cost):
                    # If Dijkstra can't find a path, we cannot compute ratio or compare fairly.
                    # Skip this seed for all methods to maintain consistent n_runs for settings?
                    # Usually, if Dijkstra fails, A* fails too (same grid). We skip the trial.
                    continue
                
                dij_expanded.append(float(d_expanded))
                dij_cost.append(float(d_cost))
                
                for weight in config.WEIGHTS:
                    a_cost, a_expanded = weighted_octile_astar(grid, start, goal, weight)
                    if math.isinf(a_cost):
                        # A* might fail even if Dijkstra succeeds? Unlikely on connected free components,
                        # but safe to skip if it happens. If Dijkstra succeeded, goal is reachable,
                        # so A* (which is a search algorithm) should find it too unless it's broken.
                        # However, weighted A* is complete. It will find a path.
                        # If it returns inf, something is wrong. Let's assume it finds it.
                        # If it truly fails, we skip this weight for this seed.
                        continue
                    
                    a_ratio: float = float(a_cost) / float(d_cost) if d_cost != 0 else 1.0
                    
                    astar_metrics[weight]['expanded'].append(float(a_expanded))
                    astar_metrics[weight]['cost'].append(float(a_cost))
                    astar_metrics[weight]['ratio'].append(a_ratio)
            
            # Process Dijkstra results for this (size, density)
            if dij_expanded:
                dij_setting = f'grid_size={size};obstacle_density={density}'
                
                mean_exp = float(np.mean(dij_expanded))
                std_exp = float(np.std(dij_expanded))
                records.append(('dijkstra', 'expanded_nodes', mean_exp, dij_setting, std_exp, len(dij_expanded)))
                raw_data.setdefault(('dijkstra', 'expanded_nodes', dij_setting), []).extend(dij_expanded)
                
                mean_cost = float(np.mean(dij_cost))
                std_cost = float(np.std(dij_cost))
                records.append(('dijkstra', 'path_cost', mean_cost, dij_setting, std_cost, len(dij_cost)))
                raw_data.setdefault(('dijkstra', 'path_cost', dij_setting), []).extend(dij_cost)
                
                # Sub-optimality for Dijkstra is always 1.0
                records.append(('dijkstra', 'sub_optimality_ratio', 1.0, dij_setting, 0.0, len(dij_cost)))
                raw_data.setdefault(('dijkstra', 'sub_optimality_ratio', dij_setting), []).extend([1.0] * len(dij_cost))

            # Process Weighted A* results for this (size, density, weight)
            for weight in config.WEIGHTS:
                metrics = astar_metrics[weight]
                if not metrics['expanded']:
                    continue
                
                a_setting = f'grid_size={size};obstacle_density={density};weight={weight}'
                
                mean_exp = float(np.mean(metrics['expanded']))
                std_exp = float(np.std(metrics['expanded']))
                records.append(('weighted_astar', 'expanded_nodes', mean_exp, a_setting, std_exp, len(metrics['expanded'])))
                raw_data.setdefault(('weighted_astar', 'expanded_nodes', a_setting), []).extend(metrics['expanded'])
                
                mean_cost = float(np.mean(metrics['cost']))
                std_cost = float(np.std(metrics['cost']))
                records.append(('weighted_astar', 'path_cost', mean_cost, a_setting, std_cost, len(metrics['cost'])))
                raw_data.setdefault(('weighted_astar', 'path_cost', a_setting), []).extend(metrics['cost'])
                
                mean_ratio = float(np.mean(metrics['ratio']))
                std_ratio = float(np.std(metrics['ratio']))
                records.append(('weighted_astar', 'sub_optimality_ratio', mean_ratio, a_setting, std_ratio, len(metrics['ratio'])))
                raw_data.setdefault(('weighted_astar', 'sub_optimality_ratio', a_setting), []).extend(metrics['ratio'])

    # Prepare DataFrame for setting-specific rows
    df_settings = pd.DataFrame(records, columns=['method', 'metric', 'value', 'setting', 'std_dev', 'n_runs'])

    # Compute Aggregates
    # We need to aggregate across all settings for each (method, metric)
    # To do this correctly (pooled std), we use the raw_data collected above.
    # Key: (method, metric)
    # Value: list of all values from all settings/seeds for that method/metric
    aggregated_raw: dict[tuple[str, str], list[float]] = {}
    
    for (method, metric, setting), values in raw_data.items():
        key = (method, metric)
        if key not in aggregated_raw:
            aggregated_raw[key] = []
        aggregated_raw[key].extend(values)
    
    agg_records: list[tuple[str, str, float, str, float, int]] = []
    for (method, metric), values in aggregated_raw.items():
        if not values:
            continue
        mean_val = float(np.mean(values))
        std_val = float(np.std(values))
        if math.isnan(std_val):
            std_val = 0.0
        n_runs = len(values)
        agg_records.append((method, metric, mean_val, '', std_val, n_runs))

    # Combine setting rows and aggregate rows
    all_records = records + agg_records
    
    if not all_records:
        df_final = pd.DataFrame(columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
        df_final.to_csv(RESULTS_FILE, index=False)
        return

    df_final = pd.DataFrame(all_records, columns=['method', 'metric', 'value', 'setting', 'std_dev', 'n_runs'])
    # Reorder columns to match required: method, metric, value, std_dev, n_runs, setting
    df_final = df_final[['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']]
    
    # Remove duplicates if any occurred (should not happen with unique setting keys + empty aggregate)
    df_final = df_final.drop_duplicates()
    
    df_final.to_csv(RESULTS_FILE, index=False)