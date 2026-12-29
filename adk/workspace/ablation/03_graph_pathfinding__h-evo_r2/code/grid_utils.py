"""Provide grid generation wrappers, start-goal selection, path validation, and a Dijkstra baseline function with path reconstruction that builds on core.py and exposes the baseline's expanded-node count and reconstructed path."""
import core
import heapq
import math
import random

_MAX_TRIES: int = 1000
_MOVES: list[tuple[int, int]] = [(0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def generate_grid(size: int, density: float, seed: int) -> list[list[int]]:
    """Generate a size×size grid by delegating to core.generate_obstacle_grid(size, density, seed). Returns a 2D list of ints where 1 is an obstacle and 0 is a free cell; the top row and right column remain free per core's convention. Calling with the same (size, density, seed) produces an identical grid."""
    return core.generate_obstacle_grid(size, density, seed)


def pick_start_goal(grid: list[list[int]]) -> tuple[tuple[int, int], tuple[int, int]]:
    """Randomly select a start cell and a goal cell from the free cells (value 0) of the grid. Returns a tuple (start, goal) where each element is a (row, col) coordinate tuple. Raises ValueError if the grid contains no free cells or fewer than two free cells. The selection is not seeded internally; callers control randomness via the grid generation seed and the state of random at call time."""
    free_cells: list[tuple[int, int]] = [(r, c) for r, row in enumerate(grid) for c, val in enumerate(row) if val == 0]
    if len(free_cells) < 2:
        raise ValueError(f'Grid must have at least two free cells, found {len(free_cells)}.')
    start, goal = random.sample(free_cells, 2)
    return (start, goal)


def validate_path(grid: list[list[int]], path: list[tuple[int, int]]) -> bool:
    """Check that every cell in path lies within grid bounds, is a free cell (value 0), and that each consecutive pair of cells is a valid 8-connected neighbor (|dr| ≤ 1 and |dc| ≤ 1, not both zero). Returns True if all conditions hold, False otherwise. An empty path or a single-element path is valid (returns True) provided the element(s) are free and in-bounds."""
    if not path:
        return True
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    for i, (r, c) in enumerate(path):
        if r < 0 or r >= rows or c < 0 or c >= cols:
            return False
        if grid[r][c] != 0:
            return False
        if i > 0:
            prev_r, prev_c = path[i - 1]
            dr = abs(r - prev_r)
            dc = abs(c - prev_c)
            if dr > 1 or dc > 1 or (dr == 0 and dc == 0):
                return False
    return True


def run_dijkstra_baseline(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> tuple[list[tuple[int, int]], float, int]:
    """Run a Dijkstra search on the 8-connected grid using the same cost model as core.py (straight step cost 1, diagonal step cost sqrt(2)) with predecessor-based path reconstruction. Returns (path, cost, expansions) where path is the ordered list of (row, col) tuples from start to goal inclusive, cost is the optimal path cost (float, the sum of step costs along the path), and expansions is the integer number of nodes expanded (popped from the priority queue and processed). If the goal is unreachable, returns ([], float('inf'), expansions) where expansions is the number of nodes expanded before the search exhausts. The returned path is valid according to validate_path. The path_length metric for Dijkstra is len(path). Deterministic: the same grid, start, and goal always produce the same result."""
    rows: int = len(grid)
    cols: int = len(grid[0]) if rows > 0 else 0
    dist: dict[tuple[int, int], float] = {start: 0.0}
    prev: dict[tuple[int, int], tuple[int, int]] = {}
    visited: set[tuple[int, int]] = set()
    counter: int = 0
    pq: list[tuple[float, int, tuple[int, int]]] = [(0.0, counter, start)]
    expansions: int = 0
    while pq:
        d, _, node = heapq.heappop(pq)
        if node in visited:
            continue
        visited.add(node)
        expansions += 1
        if node == goal:
            break
        r, c = node
        for dr, dc in _MOVES:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                w: float = math.sqrt(2.0) if (dr != 0 and dc != 0) else 1.0
                nd: float = d + w
                nbr: tuple[int, int] = (nr, nc)
                if nd < dist.get(nbr, math.inf):
                    dist[nbr] = nd
                    prev[nbr] = node
                    counter += 1
                    heapq.heappush(pq, (nd, counter, nbr))
    if goal not in dist:
        return ([], math.inf, expansions)
    path: list[tuple[int, int]] = []
    cur: tuple[int, int] = goal
    while cur != start:
        path.append(cur)
        cur = prev[cur]
    path.append(start)
    path.reverse()
    return (path, dist[goal], expansions)
