"""Orchestrates the full comparative experiment: runs Dijkstra and weighted A* on all parameter combinations, computes metrics, and writes results.csv."""
import pandas as pd
import numpy as np
from parameters import GRID_SIZES, OBSTACLE_DENSITIES, WEIGHTS, NUM_SEEDS, SEEDS, NUM_REPETITIONS, REPEATED_SEEDS
from grid import generate_grid
from dijkstra import dijkstra_search
from weighted_astar import weighted_astar_search
START: tuple[int, int] = (0, 0)
RESULTS_FILE: str = 'results.csv'

def run_experiment() -> None:
    """Entry point that runs the full comparative experiment and writes `results.csv` in the current working directory."""
    records: list[dict] = []
    for size in GRID_SIZES:
        for density in OBSTACLE_DENSITIES:
            for weight in WEIGHTS:
                for seed in SEEDS:
                    goal: tuple[int, int] = (size - 1, size - 1)
                    d_costs: list[float] = []
                    d_nodes: list[int] = []
                    a_costs: list[float] = []
                    a_nodes: list[int] = []
                    for _ in range(NUM_REPETITIONS):
                        grid = generate_grid(size, density, seed)
                        d_cost, d_exp, _ = dijkstra_search(grid, START, goal)
                        a_cost, a_exp, _ = weighted_astar_search(grid, START, goal, weight)
                        d_costs.append(float(d_cost))
                        d_nodes.append(int(d_exp))
                        a_costs.append(float(a_cost))
                        a_nodes.append(int(a_exp))
                    setting = f'density={density};size={size};weight={weight}'
                    d_path = np.array(d_costs)
                    d_node = np.array(d_nodes, dtype=float)
                    a_path = np.array(a_costs)
                    a_node = np.array(a_nodes, dtype=float)
                    sub = np.where(np.isinf(d_path), 0.0, np.where(np.isinf(a_path), 1.0, (a_path - d_path) / d_path))
                    n_rep = NUM_REPETITIONS
                    records.append({'method': 'dijkstra', 'metric': 'expanded_nodes', 'value': float(np.mean(d_node)), 'std_dev': float(np.std(d_node)), 'n_runs': n_rep, 'setting': setting})
                    records.append({'method': 'dijkstra', 'metric': 'path_cost', 'value': float(np.mean(d_path)), 'std_dev': float(np.std(d_path)), 'n_runs': n_rep, 'setting': setting})
                    records.append({'method': 'weighted_astar', 'metric': 'expanded_nodes', 'value': float(np.mean(a_node)), 'std_dev': float(np.std(a_node)), 'n_runs': n_rep, 'setting': setting})
                    records.append({'method': 'weighted_astar', 'metric': 'path_cost', 'value': float(np.mean(a_path)), 'std_dev': float(np.std(a_path)), 'n_runs': n_rep, 'setting': setting})
                    records.append({'method': 'weighted_astar', 'metric': 'suboptimality', 'value': float(np.mean(sub)), 'std_dev': float(np.std(sub)), 'n_runs': n_rep, 'setting': setting})
    df = pd.DataFrame(records)
    agg_rows: list[dict] = []
    for method, metric in [('dijkstra', 'expanded_nodes'), ('dijkstra', 'path_cost'), ('weighted_astar', 'expanded_nodes'), ('weighted_astar', 'path_cost'), ('weighted_astar', 'suboptimality')]:
        mask = (df['method'] == method) & (df['metric'] == metric)
        setting_df = df[mask & (df['setting'] != '')]
        if len(setting_df) > 0:
            means = setting_df['value'].values
            agg_rows.append({'method': method, 'metric': metric, 'value': float(np.mean(means)), 'std_dev': float(np.std(means)), 'n_runs': int(setting_df['n_runs'].sum()), 'setting': ''})
    df = pd.concat([df, pd.DataFrame(agg_rows)], ignore_index=True)
    df.to_csv(RESULTS_FILE, index=False)
