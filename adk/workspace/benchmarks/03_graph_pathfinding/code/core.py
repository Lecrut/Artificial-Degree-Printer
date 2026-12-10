"""Existing module providing the seeded obstacle grid generator and the baseline Dijkstra search on 8-connected grids with straight-step cost 1 and diagonal cost sqrt(2), now returning path cost, expanded-node count and the reconstructed optimal path."""
import heapq
import math
import random
import config
FREE: int = 0
OBSTACLE: int = 1
_DIAGONAL_COST: float = math.sqrt(2)
_STRAIGHT_COST: float = 1.0
_8_NEIGHBOR_OFFSETS: tuple[tuple[int, int], ...] = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))

def generate_obstacle_grid(size: int=config.DEFAULT_GRID_SIZE, density: float=config.DEFAULT_OBSTACLE_DENSITY, seed: int=config.SEED) -> list[list[int]]:
    """Returns a size x size 2D grid where each cell is OBSTACLE (1) or FREE (0).

    The top row (row 0) and the rightmost column (column index size-1) are
    always FREE to guarantee at least one viable path along the border.
    The RNG is seeded with *seed* for reproducibility.
    Returns [] if size <= 0, all-FREE if density <= 0.0,
    all-OBSTACLE (except top row and rightmost column) if density >= 1.0.
    """
    if size <= 0:
        return []
    if density >= 1.0:
        grid: list[list[int]] = [[OBSTACLE] * size for _ in range(size)]
    elif density <= 0.0:
        grid = [[FREE] * size for _ in range(size)]
    else:
        rng = random.Random(seed)
        grid = [[OBSTACLE if rng.random() < density else FREE for _ in range(size)] for _ in range(size)]
    for i in range(size):
        grid[0][i] = FREE
        grid[i][size - 1] = FREE
    return grid

def search_grid(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> tuple[float, int, list[tuple[int, int]]]:
    """Baseline Dijkstra search on the 8-connected grid.

    Straight steps cost 1.0 and diagonal steps cost sqrt(2).
    Returns (path_cost, nodes_expanded, path). If the goal is
    unreachable, returns (math.inf, nodes_expanded_so_far, []).
    """
    if start == goal:
        return (0.0, 1, [start])
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    neighbors: list[tuple[int, int, float]] = [(dr, dc, _DIAGONAL_COST if dr != 0 and dc != 0 else _STRAIGHT_COST) for dr, dc in _8_NEIGHBOR_OFFSETS]
    pq: list[tuple[float, tuple[int, int]]] = [(0.0, start)]
    dist: dict[tuple[int, int], float] = {start: 0.0}
    prev: dict[tuple[int, int], tuple[int, int]] = {}
    visited: set[tuple[int, int]] = set()
    expanded = 0
    while pq:
        d, curr = heapq.heappop(pq)
        if curr in visited:
            continue
        visited.add(curr)
        expanded += 1
        if curr == goal:
            path: list[tuple[int, int]] = []
            node: tuple[int, int] = curr
            while node != start:
                path.append(node)
                node = prev[node]
            path.append(start)
            path.reverse()
            return (d, expanded, path)
        cr, cc = curr
        for dr, dc, cost in neighbors:
            nr, nc = (cr + dr, cc + dc)
            if 0 <= nr < rows and 0 <= nc < cols and (grid[nr][nc] == FREE):
                nxt: tuple[int, int] = (nr, nc)
                nxt_d = d + cost
                if nxt not in dist or nxt_d < dist[nxt]:
                    dist[nxt] = nxt_d
                    prev[nxt] = curr
                    heapq.heappush(pq, (nxt_d, nxt))
    return (math.inf, expanded, [])
