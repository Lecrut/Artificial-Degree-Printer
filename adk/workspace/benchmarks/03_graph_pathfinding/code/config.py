"""Holds all research parameters (grid size variations, obstacle density, repetitions, seeds, weights) for experiment configuration."""
from typing import List

CELL_FREE: int = 0
CELL_OBSTACLE: int = 1
SEED: int = 42
REPETITIONS: int = 10
A_STAR_WEIGHT: float = 2.0
OCTILE_DIST_SCALE: float = 1.0
GRID_SIZE: int = 50
OBSTACLE_DENSITY: float = 0.3
SIZES: List[int] = [20, 50, 80]
DENSITIES: List[float] = [0.1, 0.3, 0.5]
