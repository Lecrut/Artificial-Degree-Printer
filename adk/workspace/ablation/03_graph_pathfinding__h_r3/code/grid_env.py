"""Provide a uniform interface for grid generation and start/goal coordinate extraction by wrapping the existing core.py generator for the pathfinding experiment."""
from core import generate_obstacle_grid

def generate_grid(size: int, density: float, seed: int) -> list[list[int]]:
    """Generate a size x size grid with obstacle density and return it as a list of lists of ints (1 = obstacle, 0 = free cell). Delegates to core.generate_obstacle_grid(size, density, seed) which guarantees the top row and right column remain free. The same (size, density, seed) triple always produces the identical grid. The grid is passed directly to search_grid (from core) and weighted_astar (from weighted_astar) without further conversion."""
    return generate_obstacle_grid(size, density, seed)

def find_start_goal(grid: list[list[int]]) -> tuple[tuple[int, int], tuple[int, int]]:
    """Scan the grid (list of lists of ints, 0 = free, 1 = obstacle) and return (start, goal) as ((row, col), (row, col)) where start is the first free cell in row-major order (top-left, scanning left-to-right then top-to-bottom) and goal is the last free cell in the same order. Uses the convention that the top-left region is the start area and the bottom-right region is the goal area, consistent with core.generate_obstacle_grid keeping the top row and right column free. Raises ValueError if the grid contains no free cells. Returns tuples of ints; coordinates are (row, col) with row indexing the outer list and col indexing the inner list."""
    start: tuple[int, int] | None = None
    goal: tuple[int, int] | None = None
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            if cell == 0:
                if start is None:
                    start = (r, c)
                goal = (r, c)
    if start is None or goal is None:
        raise ValueError('Grid contains no free cells.')
    return (start, goal)
