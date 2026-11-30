"""Provides the baseline grid generation and Dijkstra pathfinding implementation on 8-connected grids, serving as the reference method for comparison."""
import heapq
import math
import random
import config

STRAIGHT_COST: float = 1.0
DIAGONAL_COST: float = math.sqrt(2.0)
CELL_EMPTY: int = 0
CELL_OBSTACLE: int = 1
N_NEIGHBORS: int = 8


def generate_obstacle_grid(
    size: int = config.GRID_SIZE,
    density: float = config.OBSTACLE_DENSITY,
    seed: int = config.SEED,
) -> list[list[int]]:
    """A seeded size x size grid: CELL_OBSTACLE is an obstacle, CELL_EMPTY a free cell; the top row and the right column stay free."""
    rng = random.Random(seed)
    grid = [
        [CELL_OBSTACLE if rng.random() < density else CELL_EMPTY for _ in range(size)]
        for _ in range(size)
    ]
    for i in range(size):
        grid[0][i] = CELL_EMPTY
        grid[i][size - 1] = CELL_EMPTY
    return grid


def search_grid(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> tuple[float, int]:
    """Dijkstra search on the 8-connected grid (straight step STRAIGHT_COST, diagonal DIAGONAL_COST): (path cost, expanded nodes),
    or (inf, expanded nodes) when the goal is unreachable."""
    n = len(grid)
    neighbors: list[tuple[int, int, float]] = [
        (-1, 0, STRAIGHT_COST),
        (1, 0, STRAIGHT_COST),
        (0, -1, STRAIGHT_COST),
        (0, 1, STRAIGHT_COST),
        (-1, -1, DIAGONAL_COST),
        (-1, 1, DIAGONAL_COST),
        (1, -1, DIAGONAL_COST),
        (1, 1, DIAGONAL_COST),
    ]
    pq: list[tuple[float, tuple[int, int]]] = [(0.0, start)]
    dist: dict[tuple[int, int], float] = {start: 0.0}
    visited: set[tuple[int, int]] = set()
    expanded = 0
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
            if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == CELL_EMPTY:
                nxt, nxt_d = (nr, nc), d + cost
                if nxt not in dist or nxt_d < dist[nxt]:
                    dist[nxt] = nxt_d
                    heapq.heappush(pq, (nxt_d, nxt))
    return float("inf"), expanded
