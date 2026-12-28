import math
import pytest
import numpy as np
from baseline import count_expanding_search_grid
from parameters import NO_SOLUTION_SENTINEL, CARDINAL_COST, DIAGONAL_COST

def test_start_equals_goal():
    """Start equal to goal on any grid returns (0.0, 1)."""
    grid = [[0, 0], [0, 0]]
    pos = (0, 0)
    path_cost, expansion_count = count_expanding_search_grid(grid, pos, pos)
    assert path_cost == 0.0
    assert expansion_count == 1

def test_start_equals_goal_one_cell():
    """Single-cell grid, start == goal returns (0.0, 1)."""
    grid = [[0]]
    path_cost, expansion_count = count_expanding_search_grid(grid, (0, 0), (0, 0))
    assert path_cost == 0.0
    assert expansion_count == 1

def test_adjacent_cardinal():
    """Goal one cell right of start costs CARDINAL_COST (1.0)."""
    grid = [[0, 0], [0, 0]]
    path_cost, expansion_count = count_expanding_search_grid(grid, (0, 0), (0, 1))
    assert math.isclose(path_cost, CARDINAL_COST, rel_tol=1e-09)
    assert expansion_count >= 1

def test_adjacent_diagonal():
    """Goal one cell diagonally from start costs DIAGONAL_COST (sqrt(2))."""
    grid = [[0, 0], [0, 0]]
    path_cost, expansion_count = count_expanding_search_grid(grid, (0, 0), (1, 1))
    assert math.isclose(path_cost, DIAGONAL_COST, rel_tol=1e-09)
    assert expansion_count >= 1

def test_straight_line_path():
    """Optimal straight horizontal path cost equals (cols-1)*CARDINAL_COST."""
    grid = [[0, 0, 0, 0]]
    start = (0, 0)
    goal = (0, 3)
    path_cost, expansion_count = count_expanding_search_grid(grid, start, goal)
    expected = 3 * CARDINAL_COST
    assert path_cost != NO_SOLUTION_SENTINEL, 'path_cost should be a valid cost, not sentinel'
    assert math.isclose(path_cost, expected, rel_tol=1e-09)
    assert expansion_count >= 1

def test_obstacle_forces_longer_path():
    """A wall forces the path around, yielding higher cost than direct distance."""
    grid = [[0, 0, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]]
    start = (0, 0)
    goal = (3, 3)
    path_cost_blocked, _ = count_expanding_search_grid(grid, start, goal)
    grid_open = [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]]
    path_cost_open, _ = count_expanding_search_grid(grid_open, start, goal)
    assert path_cost_blocked != NO_SOLUTION_SENTINEL
    assert path_cost_open != NO_SOLUTION_SENTINEL
    assert path_cost_blocked > path_cost_open

def test_unreachable_goal():
    """When goal is completely enclosed by obstacles, path_cost is NO_SOLUTION_SENTINEL."""
    grid = [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 1, 1, 1], [0, 0, 1, 0, 1], [0, 0, 1, 1, 1]]
    start = (0, 0)
    goal = (3, 3)
    path_cost, expansion_count = count_expanding_search_grid(grid, start, goal)
    assert path_cost == NO_SOLUTION_SENTINEL
    assert expansion_count > 0

def test_return_types():
    """count_expanding_search_grid returns (float, int)."""
    grid = [[0, 0], [0, 0]]
    result = count_expanding_search_grid(grid, (0, 0), (1, 1))
    assert isinstance(result, tuple)
    assert len(result) == 2
    path_cost, expansion_count = result
    assert isinstance(path_cost, float)
    assert isinstance(expansion_count, int)

def test_expansion_count_positive():
    """Expansion count is at least 1 for any non-trivial query."""
    grid = [[0, 0], [0, 0]]
    _, expansion_count = count_expanding_search_grid(grid, (0, 0), (1, 1))
    assert expansion_count >= 1

def test_deterministic_results():
    """Calling the function twice with same inputs yields identical results."""
    grid = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
    start = (0, 0)
    goal = (2, 2)
    r1 = count_expanding_search_grid(grid, start, goal)
    r2 = count_expanding_search_grid(grid, start, goal)
    assert r1 == r2

def test_path_cost_optimality_straight_line():
    """For an unobstructed straight horizontal path the cost matches cardinal*distance."""
    grid = [[0, 0, 0, 0, 0]]
    start = (0, 0)
    goal = (0, 4)
    path_cost, _ = count_expanding_search_grid(grid, start, goal)
    expected = 4 * CARDINAL_COST
    assert path_cost != NO_SOLUTION_SENTINEL, 'path_cost should be a valid cost, not sentinel'
    assert math.isclose(path_cost, expected, rel_tol=1e-09)

def test_path_cost_optimality_diagonal():
    """For an unobstructed full diagonal the cost matches diagonal*(size-1)."""
    size = 5
    grid = [[0] * size for _ in range(size)]
    start = (0, 0)
    goal = (size - 1, size - 1)
    path_cost, _ = count_expanding_search_grid(grid, start, goal)
    expected = (size - 1) * DIAGONAL_COST
    assert math.isclose(path_cost, expected, rel_tol=1e-09)

def test_path_cost_known_mixed():
    """Manually verify cost for a small known case: (0,0)->(1,2) on open 2x3 grid.
    Optimal: (0,0)->(0,1)->(1,2) = cardinal + diagonal.
    """
    grid = [[0, 0, 0], [0, 0, 0]]
    start = (0, 0)
    goal = (1, 2)
    path_cost, _ = count_expanding_search_grid(grid, start, goal)
    expected = CARDINAL_COST + DIAGONAL_COST
    assert path_cost != NO_SOLUTION_SENTINEL, 'path_cost should be a valid cost, not sentinel'
    assert math.isclose(path_cost, expected, rel_tol=1e-09)
