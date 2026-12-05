"""Implements a weighted A* search algorithm using the octile distance heuristic for pathfinding on 8-connected spatial grids."""
import heapq
import math

SQUARED_ROOT_2: float = math.sqrt(2)
OCTILE_COEFF: float = math.sqrt(2) - 1.0


def weighted_octile_astar(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int], weight: float = 1.0) -> tuple[float, int]:
    """Performs a weighted A* search on an 8-connected grid. Returns a tuple (path_cost, expanded_nodes). path_cost is a float representing the cost of the found path (straight step 1, diagonal step sqrt(2)), or infinity if the goal is unreachable. expanded_nodes is an int counting the number of nodes popped from the priority queue and processed. The heuristic is the octile distance scaled by the weight parameter. If the start equals the goal, returns (0.0, 0). Obstacles (1) are impassable; start and goal are assumed to be free cells (0) and in bounds."""
    if start == goal:
        return (0.0, 0)

    rows = len(grid)
    cols = len(grid[0])

    def _octile_distance(r1: int, c1: int, r2: int, c2: int) -> float:
        dx = abs(r1 - r2)
        dy = abs(c1 - c2)
        return max(dx, dy) + OCTILE_COEFF * min(dx, dy)

    counter = 0
    open_heap: list[tuple[float, int, int, int]] = []

    g_score: dict[tuple[int, int], float] = {start: 0.0}
    f_score: dict[tuple[int, int], float] = {start: weight * _octile_distance(start[0], start[1], goal[0], goal[1])}
    heapq.heappush(open_heap, (f_score[start], counter, start[0], start[1]))

    closed: set[tuple[int, int]] = set()
    expanded_nodes = 0

    directions: list[tuple[int, int, float]] = [
        (0, 1, 1.0), (0, -1, 1.0),
        (1, 0, 1.0), (-1, 0, 1.0),
        (1, 1, SQUARED_ROOT_2), (1, -1, SQUARED_ROOT_2),
        (-1, 1, SQUARED_ROOT_2), (-1, -1, SQUARED_ROOT_2)
    ]

    while open_heap:
        current_f, _, cr, cc = heapq.heappop(open_heap)
        current = (cr, cc)

        if current in closed:
            continue

        closed.add(current)
        expanded_nodes += 1

        if current == goal:
            return (g_score[current], expanded_nodes)

        for dr, dc, cost in directions:
            nr, nc = cr + dr, cc + dc
            neighbor = (nr, nc)

            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0 and neighbor not in closed:
                tentative_g = g_score[current] + cost

                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    f_score[neighbor] = tentative_g + weight * _octile_distance(nr, nc, goal[0], goal[1])
                    counter += 1
                    heapq.heappush(open_heap, (f_score[neighbor], counter, nr, nc))

    return (math.inf, expanded_nodes)
