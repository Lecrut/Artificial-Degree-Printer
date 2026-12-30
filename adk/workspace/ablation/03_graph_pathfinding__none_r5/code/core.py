import heapq
import math
import random
import config

def generate_obstacle_grid(size: int=config.GRID_SIZE, density: float=config.OBSTACLE_DENSITY, seed: int=config.SEED) -> list[list[int]]:
    """A seeded size x size grid: 1 is an obstacle, 0 a free cell; the top row and the right column stay free."""
    rng = random.Random(seed)
    grid = [[1 if rng.random() < density else 0 for _ in range(size)] for _ in range(size)]
    for i in range(size):
        grid[0][i] = 0
        grid[i][size - 1] = 0
    return grid

def search_grid(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> tuple[list[tuple[int, int]], float, int]:
    """Dijkstra shortest-path search on an 8-connected grid returning (path, cost, expansions).

    Straight (cardinal) moves cost 1.0 and diagonal moves cost sqrt(2).
    Returns a 3-tuple:
      - path: list of (row, col) from start to goal inclusive, or [] if unreachable.
      - cost: total traversal cost (float), or math.inf if unreachable.
      - expansions: number of nodes expanded during the search.
    """
    n = len(grid)
    pq: list[tuple[float, tuple[int, int]]] = [(0.0, start)]
    dist: dict[tuple[int, int], float] = {start: 0.0}
    parent: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
    visited: set[tuple[int, int]] = set()
    expanded = 0
    neighbors = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0), (-1, -1, math.sqrt(2.0)), (-1, 1, math.sqrt(2.0)), (1, -1, math.sqrt(2.0)), (1, 1, math.sqrt(2.0))]
    while pq:
        d, curr = heapq.heappop(pq)
        if curr in visited:
            continue
        visited.add(curr)
        expanded += 1
        if curr == goal:
            path: list[tuple[int, int]] = []
            node: tuple[int, int] | None = goal
            while node is not None:
                path.append(node)
                node = parent[node]
            path.reverse()
            return (path, d, expanded)
        cr, cc = curr
        for dr, dc, cost in neighbors:
            nr, nc = (cr + dr, cc + dc)
            if 0 <= nr < n and 0 <= nc < n and (grid[nr][nc] == 0):
                nxt: tuple[int, int] = (nr, nc)
                nxt_d: float = d + cost
                if nxt not in dist or nxt_d < dist[nxt]:
                    dist[nxt] = nxt_d
                    parent[nxt] = curr
                    heapq.heappush(pq, (nxt_d, nxt))
    return ([], float('inf'), expanded)
