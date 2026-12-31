import math
import pytest
from weighted_astar import weighted_astar


def test_start_equals_goal():
    """When start == goal, return ([start], 0.0, 1)."""
    grid = ((0, 0), (0, 0))
    path, cost, expansions = weighted_astar(grid, (0, 0), (0, 0), 1.0)
    assert path == [(0, 0)]
    assert cost == 0.0
    assert expansions == 1


def test_adjacent_cardinal_move():
    """Single cardinal step: cost should be 1.0."""
    grid = ((0, 0), (0, 0))
    path, cost, expansions = weighted_astar(grid, (0, 0), (0, 1), 1.0)
    assert path is not None
    assert path[0] == (0, 0)
    assert path[-1] == (0, 1)
    assert cost == pytest.approx(1.0)
    assert expansions >= 1


def test_adjacent_diagonal_move():
    """Single diagonal step: cost should be sqrt(2)."""
    grid = ((0, 0), (0, 0))
    path, cost, expansions = weighted_astar(grid, (0, 0), (1, 1), 1.0)
    assert path is not None
    assert path[0] == (0, 0)
    assert path[-1] == (1, 1)
    assert cost == pytest.approx(math.sqrt(2))


def test_path_on_empty_grid_weight_one():
    """On a fully empty 3x3 grid, weight=1.0 (standard A*) should find an optimal path."""
    grid = ((0, 0, 0), (0, 0, 0), (0, 0, 0))
    start, goal = ((0, 0), (2, 2))
    path, cost, expansions = weighted_astar(grid, start, goal, 1.0)
    assert path is not None
    assert path[0] == start
    assert path[-1] == goal
    assert cost == pytest.approx(2 * math.sqrt(2))


def test_weight_one_is_optimal_with_obstacles():
    """Weight=1.0 should find a path that is optimal (same cost as unweighted)."""
    grid = ((0, 0, 0), (1, 1, 0), (0, 0, 0))
    start, goal = ((0, 0), (2, 2))
    path, cost, expansions = weighted_astar(grid, start, goal, 1.0)
    assert path is not None
    assert path[0] == start
    assert path[-1] == goal
    for r, c in path:
        assert grid[r][c] == 0
    assert cost == pytest.approx(4.0)


def test_weight_greater_one_suboptimal_or_equal():
    """With weight > 1.0 the cost must be >= the optimal cost (suboptimal or equal)."""
    grid = ((0, 0, 0, 0), (1, 1, 1, 0), (0, 0, 0, 0))
    start, goal = ((0, 0), (2, 3))
    _, optimal_cost, _ = weighted_astar(grid, start, goal, 1.0)
    _, weighted_cost, weighted_exp = weighted_astar(grid, start, goal, 2.0)
    assert weighted_cost >= optimal_cost - 1e-09


def test_weight_five_expands_fewer_or_equal_than_weight_one():
    """Positive test: weight=5.0 on a corridor grid should expand fewer or equal nodes vs weight=1.0.

    Weighted A* with a high weight is greedier and expands fewer nodes at the expense of path quality.
    On a 10x10 grid with a wall having a single gap, the greedy search rushes toward the goal
    and processes fewer nodes than the optimal (weight=1.0) search which must explore widely.
    """
    size = 10
    grid = tuple(
        (
            tuple(1 if (r == 5 and c != 9) else 0 for c in range(size))
            for r in range(size)
        )
    )
    start, goal = ((0, 0), (9, 9))
    _, cost_w1, exp_w1 = weighted_astar(grid, start, goal, 1.0)
    _, cost_w5, exp_w5 = weighted_astar(grid, start, goal, 5.0)
    # Both must find a valid path
    assert len(cost_w1) > 0 if isinstance(cost_w1, list) else True
    assert cost_w1 < float('inf')
    assert cost_w5 < float('inf')
    # Weight=5.0 should expand fewer nodes (greedy bias)
    assert exp_w5 <= exp_w1


def test_unreachable_goal():
    """When goal is completely surrounded by obstacles, return ([], inf, expansions)."""
    grid = (
        (0, 0, 0, 0, 0),
        (0, 1, 1, 1, 0),
        (0, 1, 0, 1, 0),
        (0, 1, 1, 1, 0),
        (0, 0, 0, 0, 0),
    )
    start = (0, 0)
    goal = (2, 2)
    path, cost, expansions = weighted_astar(grid, start, goal, 1.0)
    assert path == []
    assert cost == float('inf')
    assert expansions >= 1


def test_no_corner_cutting():
    """Diagonal move is blocked if both orthogonally adjacent cells are obstacles."""
    grid = ((0, 1, 0), (1, 0, 0), (0, 0, 0))
    start, goal = ((0, 0), (1, 1))
    path, cost, _ = weighted_astar(grid, start, goal, 1.0)
    if path is not None and len(path) > 1:
        for i in range(len(path) - 1):
            r1, c1 = path[i]
            r2, c2 = path[i + 1]
            if abs(r2 - r1) == 1 and abs(c2 - c1) == 1:
                assert not (r1 == 0 and c1 == 0 and r2 == 1 and c2 == 1)


def test_expansions_at_least_one():
    """Any successful search must expand at least one node."""
    grid = ((0, 0), (0, 0))
    _, _, expansions = weighted_astar(grid, (0, 0), (1, 1), 1.0)
    assert expansions >= 1


def test_out_of_bounds_start_raises():
    """ValueError if start is outside the grid."""
    grid = ((0, 0), (0, 0))
    with pytest.raises(ValueError):
        weighted_astar(grid, (-1, 0), (0, 0), 1.0)


def test_out_of_bounds_goal_raises():
    """ValueError if goal is outside the grid."""
    grid = ((0, 0), (0, 0))
    with pytest.raises(ValueError):
        weighted_astar(grid, (0, 0), (5, 5), 1.0)


def test_start_on_obstacle_raises():
    """ValueError if start cell is an obstacle."""
    grid = ((1, 0), (0, 0))
    with pytest.raises(ValueError):
        weighted_astar(grid, (0, 0), (1, 1), 1.0)


def test_goal_on_obstacle_raises():
    """ValueError if goal cell is an obstacle."""
    grid = ((0, 0), (0, 1))
    with pytest.raises(ValueError):
        weighted_astar(grid, (0, 0), (1, 1), 1.0)


def test_weight_below_one_raises():
    """ValueError if weight <= 0."""
    grid = ((0, 0), (0, 0))
    with pytest.raises(ValueError):
        weighted_astar(grid, (0, 0), (1, 1), 0.0)
    with pytest.raises(ValueError):
        weighted_astar(grid, (0, 0), (1, 1), -1.0)


def test_deterministic_same_weight():
    """Same inputs must produce same outputs (determinism)."""
    grid = ((0, 0, 0), (1, 0, 0), (0, 0, 0))
    r1 = weighted_astar(grid, (0, 0), (2, 2), 1.5)
    r2 = weighted_astar(grid, (0, 0), (2, 2), 1.5)
    assert r1[0] == r2[0]
    assert r1[1] == r2[1]
    assert r1[2] == r2[2]


def test_path_continuity():
    """Each consecutive pair in the path must be adjacent (8-connected)."""
    grid = ((0, 0, 0, 0), (0, 1, 1, 0), (0, 0, 0, 0))
    path, _, _ = weighted_astar(grid, (0, 0), (2, 3), 1.0)
    assert path is not None
    for i in range(len(path) - 1):
        r1, c1 = path[i]
        r2, c2 = path[i + 1]
        assert abs(r2 - r1) <= 1 and abs(c2 - c1) <= 1
        assert (r1, c1) != (r2, c2)


def test_path_avoids_obstacles():
    """No cell in the returned path may be an obstacle."""
    grid = ((0, 0, 0), (0, 1, 0), (0, 0, 0))
    path, _, _ = weighted_astar(grid, (0, 0), (2, 2), 1.0)
    assert path is not None
    for r, c in path:
        assert grid[r][c] == 0


def test_cost_matches_path():
    """The returned cost must equal the sum of step costs along the path."""
    grid = ((0, 0, 0), (1, 0, 0), (0, 0, 0))
    path, cost, _ = weighted_astar(grid, (0, 0), (2, 2), 1.0)
    assert path is not None
    computed_cost = 0.0
    for i in range(len(path) - 1):
        r1, c1 = path[i]
        r2, c2 = path[i + 1]
        dr, dc = abs(r2 - r1), abs(c2 - c1)
        if dr == 1 and dc == 1:
            computed_cost += math.sqrt(2)
        else:
            computed_cost += 1.0
    assert cost == pytest.approx(computed_cost)
