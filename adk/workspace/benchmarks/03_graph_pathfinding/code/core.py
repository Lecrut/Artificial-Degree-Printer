"""Provides the seeded grid generator and the baseline Dijkstra search on the 8-connected grid."""
import heapq
import math
import random
import config

DIAGONAL_COST: float = math.sqrt(2)

def generate_obstacle_grid(
    size: int = config.GRID_SIZE,
    density: float = config.OBSTACLE_DENSITY,
    seed: int = config.SEED
) -> list[list[int]]:
    """Returns a size x size grid as a list of lists of integers, where 1 represents an obstacle and 0 represents a free cell. The grid is generated deterministically using the provided seed. The start cell (0, 0) and the goal cell (size-1, size-1) are guaranteed to be free."""
    rng = random.Random(seed)
    grid = [[1 if rng.random() < density else 0 for _ in range(size)] for _ in range(size)]
    grid[0][0] = 0
    grid[size - 1][size - 1] = 0
    return grid


def search_grid(
    grid: list[list[int]],
    start: tuple[int, int],
    goal: tuple[int, int]
) -> tuple[float, int]:
    """Performs a Dijkstra search on an 8-connected grid where a straight step has a cost of 1.0 and a diagonal step has a cost of DIAGONAL_COST (sqrt(2)). Returns a tuple (path_cost, expanded_nodes). If a path exists, path_cost is the total cost of the shortest path and expanded_nodes is the number of nodes popped from the priority queue during the search. If no path exists, returns (inf, expanded_nodes)."""
    n = len(grid)
    pq: list[tuple[float, int, tuple[int, int]]] = [(0.0, 0, start)]
    dist: dict[tuple[int, int], float] = {start: 0.0}
    visited: set[tuple[int, int]] = set()
    expanded = 0
    counter = 0
    
    neighbors = [
        (-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
        (-1, -1, DIAGONAL_COST), (-1, 1, DIAGONAL_COST),
        (1, -1, DIAGONAL_COST), (1, 1, DIAGONAL_COST),
    ]
    
    while pq:
        d, _, curr = heapq.heappop(pq)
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
                new_dist = d + cost
                if nxt not in dist or new_dist < dist[nxt]:
                    dist[nxt] = new_dist
                    heapq.heappush(pq, (new_dist, counter, nxt))
                    counter += 1
    
    return float("inf"), expanded
