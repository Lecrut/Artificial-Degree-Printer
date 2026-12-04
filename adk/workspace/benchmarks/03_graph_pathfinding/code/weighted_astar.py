"""Implements the weighted A* pathfinding algorithm on 8-connected grids using the weighted octile heuristic."""
import heapq
from heuristics import weighted_heuristic

EPS: float = 1e-09
ORTHOGONAL_COST: float = 1.0
DIAGONAL_COST: float = 2.0 ** 0.5


def weighted_astar(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int], weight: float) -> tuple[float, int]:
    """Finds a path from start to goal on an 8-connected grid using weighted A*.

    The grid uses 0 for free cells and 1 for obstacles. Movement costs are 1 for
    orthogonal steps and sqrt(2) for diagonal steps. The priority of a node is
    g(n) + weight * h(n), where g is the cost from start and h is the weighted
    octile distance to the goal. A diagonal move is allowed if and only if the
    target cell is free and both adjacent orthogonal cells along the path are free,
    preventing corner-cutting through obstacles. The search is deterministic.

    Returns a tuple (path_cost, expanded_nodes) where path_cost is a float
    representing the total cost of the found path (or infinity if the goal is
    unreachable) and expanded_nodes is an int count of nodes processed from the
    priority queue. If start equals goal, it returns (0.0, 1). If the goal is
    inside an obstacle or unreachable, it returns (float('inf'), n).
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0

    if not (0 <= start[0] < rows and 0 <= start[1] < cols):
        return (float("inf"), 0)
    if not (0 <= goal[0] < rows and 0 <= goal[1] < cols):
        return (float("inf"), 0)
    if grid[start[0]][start[1]] != 0:
        return (float("inf"), 0)
    if grid[goal[0]][goal[1]] != 0:
        return (float("inf"), 0)
    if start == goal:
        return (0.0, 1)

    DIRS_ORTHOGONAL: list[tuple[int, int]] = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    DIRS_DIAGONAL: list[tuple[int, int]] = [(-1, -1), (1, -1), (-1, 1), (1, 1)]

    counter: int = 0
    open_heap: list[tuple[float, int, tuple[int, int], float]] = []

    h_start = weighted_heuristic(start, goal, weight)
    heapq.heappush(open_heap, (h_start, counter, start, 0.0))

    g_scores: dict[tuple[int, int], float] = {start: 0.0}

    expanded: int = 0

    while open_heap:
        _, _, current, cost_to_current = heapq.heappop(open_heap)
        expanded += 1

        if current == goal:
            return (cost_to_current, expanded)

        cr, cc = current

        for dr, dc in DIRS_ORTHOGONAL:
            nr, nc = cr + dr, cc + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                new_cost = cost_to_current + ORTHOGONAL_COST
                if new_cost < g_scores.get((nr, nc), float("inf")):
                    g_scores[(nr, nc)] = new_cost
                    h_new = weighted_heuristic((nr, nc), goal, weight)
                    f_new = new_cost + h_new
                    counter += 1
                    heapq.heappush(open_heap, (f_new, counter, (nr, nc), new_cost))

        for dr, dc in DIRS_DIAGONAL:
            nr, nc = cr + dr, cc + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                r1, c1 = cr + dr, cc
                r2, c2 = cr, cc + dc
                if not (0 <= r1 < rows and 0 <= c1 < cols and grid[r1][c1] == 0):
                    continue
                if not (0 <= r2 < rows and 0 <= c2 < cols and grid[r2][c2] == 0):
                    continue
                new_cost = cost_to_current + DIAGONAL_COST
                if new_cost < g_scores.get((nr, nc), float("inf")):
                    g_scores[(nr, nc)] = new_cost
                    h_new = weighted_heuristic((nr, nc), goal, weight)
                    f_new = new_cost + h_new
                    counter += 1
                    heapq.heappush(open_heap, (f_new, counter, (nr, nc), new_cost))

    return (float("inf"), expanded)
