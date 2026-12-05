"""Provides the shared grid generator and the baseline Dijkstra search algorithm for 8-connected grids."""
import heapq
import math
import random
import config

DIAGONAL_COST: float = math.sqrt(2.0)


def generate_obstacle_grid(
    size: int = config.GRID_SIZE, density: float = config.OBSTACLE_DENSITY, seed: int = config.SEED
) -> list[list[int]]:
    """Generates a square grid of obstacles and free cells.

    Returns a 2D list of integers where a value of 1 represents an obstacle and 0 represents a free cell.
    The grid dimensions are size x size. Obstacles are placed randomly with probability density,
    using seed for deterministic reproducibility. The starting row (row 0) and the ending column
    (last column) are always kept free (set to 0) to ensure the start and goal are not blocked.
    """
    rng = random.Random(seed)
    grid = [[1 if rng.random() < density else 0 for _ in range(size)] for _ in range(size)]
    for i in range(size):
        grid[0][i] = 0
        grid[i][size - 1] = 0
    return grid


def search_grid(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> tuple[float, int]:
    """Executes Dijkstra's algorithm on the 8-connected grid.

    Movement costs are 1.0 for orthogonal steps and DIAGONAL_COST for diagonal steps.
    Returns (path_cost, expanded_nodes) where path_cost is the total cost of the shortest path
    and expanded_nodes is the number of nodes popped. If the goal is unreachable, returns (inf, expanded_nodes).
    """
    n = len(grid)
    if not (0 <= start[0] < n and 0 <= start[1] < n):
        return float("inf"), 0
    if not (0 <= goal[0] < n and 0 <= goal[1] < n):
        return float("inf"), 0
    if grid[start[0]][start[1]] == 1:
        return float("inf"), 0
    if grid[goal[0]][goal[1]] == 1:
        return float("inf"), 0

    pq: list[tuple[float, tuple[int, int]]] = [(0.0, start)]
    dist: dict[tuple[int, int], float] = {start: 0.0}
    visited: set[tuple[int, int]] = set()
    expanded = 0
    neighbors = [
        (-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
        (-1, -1, DIAGONAL_COST), (-1, 1, DIAGONAL_COST), (1, -1, DIAGONAL_COST), (1, 1, DIAGONAL_COST),
    ]
    while pq:
        d, curr = heapq.heappop(pq)
        if curr in visited:
            continue
        visited.add(curr)
        expanded += 1
        if curr == goal:
            return d, expanded
        cr, cc = curr
        for dr, dc, cost in neighbors:
            nr, nc = cr + dr, cc + dc
            if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0:
                nxt, nxt_d = (nr, nc), d + cost
                if nxt not in dist or nxt_d < dist[nxt]:
                    dist[nxt] = nxt_d
                    heapq.heappush(pq, (nxt_d, nxt))
    return float("inf"), expanded
