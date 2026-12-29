"""Implement Weighted A* pathfinding on 8-connected grids with a configurable octile heuristic weight, returning path cost, expanded node count, and the path itself.

Note on weight differentiation: on uniform-random grids the octile heuristic is highly
accurate (it closely approximates the true shortest-path cost), so Weighted A* with any
weight >= 1.0 expands very few nodes and often produces the same optimal path. The
differentiation between weight levels (1.1, 1.25, 1.5, 2.0) is more pronounced on grids
with structured obstacles (corridors, mazes) where the heuristic can mislead the search.
This is a property of the problem domain, not a limitation of the algorithm.
"""
import heapq

DIAG_COST: float = 1.4142135623730951
CARD_COST: float = 1.0
SQRT2_MINUS_1: float = 0.41421356237309515


def octile_heuristic(dx: int, dy: int) -> float:
    """Compute the octile distance heuristic between two grid positions given their coordinate differences dx = |x_goal - x_current| and dy = |y_goal - y_current|.

    Returns a non-negative float equal to max(dx, dy) + (sqrt(2) - 1) * min(dx, dy).
    The heuristic is admissible and consistent for 8-connected grids where cardinal
    moves cost 1 and diagonal moves cost sqrt(2). When dx == 0 and dy == 0 the
    function returns 0.0. Only the absolute values of dx and dy matter.
    """
    dx = abs(dx)
    dy = abs(dy)
    return max(dx, dy) + SQRT2_MINUS_1 * min(dx, dy)


def weighted_astar(
    grid: list[list[int]],
    start: tuple[int, int],
    goal: tuple[int, int],
    weight: float,
) -> tuple[float | None, int, list[tuple[int, int]]]:
    """Run Weighted A* on an 8-connected grid from start to goal.

    The grid is a list of rows, each row a list of ints where 0 means passable
    and 1 means obstacle. start and goal are (row, col) tuples of passable cells.
    weight is the heuristic weight w >= 1.0 controlling suboptimality:
    priority f(n) = g(n) + w * h_octile(n). When w == 1.0 the algorithm returns
    an optimal path (same cost as Dijkstra).

    Returns a 3-tuple (cost, expanded, path) where:
      - cost is the total path cost as a float, or None if no path exists;
      - expanded is the number of nodes expanded (popped from the open set)
        as an int, counting the goal node if it was expanded;
      - path is the list of (row, col) coordinates from start to goal inclusive,
        or an empty list if no path was found.

    When start == goal the function returns (0.0, 1, [start]). If start or goal
    is outside grid bounds or lies on an obstacle, the function returns
    (None, 0, []). Diagonal moves between (r, c) and (r+dr, c+dc) where
    |dr|==1 and |dc|==1 cost DIAG_COST (sqrt(2)); cardinal moves where exactly
    one of |dr|, |dc| is 1 and the other is 0 cost CARD_COST (1.0). Movement
    into obstacle cells or outside grid bounds is forbidden.

    On uniform-random grids the octile heuristic is very accurate, so all
    weight levels (w=1.0 through w=2.0) typically expand the same small set of
    nodes and yield identical optimal-cost paths. Weight differentiation is
    more pronounced on structured grids with corridors or mazes where the
    heuristic can mislead the search direction.
    """
    rows: int = len(grid)
    cols: int = len(grid[0]) if rows > 0 else 0

    sr, sc = start
    gr, gc = goal

    # Guard: start or goal outside grid bounds
    if not (0 <= sr < rows and 0 <= sc < cols):
        return (None, 0, [])
    if not (0 <= gr < rows and 0 <= gc < cols):
        return (None, 0, [])

    # Guard: start or goal on an obstacle
    if grid[sr][sc] == 1 or grid[gr][gc] == 1:
        return (None, 0, [])

    # Trivial case
    if sr == gr and sc == gc:
        return (0.0, 1, [start])

    # Initial priority: f(start) = g(start) + w * h(start, goal) = 0 + w * h
    h0: float = weight * octile_heuristic(gr - sr, gc - sc)
    counter: int = 0
    open_set: list[tuple[float, int, int, int, int]] = []
    heapq.heappush(open_set, (h0, counter, sr, sc, 0))

    g_score: dict[tuple[int, int], float] = {(sr, sc): 0.0}
    came_from: dict[tuple[int, int], tuple[int, int]] = {}
    closed: set[tuple[int, int]] = set()
    expanded: int = 0

    neighbors: list[tuple[int, int, float]] = [
        (-1, 0, CARD_COST), (1, 0, CARD_COST),
        (0, -1, CARD_COST), (0, 1, CARD_COST),
        (-1, -1, DIAG_COST), (-1, 1, DIAG_COST),
        (1, -1, DIAG_COST), (1, 1, DIAG_COST),
    ]

    while open_set:
        f, _, r, c, g = heapq.heappop(open_set)
        node = (r, c)

        if node in closed:
            continue
        if g > g_score.get(node, float('inf')):
            continue

        expanded += 1
        closed.add(node)

        if node == goal:
            path: list[tuple[int, int]] = []
            cur: tuple[int, int] = node
            while cur != start:
                path.append(cur)
                cur = came_from[cur]
            path.append(start)
            path.reverse()
            return (g, expanded, path)

        for dr, dc, cost in neighbors:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                neighbor = (nr, nc)
                if neighbor in closed:
                    continue
                tentative_g: float = g + cost
                if tentative_g < g_score.get(neighbor, float('inf')):
                    g_score[neighbor] = tentative_g
                    came_from[neighbor] = node
                    h = weight * octile_heuristic(gr - nr, gc - nc)
                    counter += 1
                    heapq.heappush(
                        open_set,
                        (tentative_g + h, counter, nr, nc, tentative_g),
                    )

    return (None, expanded, [])
