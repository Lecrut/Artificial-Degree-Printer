"""Implements the weighted A* algorithm with octile distance heuristic on 8-connected grids where node priority is f(n) = g(n) + epsilon * h_octile(n)."""
import heapq
import math

_NEIGHBOR_OFFSETS: tuple[tuple[int, int], ...] = ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))
_STRAIGHT_COST: float = 1.0
_DIAGONAL_COST: float = 1.4142135623730951
_INF: float = 1e+18
_OBSTACLE: int = 1

def octile_heuristic(node: tuple[int, int], goal: tuple[int, int]) -> float:
    """Returns the octile distance heuristic estimate (float >= 0) between two nodes on an 8-connected grid. Octile distance is defined as max(dx, dy) + (sqrt(2) - 1) * min(dx, dy) where dx = abs(node[0] - goal[0]) and dy = abs(node[1] - goal[1]). Returns 0.0 when node equals goal. The function is admissible and consistent for 8-connected grid movement costs (straight = 1, diagonal = sqrt(2))."""
    dx: float = abs(node[0] - goal[0])
    dy: float = abs(node[1] - goal[1])
    return max(dx, dy) + (_DIAGONAL_COST - _STRAIGHT_COST) * min(dx, dy)

def weighted_astar_search(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int], epsilon: float) -> tuple[float, int]:
    """Runs the weighted A* search on the given 8-connected grid and returns a tuple (path_cost, expansions). path_cost is the float cost of the found path from start to goal using straight cost 1.0 and diagonal cost sqrt(2); expansions is the integer count of nodes popped from the priority queue (expanded). Priority is f(n) = g(n) + epsilon * h_octile(n) where g(n) is the cost so far and h_octile is the octile distance to goal. If epsilon == 1.0 the heuristic is admissible and the returned path is optimal. For epsilon > 1.0 the path may be suboptimal but fewer nodes are typically expanded. If no path exists (start or goal is blocked, or goal is unreachable from start), returns (inf, expansions_count) where inf is float('inf'). The grid uses 0 for free cells and 1 for obstacles. Coordinates are (row, col) with row in [0, len(grid)-1] and col in [0, len(grid[0])-1]. Movement is to 8-connected neighbors; diagonal moves are only allowed if both adjacent straight cells are free (no corner cutting). Two calls with identical arguments produce identical results (deterministic)."""
    rows: int = len(grid)
    cols: int = len(grid[0]) if rows > 0 else 0
    if grid[start[0]][start[1]] == _OBSTACLE or grid[goal[0]][goal[1]] == _OBSTACLE:
        return (math.inf, 0)
    g_score: dict[tuple[int, int], float] = {start: 0.0}
    closed_set: set[tuple[int, int]] = set()
    counter: int = 0
    open_heap: list[tuple[float, int, int, int]] = [(epsilon * octile_heuristic(start, goal), counter, start[0], start[1])]
    expansions: int = 0
    while open_heap:
        _, _, curr_r, curr_c = heapq.heappop(open_heap)
        curr: tuple[int, int] = (curr_r, curr_c)
        if curr in closed_set:
            continue
        if curr == goal:
            return (g_score[curr], expansions)
        closed_set.add(curr)
        expansions += 1
        curr_g: float = g_score[curr]
        for dr, dc in _NEIGHBOR_OFFSETS:
            nr: int = curr_r + dr
            nc: int = curr_c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if grid[nr][nc] == _OBSTACLE:
                continue
            neighbor: tuple[int, int] = (nr, nc)
            if neighbor in closed_set:
                continue
            is_diagonal: bool = dr != 0 and dc != 0
            if is_diagonal:
                if grid[curr_r + dr][curr_c] == _OBSTACLE or grid[curr_r][curr_c + dc] == _OBSTACLE:
                    continue
            move_cost: float = _DIAGONAL_COST if is_diagonal else _STRAIGHT_COST
            tentative_g: float = curr_g + move_cost
            if tentative_g < g_score.get(neighbor, _INF):
                g_score[neighbor] = tentative_g
                f_score: float = tentative_g + epsilon * octile_heuristic(neighbor, goal)
                counter += 1
                heapq.heappush(open_heap, (f_score, counter, nr, nc))
    return (math.inf, expansions)
