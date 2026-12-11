"""Generates seeded obstacle grids and runs Dijkstra search on an 8-connected grid, serving as the baseline pathfinding method."""
from config import GRID_SIZES, OBSTACLE_DENSITY, SEED
import heapq
import math
import random
_STRAIGHT_COST: float = 1.0
_DIAGONAL_COST: float = math.sqrt(2)

def generate_obstacle_grid(size: int, density: float=OBSTACLE_DENSITY, seed: int=SEED) -> list[list[int]]:
    """Returns a size x size grid where 0 is free and 1 is an obstacle, seeded for determinism.

    The start cell (0, 0) and the goal cell (size - 1, size - 1) are always free.
    """
    rng = random.Random(seed)
    grid: list[list[int]] = [[1 if rng.random() < density else 0 for _ in range(size)] for _ in range(size)]
    grid[0][0] = 0
    grid[size - 1][size - 1] = 0
    return grid

def search_grid(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> tuple[float, int]:
    """Runs Dijkstra's algorithm on an 8-connected grid.

    Returns (cost, expansions) where cost is the shortest path cost or math.inf
    if unreachable, and expansions is the count of nodes expanded.
    """
    n = len(grid)
    sr, sc = start
    gr, gc = goal
    if grid[sr][sc] == 1 or grid[gr][gc] == 1:
        return (float('inf'), 0)
    if start == goal:
        return (0.0, 1)
    pq: list[tuple[float, tuple[int, int]]] = [(0.0, start)]
    dist: dict[tuple[int, int], float] = {start: 0.0}
    visited: set[tuple[int, int]] = set()
    expanded = 0
    neighbors: list[tuple[int, int, float]] = [(-1, 0, _STRAIGHT_COST), (1, 0, _STRAIGHT_COST), (0, -1, _STRAIGHT_COST), (0, 1, _STRAIGHT_COST), (-1, -1, _DIAGONAL_COST), (-1, 1, _DIAGONAL_COST), (1, -1, _DIAGONAL_COST), (1, 1, _DIAGONAL_COST)]
    while pq:
        d, curr = heapq.heappop(pq)
        if curr in visited:
            continue
        visited.add(curr)
        expanded += 1
        if curr == goal:
            return (d, expanded)
        cr, cc = curr
        for dr, dc, cost in neighbors:
            nr, nc = (cr + dr, cc + dc)
            if 0 <= nr < n and 0 <= nc < n and (grid[nr][nc] == 0):
                nxt = (nr, nc)
                nxt_d = d + cost
                if nxt not in dist or nxt_d < dist[nxt]:
                    dist[nxt] = nxt_d
                    heapq.heappush(pq, (nxt_d, nxt))
    return (float('inf'), expanded)

def shortest_path_cost(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> float:
    """Returns the optimal path cost from start to goal using Dijkstra's algorithm.

    Delegates to search_grid and returns only the cost component.
    Returns math.inf if the goal is unreachable.
    """
    cost, _ = search_grid(grid, start, goal)
    return cost
