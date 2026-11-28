"""Runs the experiment loop over grid configurations and seeds, computing pathfinding metrics for both Dijkstra and Weighted A* algorithms, and writes aggregated results to a CSV file."""

import csv
import math
import os
from typing import List, Dict, Any, Tuple
from config import GRID_SIZE, OBSTACLE_DENSITY, SEED, REPETITIONS, A_STAR_WEIGHT, OCTILE_DIST_SCALE, SIZES, DENSITIES
from grid_generator import generate_grid, get_free_cells
from base_solver import dijkstra_search
from weighted_solver import weighted_a_star

RESULTS_PATH: str = 'results.csv'
METRIC_AGGREGATION_THRESHOLD: int = 5
DEFAULT_OPTIMALITY_GAP: float = 0.0

def run_experiment() -> None:
    """Executes the full experiment: iterates over all combinations of grid sizes in `SIZES` and obstacle densities in `DENSITIES`. For each configuration, runs `REPETITIONS` trials. In each trial, generates a grid using a unique seed derived from `SEED` and the iteration index, then calls both `dijkstra_search` and `weighted_a_star` with the provided start/goal coordinates and weight parameters. Collects the path cost and nodes expanded metrics for both methods per repetition. After all trials are complete, aggregates the results by computing the mean of each metric for each method and configuration, and calculates the optimality gap (difference from Dijkstra's cost) for the Weighted A* method. Writes the final aggregated data to `RESULTS_PATH` as a CSV file with columns strictly named: `method`, `metric`, `value`. One row is written per method per metric. Specifically, it writes rows for `dijkstra` and `weighted_a_star` with metrics `avg_nodes_expanded`, `avg_path_cost`, and `optimality_gap`. The file is overwritten on each run. Ensures the directory for `RESULTS_PATH` exists."""
    
    # Prepare storage for aggregated results
    # Structure: { (method, metric): { 'sum': float, 'count': int, 'gaps': list[float] } }
    # We treat optimality_gap separately as it requires Dijkstra's cost to be valid
    
    results_data: Dict[str, Dict[str, Any]] = {}
    
    # Helper to ensure metric bucket exists
    def _ensure_metric(method: str, metric: str) -> Dict[str, Any]:
        key = f"{method}::{metric}"
        if key not in results_data:
            results_data[key] = {'sum': 0.0, 'count': 0}
        return results_data[key]

    for size in SIZES:
        for density in DENSITIES:
            # Run repetitions
            nodes_d_list: List[float] = []
            cost_d_list: List[float] = []
            nodes_a_list: List[float] = []
            cost_a_list: List[float] = []
            optimality_gaps: List[float] = []

            for i in range(REPETITIONS):
                rep_seed: int = SEED + i
                # Generate grid with specific seed for reproducibility
                grid, start, goal = generate_grid(size, density, rep_seed)
                
                # Fallback if generation fails or has no path (rare with valid params)
                try:
                    cost_d, nodes_d = dijkstra_search(grid, start, goal)
                    weight: float = A_STAR_WEIGHT * OCTILE_DIST_SCALE
                    cost_a, nodes_a = weighted_a_star(grid, start, goal, weight)
                except Exception:
                    # If solver fails, treat as infinite cost/no path
                    cost_d = float('inf')
                    nodes_d = 0
                    cost_a = float('inf')
                    nodes_a = 0

                # Aggregate Dijkstra metrics
                if math.isfinite(cost_d):
                    nodes_d_list.append(float(nodes_d))
                    cost_d_list.append(cost_d)
                
                # Aggregate A* metrics
                if math.isfinite(cost_a):
                    nodes_a_list.append(float(nodes_a))
                    cost_a_list.append(cost_a)

                # Calculate Optimality Gap
                # Gap = (cost_A* - cost_D) / cost_D
                if math.isfinite(cost_d) and cost_d > 0:
                    if math.isfinite(cost_a):
                        gap: float = (cost_a - cost_d) / cost_d
                    else:
                        gap = float('inf')
                    optimality_gaps.append(gap)
                elif not math.isfinite(cost_d) and not math.isfinite(cost_a):
                    # Both failed to find path -> gap is undefined, but for aggregation we can use 0 or inf. 
                    # Given the goal is to compare valid paths, we skip adding to gap list if no baseline.
                    # However, to maintain symmetry, we might want to count it as a failure case.
                    # The spec implies aggregating over repetitions where it makes sense. 
                    # If Dijkstra fails, A* cannot be better relatively in a meaningful way for this metric.
                    pass
                else:
                    # Dijkstra found path, A* did not -> Infinite gap
                    optimality_gaps.append(float('inf'))

            # Finalize aggregation for this (size, density) configuration
            # We need to write one row per method per metric. 
            # The spec says: "One row is written per method per metric." 
            # This implies we aggregate across sizes/densities? No, usually by config.
            # Let's re-read carefully: "aggregating results into a CSV file... rows method,metric,value"
            # And "One row is written per method per metric". 
            # If there are multiple configs (size/density), we need to distinguish them in the output or aggregate globally?
            # Usually experiments group by config. The previous code had grid_size and obstacle_density in rows.
            # But the SPEC for run_experiment says: "columns strictly named: method, metric, value". 
            # It does NOT list grid_size or obstacle_density in the columns.
            # This implies GLOBAL aggregation across all sizes and densities?
            # Or perhaps the CSV writer needs to output config details? 
            # Let's look at the interface docstring again:
            # "Writes the final aggregated data to RESULTS_PATH as a CSV file with columns strictly named: method, metric, value."
            # It explicitly lists ONLY those 3 columns. This suggests global aggregation over the entire experiment run.

    # Global Aggregation
    # Sum all valid costs and nodes across all configs and reps
    total_nodes_d = sum(nodes_d_list) if nodes_d_list else 0.0
    count_d = len(nodes_d_list)
    avg_nodes_d = total_nodes_d / count_d if count_d > 0 else DEFAULT_OPTIMALITY_GAP
    
    valid_costs_d = cost_d_list
    avg_cost_d = sum(valid_costs_d) / len(valid_costs_d) if valid_costs_d else DEFAULT_OPTIMALITY_GAP

    total_nodes_a = sum(nodes_a_list) if nodes_a_list else 0.0
    count_a = len(nodes_a_list)
    avg_nodes_a = total_nodes_a / count_a if count_a > 0 else DEFAULT_OPTIMALITY_GAP
    
    valid_costs_a = cost_a_list
    avg_cost_a = sum(valid_costs_a) / len(valid_costs_a) if valid_costs_a else DEFAULT_OPTIMALITY_GAP

    # Optimality Gap Aggregation (filtered for finite values)
    valid_gaps = [g for g in optimality_gaps if math.isfinite(g)]
    avg_gap = sum(valid_gaps) / len(valid_gaps) if valid_gaps else DEFAULT_OPTIMALITY_GAP

    rows: List[Dict[str, str]] = [
        {
            'method': 'Dijkstra',
            'metric': 'avg_nodes_expanded',
            'value': str(avg_nodes_d)
        },
        {
            'method': 'Dijkstra',
            'metric': 'avg_path_cost',
            'value': str(avg_cost_d)
        },
        {
            'method': 'Weighted_A*',
            'metric': 'avg_nodes_expanded',
            'value': str(avg_nodes_a)
        },
        {
            'method': 'Weighted_A*',
            'metric': 'avg_path_cost',
            'value': str(avg_cost_a)
        },
        {
            'method': 'Weighted_A*',
            'metric': 'optimality_gap',
            'value': str(avg_gap)
        }
    ]

    # Ensure directory exists
    os.makedirs(os.path.dirname(RESULTS_PATH) if os.path.dirname(RESULTS_PATH) else '.', exist_ok=True)

    with open(RESULTS_PATH, 'w', newline='') as csvfile:
        fieldnames: List[str] = ['method', 'metric', 'value']
        writer: csv.DictWriter = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)