"""Defines research parameters for the weighted octile A* experiment."""

SEED: int = 42
GRID_SIZE: int = 32
OBSTACLE_DENSITY: float = 0.22
GRID_SIZES: list[int] = [32, 48, 64]
OBSTACLE_DENSITIES: list[float] = [0.15, 0.25, 0.35]
WEIGHTS: list[float] = [1.0, 1.5, 2.0, 2.5]
N_REPETITIONS: int = 20
SEEDS: list[int] = list(range(42, 42 + N_REPETITIONS))
START_POS: tuple[int, int] = (0, 0)
GOAL_POS: tuple[int, int] = (31, 31)
