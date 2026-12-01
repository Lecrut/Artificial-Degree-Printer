"""Defines the research parameters for the weighted A* pathfinding experiment, including grid configurations, heuristic weights, start and goal positions, and experimental repetition settings."""

SIZES: list[int] = [20, 40, 60]
DENSITIES: list[float] = [0.1, 0.3]
WEIGHTS: list[float] = [1.0, 1.5, 2.0]
START: tuple[int, int] = (0, 0)
GOAL: tuple[int, int] = (9, 9)
REPS: int = 10
SEEDS: list[int] = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
