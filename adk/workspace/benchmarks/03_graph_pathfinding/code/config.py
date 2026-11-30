"""Holds all research parameters defining the experimental protocol for the weighted Octile A* vs Dijkstra comparison."""

SEED: int = 42
GRID_SIZE: int = 32
OBSTACLE_DENSITY: float = 0.2
GRID_SIZES: list[int] = [16, 32, 48, 64]
OBSTACLE_DENSITIES: list[float] = [0.2, 0.3, 0.4]
WEIGHTS: list[float] = [1.0, 1.5, 2.0]
NUM_SEEDS: int = 5
REPS_PER_CONFIG: int = 10
SUCCESS_CRITERION: float = 1.5
