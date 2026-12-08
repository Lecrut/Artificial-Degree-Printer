"""Provides a seeded 8-connected grid generator and a baseline Dijkstra search algorithm for pathfinding on spatial grids."""

import heapq
import math
import random

import config

COST_STRAIGHT: float = 1.0
COST_DIAGONAL: float = math.sqrt(2.0)


def generate_obstacle_grid(
    size: int = config.GRID_SIZE, density: float = config.OBSTACLE_DENSITY, seed: int = config.SEED
) -> list[list[int]]:
    """Generates a size x size grid of integers where 1 is an obstacle and 0 is a free cell.
    
    The top row (row 0) and the rightmost column (column size-1) are always free to guarantee
    a path exists between the top-left (0, 0) and bottom-right (size-1, size-1) corners.
    
    Returns a deterministic grid for the same seed.
    """
    rng = random.Random(seed)
    grid = [[1 if rng.random() < density else 0 for _ in range(size)] for _ in range(size)]
    for i in range(size):
        grid[0][i] = 0
        grid[i][size - 1] = 0
    return grid


def search_grid(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> tuple[float, int]:
    """Runs Dijkstra's algorithm on the 8-connected grid to find the optimal path from start to goal.
    
    Straight moves cost COST_STRAIGHT and diagonal moves cost COST_DIAGONAL. Returns a tuple of
    (path_cost, nodes_expanded), where path_cost is a float (or float('inf') if the goal is
    unreachable) and nodes_expanded is the number of nodes processed. If start or goal are
    obstacles, returns (inf, 0).
    """
    n = len(grid)
    if start[0] < 0 or start[0] >= n or start[1] < 0 or start[1] >= n or grid[start[0]][start[1]] == 1:
        return float("inf"), 0
    if goal[0] < 0 or goal[0] >= n or goal[1] < 0 or goal[1] >= n or grid[goal[0]][goal[1]] == 1:
        return float("inf"), 0

    pq: list[tuple[float, tuple[int, int]]] = [(0.0, start)]
    dist: dict[tuple[int, int], float] = {start: 0.0}
    visited: set[tuple[int, int]] = set()
    expanded = 0
    neighbors = [
        (-1, 0, COST_STRAIGHT),
        (1, 0, COST_STRAIGHT),
        (0, -1, COST_STRAIGHT),
        (0, 1, COST_STRAIGHT),
        (-1, -1, COST_DIAGONAL),
        (-1, 1, COST_DIAGONAL),
        (1, -1, COST_DIAGONAL),
        (1, 1, COST_DIAGONAL),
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
                nxt = (nr, nc)
                nxt_d = d + cost
                if nxt not in dist or nxt_d < dist[nxt]:
                    dist[nxt] = nxt_d
                    heapq.heappush(pq, (nxt_d, nxt))
    
    return float("inf"), expanded
