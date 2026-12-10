"""Implements the weighted A* search algorithm with octile distance heuristic and a tunable weight parameter epsilon, returning path cost, expanded-node count and the reconstructed path."""
import heapq
import math

def octile_distance(r1: int, c1: int, r2: int, c2: int) -> float:
    """Returns the octile distance (heuristic estimate) between two grid coordinates (r1, c1) and (r2, c2). Octile distance is the admissible heuristic for 8-connected grids with straight-step cost 1 and diagonal cost sqrt(2): it equals max(|dr|, |dc|) + (sqrt(2) - 1) * min(|dr|, |dc|) where dr = |r2 - r1| and dc = |c2 - c1|. The return value is a non-negative float. When the two coordinates are identical, returns 0.0."""
    dr = abs(r2 - r1)
    dc = abs(c2 - c1)
    return float(max(dr, dc) + (math.sqrt(2) - 1) * min(dr, dc))

def compute_path_cost(grid: list[list[int]], path: list[tuple[int, int]]) -> float:
    """Computes the total traversal cost of a path on the grid. Each step between consecutive nodes in *path* costs 1 if it is a straight (orthogonal) move and sqrt(2) if it is a diagonal move. The path must be a non-empty list of (row, col) tuples representing consecutive adjacent cells on the grid. Returns the total cost as a float. For a path containing a single node (start == goal), returns 0.0. Does not verify that the path is valid or free of obstacles."""
    if not path:
        return 0.0
    cost = 0.0
    for i in range(len(path) - 1):
        r1, c1 = path[i]
        r2, c2 = path[i + 1]
        dr = abs(r2 - r1)
        dc = abs(c2 - c1)
        if dr == 1 and dc == 1:
            cost += math.sqrt(2)
        else:
            cost += 1.0
    return cost

def weighted_astar(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int], epsilon: float) -> tuple[float, int, list[tuple[int, int]]]:
    """Runs the weighted A* search on an 8-connected grid from *start* to *goal*. The priority function is f(n) = g(n) + epsilon * h(n), where g(n) is the cost so far from start, h(n) is the octile distance to goal, and epsilon >= 1 is the weight parameter. When epsilon == 1.0 the algorithm reduces to standard A* and guarantees an optimal path. For epsilon > 1.0 the returned path cost is at most epsilon times the optimal cost. The grid is a list of lists of ints where 0 means passable and any positive value means obstacle; cells with value 0 are the only expandable cells. The algorithm expands nodes using a min-heap priority queue and a closed set. Neighbors are the up to 8 adjacent cells within grid bounds that are not obstacles. Straight moves cost 1, diagonal moves cost sqrt(2). Returns a 3-tuple (path_cost: float, expanded_count: int, path: list[tuple[int, int]]). If start equals goal and is passable, returns (0.0, 1, [start]). If goal is unreachable (blocked by obstacles or out of bounds), returns (math.inf, -1, []). The *expanded_count* is the number of nodes that were popped from the priority queue and expanded (including start and goal when reached). If start or goal is an obstacle cell, returns (math.inf, -1, []). Ties in f-value are broken by lower h-value (closer to goal)."""
    if grid[start[0]][start[1]] != 0 or grid[goal[0]][goal[1]] != 0:
        return (math.inf, -1, [])
    if start == goal:
        return (0.0, 1, [start])
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    sqrt2 = math.sqrt(2)
    h_start = octile_distance(start[0], start[1], goal[0], goal[1])
    open_heap: list[tuple[float, float, int, int]] = [(h_start, h_start, start[0], start[1])]
    came_from: dict[tuple[int, int], tuple[int, int]] = {}
    g_score: dict[tuple[int, int], float] = {start: 0.0}
    closed: set[tuple[int, int]] = set()
    expanded_count = 0
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    while open_heap:
        f, _, r, c = heapq.heappop(open_heap)
        node = (r, c)
        if node in closed:
            continue
        closed.add(node)
        expanded_count += 1
        if node == goal:
            path: list[tuple[int, int]] = []
            current: tuple[int, int] = goal
            while current != start:
                path.append(current)
                current = came_from[current]
            path.append(start)
            path.reverse()
            return (g_score[goal], expanded_count, path)
        current_g = g_score[node]
        for dr, dc in directions:
            nr, nc = (r + dr, c + dc)
            neighbor = (nr, nc)
            if 0 <= nr < rows and 0 <= nc < cols and (grid[nr][nc] == 0) and (neighbor not in closed):
                move_cost = sqrt2 if dr != 0 and dc != 0 else 1.0
                tentative_g = current_g + move_cost
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    came_from[neighbor] = node
                    h = octile_distance(nr, nc, goal[0], goal[1])
                    heapq.heappush(open_heap, (tentative_g + epsilon * h, h, nr, nc))
    return (math.inf, -1, [])
