"""Wrap core.search_grid (Dijkstra on 8-connected grids) and return a structured result dict comparable to the Weighted A* result, adding success detection for blocked endpoints."""
import math
import core

def run(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> dict[str, object]:
    """Run Dijkstra's algorithm on an 8-connected grid (cardinal step cost 1, diagonal step cost sqrt(2)) via core.search_grid and return a result dict with the same keys as Weighted A*, enabling direct comparison.

    Before delegating, check whether start or goal is an obstacle cell (grid value 1). If either is blocked, return early with: cost = math.inf, path_cost = math.inf, nodes_expanded = 0, success = False.

    If both endpoints are free (grid value 0), delegate to core.search_grid(grid, start, goal) which returns (path_cost, nodes_expanded). If path_cost is math.inf the goal is unreachable: success = False. Otherwise success = True.

    Returns a dict with exactly these keys:
    - "cost" (float): total path cost; the movement-cost sum (cardinal = 1, diagonal = sqrt(2)), which for a grid equals the path_length metric. math.inf when unreachable or blocked.
    - "path_cost" (float): identical to "cost". math.inf when unreachable or blocked.
    - "nodes_expanded" (int): non-negative number of grid cells expanded by Dijkstra. 0 when the search was not run due to blocked endpoints.
    - "success" (bool): True when a finite-cost path from start to goal was found; False otherwise.

    Edge cases: if start == goal and both are free, core.search_grid returns (0.0, 1). An empty grid raises IndexError (propagated). grid is never mutated. No randomness: deterministic for a given (grid, start, goal)."""
    sr, sc = start
    gr, gc = goal
    if grid[sr][sc] == 1 or grid[gr][gc] == 1:
        return {'cost': math.inf, 'path_cost': math.inf, 'nodes_expanded': 0, 'success': False}
    path_cost, nodes_expanded = core.search_grid(grid, start, goal)
    success = math.isfinite(path_cost)
    return {'cost': path_cost, 'path_cost': path_cost, 'nodes_expanded': nodes_expanded, 'success': success}
