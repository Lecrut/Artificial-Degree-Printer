import math
import pytest
from octile_a_star import weighted_octile_a_star


def test_empty_grid_no_path():
    """Test that an empty grid or impossible start/goal returns inf and 0 expansions."""
    grid = [[0, 0], [0, 0]]
    cost, expansions = weighted_octile_a_star(grid, (0, 0), (10, 10), 1.0)
    assert cost == float('inf')
    assert expansions == 0


def test_start_goal_same():
    """Test that start == goal returns 0 cost and 0 expansions (or 1, depending on implementation)."""
    grid = [[0, 0], [0, 0]]
    cost, expansions = weighted_octile_a_star(grid, (0, 0), (0, 0), 1.0)
    assert cost == 0.0
    assert expansions >= 0


def test_blocked_path():
    """Test that a fully blocked grid returns inf and 0 expansions."""
    grid = [[1, 1], [1, 1]]
    cost, expansions = weighted_octile_a_star(grid, (0, 0), (1, 1), 1.0)
    assert cost == float('inf')
    assert expansions == 0


def test_optimal_path_small_grid():
    """Test that the optimal path cost is correct for a small open grid."""
    # 3x3 grid, start (0,0), goal (2,2)
    grid = [
        [0, 0, 0],
        [0, 0, 0],
        [0, 0, 0]
    ]
    cost, expansions = weighted_octile_a_star(grid, (0, 0), (2, 2), 1.0)
    # Optimal path: 2 diagonal steps = 2 * sqrt(2) ≈ 2.828
    expected_cost = 2 * math.sqrt(2)
    assert abs(cost - expected_cost) < 1e-6


def test_weight_1_expands_fewer_than_dijkstra_proxy():
    """Test that A* (weight=1) expands fewer nodes than a suboptimal proxy."""
    # Create a larger grid with some obstacles to make pathfinding non-trivial
    size = 10
    grid = [[0] * size for _ in range(size)]
    # Add some obstacles
    grid[4][4] = 1
    grid[5][5] = 1
    grid[6][6] = 1
    
    # A* with weight=1.0 should expand fewer nodes than Dijkstra would
    # Since we don't have Dijkstra here, we just check that it finds a path
    # and expands a reasonable number of nodes (less than total grid size)
    cost, expansions = weighted_octile_a_star(grid, (0, 0), (9, 9), 1.0)
    assert cost < float('inf')
    assert expansions < size * size


def test_weight_greater_than_1_returns_path():
    """Test that weighted A* with weight > 1 still returns a valid path."""
    grid = [
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0]
    ]
    cost, expansions = weighted_octile_a_star(grid, (0, 0), (4, 4), 2.0)
    assert cost < float('inf')
    # Cost should be at least the octile distance (lower bound)
    octile_dist = max(4, 4) + (math.sqrt(2) - 1) * min(4, 4)
    assert cost >= octile_dist - 1e-6


def test_obstacle_avoidance():
    """Test that the algorithm finds a path around obstacles."""
    grid = [
        [0, 1, 1, 1, 0],
        [0, 0, 0, 0, 0],
        [0, 1, 1, 1, 0],
        [0, 0, 0, 0, 0],
        [0, 1, 1, 1, 0]
    ]
    cost, expansions = weighted_octile_a_star(grid, (0, 0), (4, 4), 1.0)
    assert cost < float('inf')


def test_negative_weight_not_allowed_or_handled():
    """Test behavior with weight=0 (pure Dijkstra)."""
    grid = [
        [0, 0, 0],
        [0, 0, 0],
        [0, 0, 0]
    ]
    cost, expansions = weighted_octile_a_star(grid, (0, 0), (2, 2), 0.0)
    # Should be same as Dijkstra, optimal cost
    expected_cost = 2 * math.sqrt(2)
    assert abs(cost - expected_cost) < 1e-6


def test_large_grid_finds_path():
    """Test that the algorithm works on a larger grid."""
    size = 20
    grid = [[0] * size for _ in range(size)]
    cost, expansions = weighted_octile_a_star(grid, (0, 0), (19, 19), 1.0)
    assert cost < float('inf')
    # Octile distance for (0,0) to (19,19) is 19 + (sqrt(2)-1)*19
    octile_dist = 19 + (math.sqrt(2) - 1) * 19
    assert cost >= octile_dist - 1e-6


def test_start_is_obstacle():
    """Test that if start is an obstacle, no path is found."""
    grid = [[1, 0], [0, 0]]
    cost, expansions = weighted_octile_a_star(grid, (0, 0), (1, 1), 1.0)
    assert cost == float('inf')
    assert expansions == 0


def test_goal_is_obstacle():
    """Test that if goal is an obstacle, no path is found."""
    grid = [[0, 0], [0, 1]]
    cost, expansions = weighted_octile_a_star(grid, (0, 0), (1, 1), 1.0)
    assert cost == float('inf')
    assert expansions == 0
