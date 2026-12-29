import heapq
import math
import random
import config

def generate_obstacle_grid(size: int=config.GRID_SIZE, density: float=config.OBSTACLE_DENSITY, seed: int=config.SEED) -> list[list[int]]:
    """A seeded size x size grid: 1 is an obstacle, 0 a free cell; the top row and the right column stay free."""
    rng = random.Random(seed)
    grid: list[list[int]] = [[0] * size for _ in range(size)]
    for r in range(size):
        for c in range(size):
            if r == 0 or c == size - 1:
                continue
            if rng.random() < density:
                grid[r][c] = 1
    return grid

def search_grid(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> tuple[float, int]:
    """Dijkstra search on the 8-connected grid (straight step 1, diagonal sqrt(2)): (path cost, expanded nodes),
    or (inf, expanded nodes) when the goal is unreachable."""
    _SQRT2: float = math.sqrt(2.0)
    n = len(grid)
    pq: list[tuple[float, tuple[int, int]]] = [(0.0, start)]
    dist: dict[tuple[int, int], float] = {start: 0.0}
    visited: set[tuple[int, int]] = set()
    expanded = 0
    neighbors = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0), (-1, -1, _SQRT2), (-1, 1, _SQRT2), (1, -1, _SQRT2), (1, 1, _SQRT2)]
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
                nxt, nxt_d = ((nr, nc), d + cost)
                if nxt not in dist or nxt_d < dist[nxt]:
                    dist[nxt] = nxt_d
                    heapq.heappush(pq, (nxt_d, nxt))
    return (float('inf'), expanded)
