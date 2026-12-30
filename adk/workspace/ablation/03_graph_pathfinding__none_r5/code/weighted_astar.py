"""Implementation of the Weighted A* pathfinding algorithm using f(n) = g(n) + w·h_octile(n) priority on 8-connected grids with unit cardinal and √2 diagonal move costs."""
import heapq
from parameters import OCTILE_SQRT2
from heuristic import octile_distance


def weighted_astar(grid: tuple[tuple[int, ...], ...], start: tuple[int, int], goal: tuple[int, int], weight: float) -> tuple[list[tuple[int, int]], float, int]:
    """Run the Weighted A* algorithm on an 8-connected obstacle grid and return (path, cost, expansions).

    The grid is a 2-D tuple of ints where 0 denotes a free cell and any non-zero value
    denotes an obstacle. grid[row][col] gives the cell value. Movement is in 8 directions:
    cardinal steps cost 1.0 and diagonal steps cost OCTILE_SQRT2 (√2, imported from parameters).
    A diagonal move is allowed only if both orthogonally adjacent cells between the current
    and the neighbour cell are free (no corner-cutting rule).

    The priority of each node is f(n) = g(n) + weight * octile_distance(n, goal), where
    g(n) is the best cost from start to n found so far. The weight parameter must be > 0;
    if weight <= 0, the function raises ValueError. weight=1.0 yields standard A* (optimal);
    weight > 1.0 yields suboptimal but potentially faster search; 0 < weight < 1.0 yields
    potentially optimal but potentially slower search.

    The function expands nodes from a min-heap ordered by f-value. 'expansions' counts every
    node popped from the open set and processed (its neighbours are generated).

    Returns a 3-tuple:
      (1) path: list of (row, col) positions from start to goal inclusive, or an empty
          list [] if no path exists;
      (2) cost: the cumulative movement cost (using true step costs: 1.0 for cardinal,
          OCTILE_SQRT2 for diagonal, not weighted f-values) of the returned path as a float,
          or float('inf') if path is an empty list;
      (3) expansions: total number of nodes expanded during the search as an int.

    Edge cases:
      - If start equals goal, returns ([start], 0.0, 1).
      - If start or goal is outside the grid bounds, raises ValueError.
      - If start or goal is on an obstacle cell, raises ValueError.
      - If weight <= 0, raises ValueError.
      - If no path exists, returns ([], float('inf'), <number of nodes expanded>).

    The function is deterministic: given the same grid, start, goal, and weight, it always
    produces the same result.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    if not (0 <= start[0] < rows and 0 <= start[1] < cols):
        raise ValueError("Start position is outside the grid.")
    if not (0 <= goal[0] < rows and 0 <= goal[1] < cols):
        raise ValueError("Goal position is outside the grid.")
    if grid[start[0]][start[1]] != 0:
        raise ValueError("Start position is on an obstacle.")
    if grid[goal[0]][goal[1]] != 0:
        raise ValueError("Goal position is on an obstacle.")
    if weight <= 0:
        raise ValueError("Weight must be > 0.")

    if start == goal:
        return [start], 0.0, 1

    _CARDINAL: list[tuple[int, int, float]] = [
        (-1, 0, 1.0), (1, 0, 1.0),
        (0, -1, 1.0), (0, 1, 1.0),
        (-1, -1, OCTILE_SQRT2), (-1, 1, OCTILE_SQRT2),
        (1, -1, OCTILE_SQRT2), (1, 1, OCTILE_SQRT2),
    ]

    g_score: dict[tuple[int, int], float] = {start: 0.0}
    came_from: dict[tuple[int, int], tuple[int, int]] = {}
    closed: set[tuple[int, int]] = set()
    counter = 0
    open_set: list[tuple[float, float, int, tuple[int, int]]] = [
        (weight * octile_distance(start, goal), 0.0, counter, start)
    ]
    expansions = 0

    while open_set:
        f, g, _, current = heapq.heappop(open_set)

        if current in closed:
            continue

        expansions += 1

        if current == goal:
            path: list[tuple[int, int]] = []
            node = current
            while node != start:
                path.append(node)
                node = came_from[node]
            path.append(start)
            path.reverse()
            actual_cost = g_score[goal]
            return path, actual_cost, expansions

        closed.add(current)
        cr, cc = current

        for dr, dc, move_cost in _CARDINAL:
            nr, nc = cr + dr, cc + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if grid[nr][nc] != 0:
                continue
            if dr != 0 and dc != 0:
                if grid[cr + dr][cc] != 0 or grid[cr][cc + dc] != 0:
                    continue
            neighbor = (nr, nc)
            if neighbor in closed:
                continue
            tentative_g = g + move_cost
            if tentative_g < g_score.get(neighbor, float('inf')):
                g_score[neighbor] = tentative_g
                came_from[neighbor] = current
                counter += 1
                h = octile_distance(neighbor, goal)
                heapq.heappush(open_set, (tentative_g + weight * h, tentative_g, counter, neighbor))

    return [], float('inf'), expansions
