"""Implement Weighted A* pathfinding on an 8-connected grid with configurable weight W and octile distance heuristic, returning the reconstructed path, its cost, and the number of expanded nodes."""
import heapq
import math
import octile_heuristic
from grid_utils import validate_path
DIAG_COST: float = math.sqrt(2)
STRAIGHT_COST: float = 1.0
NEIGHBOR_OFFSETS: tuple[tuple[int, int], ...] = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))

def weighted_astar(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int], weight: float) -> tuple[list[tuple[int, int]] | None, float, int]:
    """Run Weighted A* on the 8-connected grid and return (path, cost, expansions).

    Args:
        grid: 2D grid where 0 is free and 1 is blocked.
        start: Starting cell (row, col).
        goal: Goal cell (row, col).
        weight: Heuristic weight W (1.0 gives standard A*)."""
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0

    # Validate start and goal are within bounds and free
    if not (0 <= start[0] < rows and 0 <= start[1] < cols) or grid[start[0]][start[1]] == 1:
        return (None, float('inf'), 0)
    if not (0 <= goal[0] < rows and 0 <= goal[1] < cols) or grid[goal[0]][goal[1]] == 1:
        return (None, float('inf'), 0)

    # Trivial case: start == goal
    if start == goal:
        return ([start], 0.0, 1)

    # Initialize open set, g-scores, and predecessor map
    open_set: list[tuple[float, float, tuple[int, int]]] = []
    g_score: dict[tuple[int, int], float] = {start: 0.0}
    predecessor: dict[tuple[int, int], tuple[int, int]] = {}
    closed_set: set[tuple[int, int]] = set()

    h_start = octile_heuristic.octile_distance(start, goal)
    f_start = g_score[start] + weight * h_start
    heapq.heappush(open_set, (f_start, h_start, start))

    expansions = 0

    while open_set:
        f, h, current = heapq.heappop(open_set)

        # Skip if already processed
        if current in closed_set:
            continue

        expansions += 1

        # Goal reached - reconstruct path
        if current == goal:
            path: list[tuple[int, int]] = []
            node = current
            while node in predecessor:
                path.append(node)
                node = predecessor[node]
            path.append(start)
            path.reverse()
            return (path, g_score[goal], expansions)

        closed_set.add(current)

        # Explore neighbors
        for dr, dc in NEIGHBOR_OFFSETS:
            neighbor = (current[0] + dr, current[1] + dc)
            nr, nc = neighbor

            # Bounds check
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue

            # Skip blocked cells
            if grid[nr][nc] == 1:
                continue

            # Skip already processed
            if neighbor in closed_set:
                continue

            # Calculate move cost
            if dr != 0 and dc != 0:
                move_cost = DIAG_COST
            else:
                move_cost = STRAIGHT_COST

            tentative_g = g_score[current] + move_cost

            # Found better path to neighbor
            if tentative_g < g_score.get(neighbor, float('inf')):
                g_score[neighbor] = tentative_g
                predecessor[neighbor] = current
                h_neighbor = octile_heuristic.octile_distance(neighbor, goal)
                f_neighbor = tentative_g + weight * h_neighbor
                heapq.heappush(open_set, (f_neighbor, h_neighbor, neighbor))

    # Goal unreachable
    return (None, float('inf'), expansions)
