import math
import pytest
from weighted_astar import weighted_astar, EPS
from heuristics import weighted_heuristic

def test_weighted_astar_start_equals_goal():
    """Test the edge case where start is the same as goal."""
    grid = [[0, 0], [0, 0]]
    start = (0, 0)
    goal = (0, 0)
    cost, expanded = weighted_astar(grid, start, goal, weight=1.0)
    assert cost == 0.0
    assert expanded == 1

def test_weighted_astar_unreachable_goal_in_obstacle():
    """Test when goal is in an obstacle."""
    grid = [[0, 1], [0, 0]]
    start = (0, 0)
    goal = (0, 1)
    cost, expanded = weighted_astar(grid, start, goal, weight=1.0)
    assert cost == float('inf')
    assert isinstance(expanded, int)

def test_weighted_astar_unreachable_goal_blocked():
    """Test when goal is unreachable due to barriers."""
    grid = [[0, 1, 0, 0], [0, 1, 0, 0], [0, 1, 0, 0]]
    start = (0, 0)
    goal = (0, 3)
    cost, expanded = weighted_astar(grid, start, goal, weight=1.0)
    assert cost == float('inf')
    assert isinstance(expanded, int)

def test_weighted_astar_optimal_path():
    """Test that a path is found and cost is correct for a simple case."""
    grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    start = (0, 0)
    goal = (2, 2)
    cost, expanded = weighted_astar(grid, start, goal, weight=1.0)
    expected_cost = 2 * math.sqrt(2)
    assert math.isclose(cost, expected_cost, rel_tol=1e-09)
    assert expanded <= 9

def test_weighted_astar_diagonal_vs_orthogonal():
    """Test that diagonal movement is preferred/costed correctly."""
    grid_simple = [[0, 0], [0, 0]]
    cost, _ = weighted_astar(grid_simple, (0, 0), (1, 1), weight=1.0)
    assert math.isclose(cost, math.sqrt(2), rel_tol=1e-09)
    grid_blocked_diag = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
    cost, _ = weighted_astar(grid_blocked_diag, (0, 0), (2, 2), weight=1.0)
    expected_cost = 4.0
    assert math.isclose(cost, expected_cost, rel_tol=1e-09)

def test_weighted_astar_weight_invariance_on_path_cost():
    """Weighted A* finds a path. The cost returned is the actual path cost (g(n)), not the heuristic-weighted cost."""
    grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    start = (0, 0)
    goal = (2, 2)
    cost_w1, _ = weighted_astar(grid, start, goal, weight=1.0)
    cost_w10, _ = weighted_astar(grid, start, goal, weight=10.0)
    assert math.isclose(cost_w1, cost_w10, rel_tol=1e-09)
