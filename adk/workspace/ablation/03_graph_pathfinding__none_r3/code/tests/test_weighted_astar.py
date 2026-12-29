import math
import pytest
import numpy as np
from weighted_astar import run, CARDINAL_COST, DIAGONAL_COST, DEFAULT_WEIGHT
from octile import octile_distance


def test_constants_values():
    """Declared constants have the expected values."""
    assert CARDINAL_COST == 1.0
    assert math.isclose(DIAGONAL_COST, math.sqrt(2.0))
    assert DEFAULT_WEIGHT == 1.0


def test_result_keys():
    """Returned dict contains exactly the four declared keys with correct types."""
    grid = [[0, 0], [0, 0]]
    result = run(grid, (0, 0), (1, 1), weight=1.0)
    assert set(result.keys()) == {'nodes_expanded', 'path', 'path_cost', 'success'}
    assert isinstance(result['nodes_expanded'], int)
    assert result['success'] is True
    assert result['path'] is not None
    assert result['path_cost'] is not None


def test_grid_not_mutated():
    """The input grid is never modified by run()."""
    grid = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
    grid_copy = [row[:] for row in grid]
    run(grid, (0, 0), (2, 2), weight=1.0)
    assert grid == grid_copy


def test_start_is_obstacle():
    """When start is an obstacle, return immediate failure with nodes_expanded == 0."""
    grid = [[1, 0], [0, 0]]
    result = run(grid, (0, 0), (1, 1), weight=1.5)
    assert result['success'] is False
    assert result['path'] is None
    assert result['path_cost'] is None
    assert result['nodes_expanded'] == 0


def test_goal_is_obstacle():
    """When goal is an obstacle, return immediate failure with nodes_expanded == 0."""
    grid = [[0, 0], [0, 1]]
    result = run(grid, (0, 0), (1, 1), weight=2.0)
    assert result['success'] is False
    assert result['path'] is None
    assert result['path_cost'] is None
    assert result['nodes_expanded'] == 0


def test_both_endpoints_obstacles():
    """When both start and goal are obstacles, fail with zero expansions."""
    grid = [[1, 0], [0, 1]]
    result = run(grid, (0, 0), (1, 1), weight=1.0)
    assert result['success'] is False
    assert result['nodes_expanded'] == 0


def test_start_equals_goal():
    """start == goal on a free cell gives trivial result: 1 expansion, cost 0.0."""
    grid = [[0, 0], [0, 0]]
    result = run(grid, (1, 1), (1, 1), weight=1.0)
    assert result['success'] is True
    assert result['path'] == [(1, 1)]
    assert result['path_cost'] == 0.0
    assert result['nodes_expanded'] == 1


def test_start_equals_goal_obstacle():
    """start == goal on an obstacle still returns failure."""
    grid = [[1, 0], [0, 0]]
    result = run(grid, (0, 0), (0, 0), weight=1.0)
    assert result['success'] is False
    assert result['nodes_expanded'] == 0


def test_straight_line_cardinal_path():
    """On a straight corridor the path is optimal with cost == number of steps."""
    grid = [[0, 0, 0, 0, 0]]
    result = run(grid, (0, 0), (0, 4), weight=1.0)
    assert result['success'] is True
    assert math.isclose(result['path_cost'], 4.0, abs_tol=1e-9)
    assert result['path'][0] == (0, 0)
    assert result['path'][-1] == (0, 4)
    # Each step should be cardinal (cost 1), so path length == cost
    assert len(result['path']) == 5  # start + 4 moves + goal included


def test_diagonal_path_cost():
    """Single diagonal move on an open 2x2 grid costs sqrt(2)."""
    grid = [[0, 0], [0, 0]]
    result = run(grid, (0, 0), (1, 1), weight=1.0)
    assert result['success'] is True
    expected_cost = math.sqrt(2.0)
    assert math.isclose(result['path_cost'], expected_cost, abs_tol=1e-9)


def test_unreachable_goal():
    """Goal completely surrounded by obstacles reports failure."""
    # Goal at (1,1) is surrounded on all 8 neighbours by obstacles
    grid = [
        [0, 0, 0],
        [0, 1, 0],
        [0, 0, 0],
    ]
    # Actually (1,1) is the obstacle itself. Let's make goal free but surrounded.
    # Place goal at (1,1) as 0, surround with 1s
    grid = [
        [0, 1, 0],
        [1, 0, 1],
        [0, 1, 0],
    ]
    # Start at (0,0), goal at (1,1): all 4 cardinal neighbours of (1,1) are obstacles.
    # Diagonal moves to (1,1) from (0,0): need (0,1)=0 or (1,0)=0 — both are 1, so blocked.
    result = run(grid, (0, 0), (1, 1), weight=1.0)
    assert result['success'] is False
    assert result['path'] is None
    assert result['path_cost'] is None


def test_determinism():
    """Two calls with identical inputs produce identical results."""
    grid = [
        [0, 0, 0, 0, 0],
        [0, 1, 1, 0, 0],
        [0, 0, 0, 0, 0],
        [1, 1, 0, 1, 0],
        [0, 0, 0, 0, 0],
    ]
    r1 = run(grid, (0, 0), (4, 4), weight=1.5)
    r2 = run(grid, (0, 0), (4, 4), weight=1.5)
    assert r1['success'] == r2['success']
    assert r1['nodes_expanded'] == r2['nodes_expanded']
    if r1['path'] is not None and r2['path'] is not None:
        assert r1['path'] == r2['path']
    assert math.isclose(r1['path_cost'], r2['path_cost'], abs_tol=1e-9) if r1['path_cost'] is not None and r2['path_cost'] is not None else True


def test_weight_one_is_optimal():
    """Weight=1.0 (standard A*) finds an optimal path (cost equals octile distance on open grid)."""
    grid = [[0] * 10 for _ in range(10)]
    start = (0, 0)
    goal = (9, 9)
    result = run(grid, start, goal, weight=1.0)
    assert result['success'] is True
    optimal_cost = octile_distance(start[0], start[1], goal[0], goal[1])
    assert math.isclose(result['path_cost'], optimal_cost, rel_tol=1e-9)


def test_weight_two_bounded_by_optimal():
    """With weight=2.0, path_cost <= 2 * optimal_cost on an open grid."""
    grid = [[0] * 10 for _ in range(10)]
    start = (0, 0)
    goal = (9, 9)
    optimal = octile_distance(0, 0, 9, 9)
    result = run(grid, start, goal, weight=2.0)
    assert result['success'] is True
    assert result['path_cost'] <= 2.0 * optimal + 1e-9


def test_weight_reduces_expansions_on_obstacle_grid():
    """Weighted A* with weight > 1 expands fewer or equal nodes vs weight == 1 on a non-trivial grid."""
    np.random.seed(42)
    size = 20
    grid = [[0] * size for _ in range(size)]
    # Place a wall with a single corridor
    for col in range(size - 1):
        grid[size // 2][col] = 1
    # Leave a gap
    grid[size // 2][size // 2] = 0
    start = (0, 0)
    goal = (size - 1, size - 1)

    r_w1 = run(grid, start, goal, weight=1.0)
    r_w3 = run(grid, start, goal, weight=3.0)

    assert r_w1['success'] is True
    assert r_w3['success'] is True
    # Weighted A* with higher weight typically expands fewer nodes
    # (not strictly guaranteed but should hold for this structured obstacle)
    assert r_w3['nodes_expanded'] <= r_w1['nodes_expanded']


def test_path_starts_and_ends_correctly():
    """Path begins at start and ends at goal when successful."""
    grid = [
        [0, 0, 0],
        [0, 0, 0],
        [0, 0, 0],
    ]
    start = (0, 0)
    goal = (2, 2)
    result = run(grid, start, goal, weight=1.0)
    assert result['success'] is True
    assert result['path'][0] == start
    assert result['path'][-1] == goal


def test_path_continuity():
    """Consecutive nodes in the path are adjacent (cardinal or diagonal) on the grid."""
    grid = [
        [0, 0, 0, 0, 0],
        [0, 0, 1, 0, 0],
        [0, 0, 0, 0, 0],
    ]
    start = (0, 0)
    goal = (2, 4)
    result = run(grid, start, goal, weight=1.5)
    assert result['success'] is True
    path = result['path']
    for i in range(len(path) - 1):
        r1, c1 = path[i]
        r2, c2 = path[i + 1]
        dr = abs(r2 - r1)
        dc = abs(c2 - c1)
        assert dr <= 1 and dc <= 1 and (dr + dc) > 0, f"Non-adjacent step in path: {path[i]} -> {path[i+1]}"


def test_no_corner_cutting():
    """Diagonal movement is blocked when both cardinal neighbours of the diagonal are obstacles."""
    # Trying to go from (0,0) to (1,1) but (0,1) and (1,0) are obstacles
    grid = [
        [0, 1, 0],
        [1, 0, 0],
        [0, 0, 0],
    ]
    # (0,0) -> (1,1): diagonal neighbours (0,1)=1 and (1,0)=1, corner-cutting blocked
    # No path from (0,0) to (1,1) via direct diagonal
    # Can we go around? (0,0) has no free cardinal neighbours except... (1,0)=1, (0,1)=1
    # So (0,0) is isolated
    result = run(grid, (0, 0), (1, 1), weight=1.0)
    assert result['success'] is False
    assert result['path'] is None


def test_nodes_expanded_positive():
    """On a successful non-trivial path, at least some nodes are expanded."""
    grid = [
        [0, 0, 0],
        [1, 0, 1],
        [0, 0, 0],
    ]
    result = run(grid, (0, 0), (2, 2), weight=1.0)
    assert result['success'] is True
    assert result['nodes_expanded'] >= 2  # at minimum start and goal


def test_large_weight_still_finds_path():
    """Even with a very large weight, a path is found on a solvable grid."""
    grid = [
        [0, 0, 0],
        [0, 0, 0],
        [0, 0, 0],
    ]
    result = run(grid, (0, 0), (2, 2), weight=100.0)
    assert result['success'] is True
    assert result['path_cost'] is not None
    assert result['path_cost'] > 0
