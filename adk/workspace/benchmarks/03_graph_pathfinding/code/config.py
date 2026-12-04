"""Holds the research parameters for the weighted A* vs Dijkstra pathfinding experiment."""

GRID_SIZE: int = 32
OBSTACLE_DENSITY: float = 0.3
SEED: int = 0
GRID_SIZES: list[int] = [16, 32, 64]
OBSTACLE_DENSITIES: list[float] = [0.1, 0.3, 0.5]
N_REPEATS: int = 5
SEEDS: list[int] = [0, 1, 2, 3, 4]
EPS: float = 1e-09
WEIGHTS: list[float] = [1.0, 1.5, 2.0]
