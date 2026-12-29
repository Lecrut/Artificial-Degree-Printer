"""Implement Weighted A* with octile distance heuristic on an 8-connected grid, returning path cost and expanded node count."""
import math
import heapq
from parameters import CARDINAL_COST, DIAGONAL_COST
_NEIGHBOUR_OFFSETS: list[tuple[int, int]] = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]

def octile_distance(x1: int, y1: int, x2: int, y2: int) -> float:
    """Return the octile distance between two grid points (x1, y1) and (x2, y2)."""
    dx = abs(x1 - x2)
    dy = abs(y1 - y2)
    return CARDINAL_COST * (dx + dy) + (DIAGONAL_COST - CARDINAL_COST) * min(dx, dy)

def weighted_astar(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int], weight: float) -> tuple[list[tuple[int, int]], int]:
    """Run Weighted A* on an 8-connected grid using the octile distance heuristic scaled by weight (f = g + weight * h_octile). The grid is a 2-D list of lists where 0 means passable and 1 means obstacle. start and goal are (row, col) tuples identifying the source and target cells. weight is a float >= 1.0; weight == 1.0 yields standard A* (optimal), weight > 1.0 biases toward fewer expansions at the cost of suboptimal path. Returns a tuple (path, expansions) where path is an ordered list of (row, col) tuples from start to goal inclusive, and expansions is the number of nodes popped from the priority queue (expanded) during the search. If no path exists, returns ([], 0) — an empty list with zero expansions. The grid is not mutated. Two calls with identical inputs return the same result (the algorithm is deterministic)."""
    rows: int = len(grid)
    cols: int = len(grid[0]) if rows > 0 else 0
    if grid[start[0]][start[1]] != 0 or grid[goal[0]][goal[1]] != 0:
        return ([], 0)
    if start == goal:
        return ([start], 0)
    g_score: dict[tuple[int, int], float] = {start: 0.0}
    came_from: dict[tuple[int, int], tuple[int, int]] = {}
    counter: int = 0
    h_start: float = octile_distance(start[0], start[1], goal[0], goal[1])
    open_set: list[tuple[float, int, int, int]] = [(weight * h_start, 0, start[0], start[1])]
    closed: set[tuple[int, int]] = set()
    expansions: int = 0
    while open_set:
        _f: float
        _cnt: int
        r: int
        c: int
        _f, _cnt, r, c = heapq.heappop(open_set)
        current: tuple[int, int] = (r, c)
        if current in closed:
            continue
        closed.add(current)
        expansions += 1
        if current == goal:
            path: list[tuple[int, int]] = []
            node: tuple[int, int] = goal
            while node != start:
                path.append(node)
                node = came_from[node]
            path.append(start)
            path.reverse()
            return (path, expansions)
        for dr, dc in _NEIGHBOUR_OFFSETS:
            nr: int = r + dr
            nc: int = c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if grid[nr][nc] != 0:
                continue
            neighbour: tuple[int, int] = (nr, nc)
            if neighbour in closed:
                continue
            move_cost: float = DIAGONAL_COST if dr != 0 and dc != 0 else CARDINAL_COST
            tentative_g: float = g_score[current] + move_cost
            if tentative_g < g_score.get(neighbour, math.inf):
                came_from[neighbour] = current
                g_score[neighbour] = tentative_g
                h: float = octile_distance(nr, nc, goal[0], goal[1])
                counter += 1
                heapq.heappush(open_set, (tentative_g + weight * h, counter, nr, nc))
    return ([], 0)
