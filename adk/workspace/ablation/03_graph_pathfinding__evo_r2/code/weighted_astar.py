"""Implement weighted A* pathfinding on an 8-connected grid with configurable weight W and the octile distance heuristic, returning the expanded node count and the path cost."""
from heapq import heappush, heappop
import math

STRAIGHT_COST: int = 1
OBSTACLE_VALUE: int = 1


def octile_distance(a: tuple[int, int], b: tuple[int, int]) -> float:
    """Compute the octile distance between two grid coordinates a and b."""
    dr = abs(a[0] - b[0])
    dc = abs(a[1] - b[1])
    return float(max(dr, dc) + (math.sqrt(2) - 1) * min(dr, dc))


def weighted_astar(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int], weight: float) -> tuple[float, int]:
    """Run weighted A* search on an 8-connected grid from start to goal.

    Returns (path_cost, expanded_nodes). path_cost is float('inf') when unreachable.
    """
    if start == goal:
        return (0.0, 1)

    rows = len(grid)
    cols = len(grid[0])
    diag_cost = math.sqrt(2.0)

    visited: set[tuple[int, int]] = set()
    best_g: dict[tuple[int, int], float] = {start: 0.0}
    counter: int = 0
    h_start: float = octile_distance(start, goal)
    pq: list[tuple[float, int, int, int]] = [(h_start, counter, start[0], start[1])]
    expanded_nodes: int = 0

    dirs: list[tuple[int, int]] = [
        (-1, 0), (1, 0), (0, -1), (0, 1),
        (-1, -1), (-1, 1), (1, -1), (1, 1),
    ]

    while pq:
        _f, _cnt, cr, cc = heappop(pq)
        current: tuple[int, int] = (cr, cc)

        if current in visited:
            continue

        visited.add(current)
        expanded_nodes += 1

        g_cur: float = best_g[current]

        if current == goal:
            return (g_cur, expanded_nodes)

        for dr, dc in dirs:
            nr: int = cr + dr
            nc: int = cc + dc

            if nr < 0 or nr >= rows or nc < 0 or nc >= cols:
                continue
            if grid[nr][nc] == OBSTACLE_VALUE:
                continue

            neighbor: tuple[int, int] = (nr, nc)
            if neighbor in visited:
                continue

            step_cost: float = diag_cost if (dr != 0 and dc != 0) else float(STRAIGHT_COST)
            new_g: float = g_cur + step_cost

            if new_g < best_g.get(neighbor, float('inf')):
                best_g[neighbor] = new_g
                h_n: float = octile_distance(neighbor, goal)
                f_n: float = new_g + weight * h_n
                counter += 1
                heappush(pq, (f_n, counter, nr, nc))

    return (float('inf'), expanded_nodes)
