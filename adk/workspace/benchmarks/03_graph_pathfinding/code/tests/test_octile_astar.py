import math
import pytest
import config
from octile_astar import weighted_octile_astar

def test_start_equals_goal():
    """If start equals goal, returns (0.0, 0)."""
    grid = [[0] * 5 for _ in range(5)]
    start = (2, 2)
    goal = (2, 2)
    path_cost, expanded_nodes = weighted_octile_astar(grid, start, goal)
    assert path_cost == 0.0
    assert expanded_nodes == 0

def test_simple_diagonal_path():
    """Test path from (0,0) to (2,2) on an empty grid."""
    grid = [[0] * 5 for _ in range(5)]
    start = (0, 0)
    goal = (2, 2)
    path_cost, expanded_nodes = weighted_octile_astar(grid, start, goal, weight=1.0)
    expected_cost = 2 * math.sqrt(2)
    assert math.isclose(path_cost, expected_cost, rel_tol=1e-05)
    assert expanded_nodes > 0

def test_simple_orthogonal_path():
    """Test path from (0,0) to (3,0) on an empty grid."""
    grid = [[0] * 5 for _ in range(5)]
    start = (0, 0)
    goal = (3, 0)
    path_cost, expanded_nodes = weighted_octile_astar(grid, start, goal, weight=1.0)
    expected_cost = 3.0
    assert math.isclose(path_cost, expected_cost, rel_tol=1e-05)
    assert expanded_nodes > 0

def test_path_around_obstacle():
    """Test path from (0,0) to (2,0) with obstacle at (1,0)."""
    grid = [[0, 0, 0], [1, 0, 0], [0, 0, 0]]
    start = (0, 0)
    goal = (2, 0)
    path_cost, expanded_nodes = weighted_octile_astar(grid, start, goal, weight=1.0)
    expected_cost = 2 * math.sqrt(2)
    assert math.isclose(path_cost, expected_cost, rel_tol=1e-05)

def test_unreachable_goal():
    """Test that an unreachable goal returns infinity."""
    grid = [[0, 1], [1, 1]]
    start = (0, 0)
    goal = (1, 1)
    path_cost, expanded_nodes = weighted_octile_astar(grid, start, goal, weight=1.0)
    assert path_cost == float('inf')
    assert expanded_nodes == 1

def test_weighted_search_finds_path():
    """Test that weighted search with weight > 1 still finds a path."""
    grid = [[0] * 10 for _ in range(10)]
    start = (0, 0)
    goal = (9, 9)
    path_cost, expanded_nodes = weighted_octile_astar(grid, start, goal, weight=2.0)
    assert path_cost < float('inf')
    assert expanded_nodes > 0

def test_expanded_nodes_positive_on_success():
    """Test that expanded_nodes is positive for a valid path."""
    grid = [[0] * 5 for _ in range(5)]
    start = (0, 0)
    goal = (4, 4)
    _, expanded_nodes = weighted_octile_astar(grid, start, goal, weight=1.0)
    assert expanded_nodes > 0

def test_octile_heuristic_consistency():
    """Verify that the path cost matches the octile distance on an open grid."""
    grid = [[0] * 20 for _ in range(20)]
    start = (0, 0)
    goal = (15, 5)
    path_cost, _ = weighted_octile_astar(grid, start, goal, weight=1.0)
    expected_cost = math.sqrt(2) * 5 + 10
    assert math.isclose(path_cost, expected_cost, rel_tol=1e-05)
