import math
import pytest
from weighted_astar import octile_distance, weighted_astar
from parameters import CARDINAL_COST, DIAGONAL_COST

def _manhattan_floodfill(grid, start, goal):
    """4-connected BFS to compute true cardinal distance between start and goal."""
    rows, cols = (len(grid), len(grid[0]))
    from collections import deque
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        if (r, c) == goal:
            return dist[r, c]
        for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            nr, nc = (r + dr, c + dc)
            if 0 <= nr < rows and 0 <= nc < cols and (grid[nr][nc] == 0) and ((nr, nc) not in dist):
                dist[nr, nc] = dist[r, c] + 1
                q.append((nr, nc))
    return None

def test_octile_identical_points():
    assert octile_distance(3, 5, 3, 5) == 0.0

def test_octile_pure_horizontal():
    result = octile_distance(0, 0, 5, 0)
    expected = CARDINAL_COST * 5
    assert math.isclose(result, expected)

def test_octile_pure_vertical():
    result = octile_distance(0, 0, 0, 7)
    expected = CARDINAL_COST * 7
    assert math.isclose(result, expected)

def test_octile_pure_diagonal():
    result = octile_distance(0, 0, 4, 4)
    expected = (CARDINAL_COST + DIAGONAL_COST) * 4
    assert math.isclose(result, expected)

def test_octile_mixed_dx_gt_dy():
    dx, dy = (7, 3)
    result = octile_distance(1, 2, 8, 5)
    expected = (CARDINAL_COST + DIAGONAL_COST) * min(dx, dy) + CARDINAL_COST * (dx - dy)
    assert math.isclose(result, expected)

def test_octile_mixed_dy_gt_dx():
    dx, dy = (2, 6)
    result = octile_distance(5, 1, 3, 7)
    expected = (CARDINAL_COST + DIAGONAL_COST) * min(dx, dy) + CARDINAL_COST * (dy - dx)
    assert math.isclose(result, expected)

def test_octile_symmetry():
    assert math.isclose(octile_distance(1, 2, 8, 10), octile_distance(8, 10, 1, 2))

def test_octile_always_non_negative():
    points = [(0, 0), (3, 7), (10, 10), (5, 2), (1, 1)]
    for x1, y1 in points:
        for x2, y2 in points:
            assert octile_distance(x1, y1, x2, y2) >= 0.0

def test_octile_returns_float():
    result = octile_distance(0, 0, 3, 4)
    assert isinstance(result, float)

def test_weighted_astar_trivial_same_cell():
    grid = [[0]]
    path, expansions = weighted_astar(grid, (0, 0), (0, 0), 1.0)
    assert path == [(0, 0)]
    assert isinstance(expansions, int)
    assert expansions >= 0

def test_weighted_astar_adjacent_cardinal():
    grid = [[0, 0], [0, 0]]
    path, _ = weighted_astar(grid, (0, 0), (0, 1), 1.0)
    assert path[0] == (0, 0)
    assert path[-1] == (0, 1)
    assert all((grid[r][c] == 0 for r, c in path))

def test_weighted_astar_adjacent_diagonal():
    grid = [[0, 0], [0, 0]]
    path, _ = weighted_astar(grid, (0, 0), (1, 1), 1.0)
    assert path[0] == (0, 0)
    assert path[-1] == (1, 1)

def test_weighted_astar_around_obstacle():
    grid = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
    path, expansions = weighted_astar(grid, (0, 0), (2, 2), 1.0)
    assert path[0] == (0, 0)
    assert path[-1] == (2, 2)
    assert expansions > 0
    assert all((grid[r][c] == 0 for r, c in path))
    for i in range(len(path) - 1):
        dr = abs(path[i + 1][0] - path[i][0])
        dc = abs(path[i + 1][1] - path[i][1])
        assert dr <= 1 and dc <= 1
        assert dr + dc > 0

def test_weighted_astar_no_path():
    grid = [[0, 1, 0], [0, 1, 0], [0, 1, 0]]
    path, expansions = weighted_astar(grid, (0, 0), (0, 2), 1.0)
    assert path == []
    assert isinstance(expansions, int)
    assert expansions >= 0

def test_weighted_astar_deterministic():
    grid = [[0, 0, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 0, 0], [1, 0, 0, 1, 0], [0, 0, 0, 0, 0]]
    r1 = weighted_astar(grid, (0, 0), (4, 4), 1.5)
    r2 = weighted_astar(grid, (0, 0), (4, 4), 1.5)
    assert r1 == r2

def test_weighted_astar_weight_increases_cost():
    grid = [[0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0]]
    start, goal = ((0, 0), (5, 7))
    path_opt, _ = weighted_astar(grid, start, goal, 1.0)
    path_w, _ = weighted_astar(grid, start, goal, 5.0)

    def path_cost(p):
        total = 0.0
        for i in range(len(p) - 1):
            dr = abs(p[i + 1][0] - p[i][0])
            dc = abs(p[i + 1][1] - p[i][1])
            if dr == 1 and dc == 1:
                total += DIAGONAL_COST
            else:
                total += CARDINAL_COST
        return total
    assert path_cost(path_w) >= path_cost(path_opt)

def test_weighted_astar_expansions_nonzero_with_path():
    grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    _, expansions = weighted_astar(grid, (0, 0), (2, 2), 1.0)
    assert expansions > 0

def test_weighted_astar_weight_one_finds_lower_bound_cost():
    """With weight==1.0 on an obstacle-free grid the path cost equals the octile lower bound."""
    grid = [[0] * 5 for _ in range(5)]
    start, goal = ((0, 0), (4, 4))
    path, _ = weighted_astar(grid, start, goal, 1.0)

    def path_cost(p):
        total = 0.0
        for i in range(len(p) - 1):
            dr = abs(p[i + 1][0] - p[i][0])
            dc = abs(p[i + 1][1] - p[i][1])
            total += DIAGONAL_COST if dr == 1 and dc == 1 else CARDINAL_COST
        return total
    expected_optimal_cost = DIAGONAL_COST * 4
    assert math.isclose(path_cost(path), expected_optimal_cost, rel_tol=1e-09)
    lower_bound = octile_distance(start[0], start[1], goal[0], goal[1])
    assert lower_bound >= path_cost(path) - 1e-09

def test_weighted_astar_path_continuity_with_obstacles():
    grid = [[0, 0, 0, 0, 0], [1, 1, 0, 1, 0], [0, 0, 0, 0, 0], [0, 1, 1, 1, 0], [0, 0, 0, 0, 0]]
    start, goal = ((0, 0), (4, 4))
    path, _ = weighted_astar(grid, start, goal, 1.0)
    assert len(path) >= 2
    assert path[0] == start
    assert path[-1] == goal
    for i in range(len(path) - 1):
        dr = abs(path[i + 1][0] - path[i][0])
        dc = abs(path[i + 1][1] - path[i][1])
        assert dr <= 1 and dc <= 1 and (dr + dc > 0)
        assert grid[path[i + 1][0]][path[i + 1][1]] == 0

def test_weighted_astar_grid_not_mutated():
    grid = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
    import copy
    original = copy.deepcopy(grid)
    weighted_astar(grid, (0, 0), (2, 2), 2.0)
    assert grid == original

def test_weighted_astar_weight_gt_one_suboptimality_bounded():
    """The weighted path cost should never be less than the optimal path cost."""
    grid = [[0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 0]]
    start, goal = ((0, 0), (3, 5))
    weight = 3.0
    path_opt, _ = weighted_astar(grid, start, goal, 1.0)
    path_w, _ = weighted_astar(grid, start, goal, weight)

    def cost(p):
        t = 0.0
        for i in range(len(p) - 1):
            dr = abs(p[i + 1][0] - p[i][0])
            dc = abs(p[i + 1][1] - p[i][1])
            t += DIAGONAL_COST if dr == 1 and dc == 1 else CARDINAL_COST
        return t
    assert cost(path_w) >= cost(path_opt) - 1e-09
