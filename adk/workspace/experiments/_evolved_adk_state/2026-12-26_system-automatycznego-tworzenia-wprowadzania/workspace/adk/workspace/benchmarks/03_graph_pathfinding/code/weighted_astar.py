"""Weighted A* search on an 8-directional grid with octile heuristic scaled by a given weight, returning path cost, expanded node count, and path."""
import heapq
import itertools
from grid import FREE, OBSTACLE, SQRT2, octile_distance
_MOVES: list[tuple[float, int, int]] = [(1.0, -1, 0), (1.0, 1, 0), (1.0, 0, -1), (1.0, 0, 1), (SQRT2, -1, -1), (SQRT2, -1, 1), (SQRT2, 1, -1), (SQRT2, 1, 1)]

def weighted_astar_search(grid: list, start: tuple, goal: tuple, weight: float) -> tuple:
    """Performs a weighted A* search on an 8-connected grid.

    The priority of each node is f(n) = g(n) + weight * octile_distance(n, goal).

    Args:
        grid: list of lists where each cell is FREE (0) or OBSTACLE (1).
        start: (row, col) starting position.
        goal: (row, col) target position.
        weight: inflation factor for the heuristic (weight >= 1.0).

    Returns:
        3-tuple (path_cost, expanded_nodes, path).
    """
    if not grid or len(grid) == 0 or len(grid[0]) == 0:
        return (float('inf'), 0, [])
    rows = len(grid)
    cols = len(grid[0])
    if not (0 <= start[0] < rows and 0 <= start[1] < cols):
        return (float('inf'), 0, [])
    if not (0 <= goal[0] < rows and 0 <= goal[1] < cols):
        return (float('inf'), 0, [])
    if grid[start[0]][start[1]] == OBSTACLE or grid[goal[0]][goal[1]] == OBSTACLE:
        return (float('inf'), 0, [])
    if start == goal:
        return (0.0, 1, [start])
    g_score: dict[tuple[int, int], float] = {start: 0.0}
    parent: dict[tuple[int, int], tuple[int, int]] = {}
    _counter: int = 0
    h_start = octile_distance(start[0], start[1], goal[0], goal[1])
    open_heap: list = [(weight * h_start, 0.0, _counter, start)]
    in_open: set[tuple[int, int]] = {start}
    closed: set[tuple[int, int]] = set()
    expanded_nodes: int = 0
    while open_heap:
        f_val, g_val, _, current = heapq.heappop(open_heap)
        in_open.discard(current)
        if current in closed:
            continue
        if current not in g_score or g_val > g_score[current]:
            continue
        closed.add(current)
        expanded_nodes += 1
        if current == goal:
            path: list[tuple[int, int]] = []
            node: tuple[int, int] = goal
            while node != start:
                path.append(node)
                node = parent[node]
            path.append(start)
            path.reverse()
            return (g_val, expanded_nodes, path)
        for move_cost, dr, dc in _MOVES:
            nr, nc = (current[0] + dr, current[1] + dc)
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if grid[nr][nc] == OBSTACLE:
                continue
            if dr != 0 and dc != 0:
                if grid[current[0] + dr][current[1]] == OBSTACLE:
                    continue
                if grid[current[0]][current[1] + dc] == OBSTACLE:
                    continue
            neighbor: tuple[int, int] = (nr, nc)
            if neighbor in closed:
                continue
            tentative_g: float = g_val + move_cost
            if tentative_g < g_score.get(neighbor, float('inf')):
                g_score[neighbor] = tentative_g
                parent[neighbor] = current
                h = octile_distance(nr, nc, goal[0], goal[1])
                f = tentative_g + weight * h
                _counter += 1
                heapq.heappush(open_heap, (f, tentative_g, _counter, neighbor))
                in_open.add(neighbor)
    return (float('inf'), expanded_nodes, [])
