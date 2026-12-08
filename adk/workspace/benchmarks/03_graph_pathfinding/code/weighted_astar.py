"""Implements the weighted A* pathfinding algorithm with an octile distance heuristic for 8-connected spatial grids."""
import math
import heapq
from config import COST_STRAIGHT, COST_DIAGONAL
COST_STRAIGHT: float = 1.0
COST_DIAGONAL: float = math.sqrt(2.0)

def octile_distance(start: tuple[int, int], goal: tuple[int, int]) -> float:
    """Returns the octile distance between start and goal on an 8-connected grid.

    Calculated as max(dr, dc) + (COST_DIAGONAL - COST_STRAIGHT) * min(dr, dc).
    Takes start and goal as tuples of (row, col) indices.
    Returns a non-negative float.
    """
    dr: int = abs(start[0] - goal[0])
    dc: int = abs(start[1] - goal[1])
    min_dc: int = min(dr, dc)
    max_dc: int = max(dr, dc)
    return float(max_dc + (COST_DIAGONAL - COST_STRAIGHT) * min_dc)

def weighted_astar_search(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int], weight: float=1.0) -> tuple[float, int, bool]:
    """Finds a path from start to goal on an 8-connected grid using the weighted A* algorithm.

    The grid is a 2D list where 1 denotes an obstacle and 0 denotes a free cell.
    The heuristic is the octile distance multiplied by weight.
    Returns a tuple (path_cost, expansions, found): path_cost is the total cost of the found path (float, infinity if no path exists), expansions is the number of nodes popped from the priority queue (int), and found indicates whether a path was successfully found (bool).
    """
    rows: int = len(grid)
    if rows == 0:
        return (float('inf'), 0, False)
    cols: int = len(grid[0])
    if cols == 0:
        return (float('inf'), 0, False)

    def _in_bounds(r: int, c: int) -> bool:
        return 0 <= r < rows and 0 <= c < cols
    if not _in_bounds(start[0], start[1]) or not _in_bounds(goal[0], goal[1]):
        return (float('inf'), 0, False)
    if grid[start[0]][start[1]] == 1 or grid[goal[0]][goal[1]] == 1:
        return (float('inf'), 0, False)
    if start == goal:
        return (0.0, 1, True)
    open_heap: list[tuple[float, int, tuple[int, int]]] = []
    counter: int = 0
    g_score: dict[tuple[int, int], float] = {start: 0.0}
    f_score: dict[tuple[int, int], float] = {start: weight * octile_distance(start, goal)}
    heapq.heappush(open_heap, (f_score[start], counter, start))
    counter += 1
    closed_set: set[tuple[int, int]] = set()
    expansions: int = 0
    neighbors: list[tuple[int, int, float]] = [(-1, -1, COST_DIAGONAL), (-1, 0, COST_STRAIGHT), (-1, 1, COST_DIAGONAL), (0, -1, COST_STRAIGHT), (0, 1, COST_STRAIGHT), (1, -1, COST_DIAGONAL), (1, 0, COST_STRAIGHT), (1, 1, COST_DIAGONAL)]
    while open_heap:
        _, _, current = heapq.heappop(open_heap)
        expansions += 1
        if current == goal:
            return (g_score[goal], expansions, True)
        if current in closed_set:
            continue
        closed_set.add(current)
        cr: int = current[0]
        cc: int = current[1]
        for dr, dc, move_cost in neighbors:
            nr: int = cr + dr
            nc: int = cc + dc
            if not _in_bounds(nr, nc):
                continue
            neighbor: tuple[int, int] = (nr, nc)
            if neighbor in closed_set:
                continue
            if grid[nr][nc] == 1:
                continue
            tentative_g: float = g_score[current] + move_cost
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + weight * octile_distance(neighbor, goal)
                heapq.heappush(open_heap, (f_score[neighbor], counter, neighbor))
                counter += 1
    return (float('inf'), expansions, False)
