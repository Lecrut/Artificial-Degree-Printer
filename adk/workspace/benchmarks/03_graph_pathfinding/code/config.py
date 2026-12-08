"""Defines all research parameters (sizes, densities, repetitions, seeds, heuristic weights, movement costs, and retry limit) as named constants for the experiment."""
SEED: int = 42
GRID_SIZE: int = 32
OBSTACLE_DENSITY: float = 0.3
REPETITIONS: int = 10
SEEDS: list[int] = [42, 1337, 2024]
WEIGHTS: list[float] = [1.0, 1.5, 2.0, 3.0]
COST_STRAIGHT: float = 1.0
COST_DIAGONAL: float = 1.4142135623730951
MAX_RETRIES: int = 5
