"""Wraps obstacle grid generation logic to produce valid start/goal pairs on free cells."""

import random
from config import SEED, GRID_SIZE, OBSTACLE_DENSITY

CELL_FREE: int = 0
CELL_OBSTACLE: int = 1
MIN_FREE_CELLS_FOR_PAIR: int = 2

def generate_grid(size: int, density: float, seed_offset: int) -> tuple[list[list[int]], tuple[int, int], tuple[int, int]]:
    """Generates a square grid of size `size` x `size` containing obstacles. The grid is represented as a 2D list of integers where CELL_FREE (0) represents a free cell and CELL_OBSTACLE (1) represents an obstacle. Obstacles are placed randomly with probability `density`. Reproducibility is ensured by combining the module-level SEED constant with the provided `seed_offset`. Returns a tuple containing: 1) the generated grid structure, 2) the start coordinate (row, col), and 3) the goal coordinate (row, col), both guaranteed to be on free cells. If `size` is too small or density too high such that valid start/goal pairs cannot be found, raises ValueError."""
    rng = random.Random(SEED + seed_offset)
    grid: list[list[int]] = [
        [CELL_OBSTACLE if rng.random() < density else CELL_FREE for _ in range(size)]
        for _ in range(size)
    ]

    free_cells: list[tuple[int, int]] = get_free_cells(grid)

    if len(free_cells) < MIN_FREE_CELLS_FOR_PAIR:
        raise ValueError("Not enough free cells to define start and goal.")

    start: tuple[int, int] = rng.choice(free_cells)
    remaining_free: list[tuple[int, int]] = [c for c in free_cells if c != start]
    goal: tuple[int, int] = rng.choice(remaining_free)

    return grid, start, goal

def get_free_cells(grid: list[list[int]]) -> list[tuple[int, int]]:
    """Scans the provided grid and returns a list of coordinates for all free cells (cells with value CELL_FREE). Each coordinate is a tuple (row, col) using zero-based indexing. Returns an empty list if the grid contains no free cells."""
    free_cells: list[tuple[int, int]] = []
    rows: int = len(grid)
    for r in range(rows):
        cols: int = len(grid[r])
        for c in range(cols):
            if grid[r][c] == CELL_FREE:
                free_cells.append((r, c))
    return free_cells
