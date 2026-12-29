"""Standalone Dijkstra search on the 8-connected grid, returning (path_cost, expanded_count).

Uses cardinal cost 1.0 and diagonal cost sqrt(2) from parameters.
"""
import heapq
import math

from parameters import CARDINAL_COST, DIAGONAL_COST, NO_SOLUTION_SENTINEL

_OFFSETS: list[tuple[int, int, float]] = [
    (-1, 0, CARDINAL_COST),
    (1, 0, CARDINAL_COST),
    (0, -1, CARDINAL_COST),
    (0, 1, CARDINAL_COST),
    (-1, -1, DIAGONAL_COST),
    (-1, 1, DIAGONAL_COST),
    (1, -1, DIAGONAL_COST),
    (1, 1, DIAGONAL_COST),
]


def count_expanding_search_grid(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> tuple[float, int]:
    """Run Dijkstra on the 8-connected grid and return (path_cost, expanded_count).

    Uses cardinal cost 1.0 and diagonal cost sqrt(2). Returns NO_SOLUTION_SENTINEL
    as path_cost when the goal is unreachable.
    """
    rows: int = len(grid)
    cols: int = len(grid[0]) if rows > 0 else 0

    if start == goal:
        return (0.0, 1)

    dist: dict[tuple[int, int], float] = {start: 0.0}
    visited: set[tuple[int, int]] = set()
    pq: list[tuple[float, int, int]] = [(0.0, start[0], start[1])]
    expanded: int = 0

    while pq:
        cost, r, c = heapq.heappop(pq)
        node = (r, c)
        if node in visited:
            continue
        visited.add(node)
        expanded += 1
        if node == goal:
            return (cost, expanded)
        for dr, dc, step_cost in _OFFSETS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                neighbour = (nr, nc)
                if neighbour not in visited:
                    new_cost = cost + step_cost
                    if new_cost < dist.get(neighbour, math.inf):
                        dist[neighbour] = new_cost
                        heapq.heappush(pq, (new_cost, nr, nc))

    return (NO_SOLUTION_SENTINEL, expanded)
