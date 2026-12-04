import math
import numpy as np
import pytest
from core import DIAGONAL_COST, generate_obstacle_grid, search_grid

def test_diagonal_cost_value():
    """Test that DIAGONAL_COST is approximately sqrt(2)."""
    assert math.isclose(DIAGONAL_COST, math.sqrt(2), rel_tol=1e-09)

def test_generate_obstacle_grid_shape():
    """Test that the grid has the correct shape and type."""
    size = 10
    density = 0.1
    seed = 42
    grid = generate_obstacle_grid(size, density, seed)
    assert len(grid) == size
    for row in grid:
        assert len(row) == size
    for row in grid:
        for cell in row:
            assert cell in [0, 1]

def test_generate_obstacle_grid_deterministic():
    """Test that the grid generation is deterministic with the same seed."""
    size = 5
    density = 0.2
    seed = 123
    grid1 = generate_obstacle_grid(size, density, seed)
    grid2 = generate_obstacle_grid(size, density, seed)
    assert grid1 == grid2

def test_generate_obstacle_grid_start_goal_free():
    """Test that the start and goal cells are always free."""
    for seed in [0, 1, 42, 999]:
        size = 8
        density = 0.5
        grid = generate_obstacle_grid(size, density, seed)
        assert grid[0][0] == 0
        assert grid[size - 1][size - 1] == 0

def test_search_grid_simple_path():
    """Test search on a grid with a direct path."""
    grid = [[0 for _ in range(5)] for _ in range(5)]
    start = (0, 0)
    goal = (4, 4)
    cost, expanded = search_grid(grid, start, goal)
    expected_cost = 4 * math.sqrt(2)
    assert math.isclose(cost, expected_cost, rel_tol=1e-05)
    assert expanded > 0

def test_search_grid_blocked():
    """Test search when no path exists."""
    size = 5
    grid = [[0 for _ in range(size)] for _ in range(size)]
    grid[0][1] = 1
    grid[1][0] = 1
    grid[1][1] = 1
    start = (0, 0)
    goal = (4, 4)
    cost, expanded = search_grid(grid, start, goal)
    assert cost == math.inf
    assert expanded >= 1

def test_search_grid_no_start_no_goal():
    """Test that if start or goal are obstacles, no path is found."""
    size = 5
    grid = [[0 for _ in range(size)] for _ in range(size)]
    grid[0][0] = 1
    grid[0][1] = 1
    grid[1][0] = 1
    grid[1][1] = 1
    start = (0, 0)
    goal = (4, 4)
    cost, _ = search_grid(grid, start, goal)
    assert cost == math.inf
    grid = [[0 for _ in range(size)] for _ in range(size)]
    grid[4][4] = 1
    grid[3][3] = 1
    grid[3][4] = 1
    grid[4][3] = 1
    start = (0, 0)
    goal = (4, 4)
    cost, _ = search_grid(grid, start, goal)
    assert cost == math.inf

def test_search_grid_expanded_nodes_positive():
    """Test that expanded_nodes is always positive when search is performed."""
    grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    start = (0, 0)
    goal = (2, 2)
    cost, expanded = search_grid(grid, start, goal)
    assert expanded > 0

def test_search_grid_path_cost_optimal():
    """Test that the found path cost is optimal (shortest path)."""
    grid = [[0, 1, 0], [0, 0, 0], [0, 1, 0]]
    start = (0, 0)
    goal = (2, 2)
    cost, _ = search_grid(grid, start, goal)
    expected_cost = 2 * math.sqrt(2)
    assert math.isclose(cost, expected_cost, rel_tol=1e-05)
