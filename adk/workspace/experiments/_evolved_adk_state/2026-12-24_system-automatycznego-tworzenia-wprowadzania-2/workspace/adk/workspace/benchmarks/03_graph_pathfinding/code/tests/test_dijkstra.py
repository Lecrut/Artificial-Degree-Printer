import math
import pytest
from dijkstra import dijkstra_search
from grid import FREE, OBSTACLE, SQRT2

def _empty_grid(rows, cols):
    """Create a grid filled entirely with FREE cells."""
    return [[FREE] * cols for _ in range(rows)]

def _is_adjacent_8(a, b):
    """Check that two cells are 8-directionally adjacent (distance 1 in Chebyshev)."""
    dr = abs(a[0] - b[0])
    dc = abs(a[1] - b[1])
    return 1 <= max(dr, dc) <= 1

def test_start_equals_goal():
    grid = _empty_grid(5, 5)
    cost, expanded, path = dijkstra_search(grid, (2, 2), (2, 2))
    assert cost == 0.0
    assert expanded >= 1
    assert path == [(2, 2)]

def test_simple_orthogonal_path():
    grid = _empty_grid(5, 5)
    start = (0, 0)
    goal = (0, 4)
    cost, expanded, path = dijkstra_search(grid, start, goal)
    assert math.isclose(cost, 4.0, rel_tol=1e-09)
    assert expanded >= 1
    assert path[0] == start
    assert path[-1] == goal
    for i in range(len(path) - 1):
        r0, c0 = path[i]
        r1, c1 = path[i + 1]
        assert abs(r0 - r1) + abs(c0 - c1) == 1

def test_diagonal_shorter_than_orthogonal():
    grid = _empty_grid(5, 5)
    start = (0, 0)
    goal = (2, 2)
    cost, expanded, path = dijkstra_search(grid, start, goal)
    expected = 2 * SQRT2
    assert math.isclose(cost, expected, rel_tol=1e-09)
    assert path[0] == start
    assert path[-1] == goal
    assert cost < 4.0

def test_start_out_of_bounds():
    grid = _empty_grid(5, 5)
    cost, expanded, path = dijkstra_search(grid, (-1, 0), (2, 2))
    assert math.isinf(cost)
    assert expanded == 0
    assert path == []
    cost2, expanded2, path2 = dijkstra_search(grid, (0, 100), (2, 2))
    assert math.isinf(cost2)
    assert expanded2 == 0
    assert path2 == []

def test_goal_out_of_bounds():
    grid = _empty_grid(5, 5)
    cost, expanded, path = dijkstra_search(grid, (2, 2), (5, 0))
    assert math.isinf(cost)
    assert expanded == 0
    assert path == []

def test_start_is_obstacle():
    grid = _empty_grid(5, 5)
    grid[2][2] = OBSTACLE
    cost, expanded, path = dijkstra_search(grid, (2, 2), (0, 0))
    assert math.isinf(cost)
    assert expanded == 0
    assert path == []

def test_goal_is_obstacle():
    grid = _empty_grid(5, 5)
    grid[3][3] = OBSTACLE
    cost, expanded, path = dijkstra_search(grid, (0, 0), (3, 3))
    assert math.isinf(cost)
    assert expanded == 0
    assert path == []

def test_unreachable_goal():
    """Goal on the right side of a full vertical wall is unreachable."""
    grid = _empty_grid(5, 5)
    for r in range(5):
        grid[r][2] = OBSTACLE
    start = (0, 0)
    goal = (0, 4)
    cost, expanded, path = dijkstra_search(grid, start, goal)
    assert math.isinf(cost)
    assert path == []

def test_path_around_obstacle():
    grid = _empty_grid(5, 5)
    grid[2][2] = OBSTACLE
    start = (0, 0)
    goal = (4, 4)
    cost, expanded, path = dijkstra_search(grid, start, goal)
    assert not math.isinf(cost)
    assert expanded >= 1
    assert path[0] == start
    assert path[-1] == goal
    for r, c in path:
        assert grid[r][c] != OBSTACLE
    for i in range(len(path) - 1):
        r0, c0 = path[i]
        r1, c1 = path[i + 1]
        dr = abs(r1 - r0)
        dc = abs(c1 - c0)
        assert dr <= 1 and dc <= 1 and (dr + dc > 0)

def test_determinism():
    grid = _empty_grid(10, 10)
    grid[3][3] = OBSTACLE
    grid[3][4] = OBSTACLE
    start = (0, 0)
    goal = (9, 9)
    r1 = dijkstra_search(grid, start, goal)
    r2 = dijkstra_search(grid, start, goal)
    assert r1[0] == r2[0]
    assert r1[1] == r2[1]
    assert r1[2] == r2[2]

def test_expanded_nodes_positive():
    grid = _empty_grid(10, 10)
    cost, expanded, path = dijkstra_search(grid, (0, 0), (9, 9))
    assert isinstance(expanded, int)
    assert expanded >= 1

def test_path_cost_consistency():
    grid = _empty_grid(8, 8)
    grid[3][3] = OBSTACLE
    start = (0, 0)
    goal = (7, 7)
    cost, expanded, path = dijkstra_search(grid, start, goal)
    computed = 0.0
    for i in range(len(path) - 1):
        r0, c0 = path[i]
        r1, c1 = path[i + 1]
        dr = abs(r1 - r0)
        dc = abs(c1 - c0)
        if dr + dc == 2:
            computed += SQRT2
        else:
            computed += 1.0
    assert math.isclose(cost, computed, rel_tol=1e-09)

def test_no_corner_cutting():
    """Diagonal (1,2)->(2,1) is blocked when both orthogonal neighbors
    (1,1) and (2,2) are obstacles."""
    grid = _empty_grid(7, 7)
    grid[1][1] = OBSTACLE
    grid[2][2] = OBSTACLE
    start = (0, 0)
    goal = (6, 6)
    cost, expanded, path = dijkstra_search(grid, start, goal)
    assert not math.isinf(cost)
    for i in range(len(path) - 1):
        r0, c0 = path[i]
        r1, c1 = path[i + 1]
        if (r0, c0) == (1, 2) and (r1, c1) == (2, 1):
            pytest.fail('Corner-cutting diagonal (1,2)->(2,1) found')
    for i in range(len(path) - 1):
        r0, c0 = path[i]
        r1, c1 = path[i + 1]
        if abs(r0 - r1) == 1 and abs(c0 - c1) == 1:
            assert grid[r0][c1] != OBSTACLE
            assert grid[r1][c0] != OBSTACLE

def test_return_types():
    grid = _empty_grid(5, 5)
    cost, expanded, path = dijkstra_search(grid, (0, 0), (4, 4))
    assert isinstance(cost, float)
    assert isinstance(expanded, int)
    assert isinstance(path, list)
    if path:
        assert all((isinstance(p, tuple) and len(p) == 2 for p in path))
        assert all((isinstance(r, int) and isinstance(c, int) for r, c in path))

def test_single_cell_grid():
    grid = [[FREE]]
    cost, expanded, path = dijkstra_search(grid, (0, 0), (0, 0))
    assert cost == 0.0
    assert expanded >= 1
    assert path == [(0, 0)]

def test_optimality_on_open_grid():
    """On a 10x10 open grid, Dijkstra finds the true shortest path."""
    size = 10
    grid = _empty_grid(size, size)
    start = (0, 0)
    goal = (size - 1, size - 1)
    cost, expanded, path = dijkstra_search(grid, start, goal)
    expected = (size - 1) * SQRT2
    assert math.isclose(cost, expected, rel_tol=1e-09)
    assert len(path) == size

def test_diagonal_cost_value():
    """A single diagonal step should cost exactly SQRT2."""
    grid = _empty_grid(3, 3)
    start = (0, 0)
    goal = (1, 1)
    cost, expanded, path = dijkstra_search(grid, start, goal)
    assert math.isclose(cost, SQRT2, rel_tol=1e-09)
    assert len(path) == 2
    assert path[0] == start
    assert path[1] == goal

def test_orthogonal_cost_value():
    grid = _empty_grid(3, 3)
    start = (0, 0)
    goal = (0, 1)
    cost, expanded, path = dijkstra_search(grid, start, goal)
    assert math.isclose(cost, 1.0, rel_tol=1e-09)
    assert len(path) == 2
