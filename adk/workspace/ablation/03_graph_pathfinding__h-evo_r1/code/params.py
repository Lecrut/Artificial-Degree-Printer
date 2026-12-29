"""Holds all experiment parameters (grid sizes, obstacle densities, weight levels, repetitions, seeds), smoke overrides for workload constants, and human-readable labels for metrics and methods used in results.csv and figures."""

GRID_SIZES_LEVELS: list[int] = [20, 50, 100]
DENSITY_LEVELS: list[float] = [0.1, 0.2, 0.3]
WEIGHT_LEVELS: list[float] = [1.0, 1.5, 2.0]
N_REPS: int = 5
SEEDS: list[int] = [42, 43, 44, 45, 46]
SMOKE_OVERRIDES: dict[str, int] = {"N_REPS": 1, "SEEDS": 1}
LABELS: dict[str, str] = {
    "nodes_expanded": "Number of Expanded Nodes",
    "path_cost": "Path Cost",
    "suboptimality_ratio": "Suboptimality Ratio",
    "dijkstra": "Dijkstra",
    "weighted_astar": "Weighted A*",
    "grid_size": "Grid Size",
    "density": "Obstacle Density",
    "weight": "Weight",
    "setting": "Setting",
}
