import math
import pytest
import config
from core import COST_STRAIGHT, COST_DIAGONAL, generate_obstacle_grid, search_grid

def test_cost_constants():
    """Verify cost constants match the mathematical definitions."""
    assert COST_STRAIGHT == 1.0
    assert math.isclose(COST_DIAGONAL, math.sqrt(2.0), rel_tol=1e-09)

def test_grid_shape_and_type():
    """Verify the grid has the correct shape and element types."""
    size = 10
    grid = generate_obstacle_grid(size=size, density=0.5, seed=42)
    assert isinstance(grid, list)
    assert len(grid) == size
    for row in grid:
        assert isinstance(row, list)
        assert len(row) == size
        for cell in row:
            assert isinstance(cell, int)
            assert cell in (0, 1)

def test_grid_boundaries_are_free():
    """Verify top row and rightmost column are always free (0)."""
    size = 20
    grid = generate_obstacle_grid(size=size, density=0.7, seed=123)
    for col in range(size):
        assert grid[0][col] == 0
    for row in range(size):
        assert grid[row][size - 1] == 0

def test_grid_determinism():
    """Verify that the same seed produces identical grids."""
    size = 15
    seed = 999
    grid1 = generate_obstacle_grid(size=size, density=0.3, seed=seed)
    grid2 = generate_obstacle_grid(size=size, density=0.3, seed=seed)
    for r in range(size):
        for c in range(size):
            assert grid1[r][c] == grid2[r][c]

def test_grid_different_seeds_differ():
    """Verify that different seeds likely produce different grids."""
    size = 20
    grid1 = generate_obstacle_grid(size=size, density=0.5, seed=1)
    grid2 = generate_obstacle_grid(size=size, density=0.5, seed=2)
    diff_count = 0
    for r in range(size):
        for c in range(size):
            if grid1[r][c] != grid2[r][c]:
                diff_count += 1
    assert diff_count > 0

def test_grid_density_zero():
    """Verify that density 0 results in an empty grid (all 0s)."""
    size = 10
    grid = generate_obstacle_grid(size=size, density=0.0, seed=5)
    for r in range(size):
        for c in range(size):
            assert grid[r][c] == 0

def test_search_straight_line_cost():
    """Verify cost for a straight line path on an empty grid."""
    size = 5
    grid = generate_obstacle_grid(size=size, density=0.0, seed=1)
    cost, expanded = search_grid(grid, (0, 0), (0, 2))
    assert math.isclose(cost, 2.0 * COST_STRAIGHT, rel_tol=1e-09)
    assert isinstance(expanded, int)
    assert expanded > 0

def test_search_diagonal_cost():
    """Verify cost for a diagonal path on an empty grid."""
    size = 5
    grid = generate_obstacle_grid(size=size, density=0.0, seed=1)
    cost, expanded = search_grid(grid, (0, 0), (1, 1))
    assert math.isclose(cost, COST_DIAGONAL, rel_tol=1e-09)
    assert isinstance(expanded, int)
    assert expanded > 0

def test_search_optimality_vs_dijkstra():
    """Verify that the found path cost is optimal (matches known shortest path)."""
    grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    cost, _ = search_grid(grid, (0, 0), (2, 2))
    expected_cost = 2.0 * COST_DIAGONAL
    assert math.isclose(cost, expected_cost, rel_tol=1e-09)

def test_search_unreachable_goal():
    """Verify that an isolated goal returns inf cost and finite expansion count."""
    grid = [[0, 1], [1, 1]]
    cost, expanded = search_grid(grid, (0, 0), (1, 1))
    assert math.isinf(cost)
    assert isinstance(expanded, int)
    assert expanded >= 0

def test_search_start_obstacle():
    """Verify that starting on an obstacle returns inf and 0."""
    grid = [[1, 0], [0, 0]]
    cost, expanded = search_grid(grid, (0, 0), (0, 1))
    assert math.isinf(cost)
    assert expanded == 0

def test_search_goal_obstacle():
    """Verify that goal on an obstacle returns inf and 0."""
    grid = [[0, 0], [0, 1]]
    cost, expanded = search_grid(grid, (0, 0), (1, 1))
    assert math.isinf(cost)
    assert expanded == 0

def test_search_same_start_and_goal():
    """Verify cost is 0 if start == goal and cell is free."""
    grid = [[0, 0], [0, 0]]
    cost, expanded = search_grid(grid, (1, 1), (1, 1))
    assert cost == 0.0
    assert isinstance(expanded, int)
    assert expanded >= 0

def test_search_large_grid_performance():
    """Smoke test to ensure search completes on a larger grid quickly."""
    size = 50
    grid = generate_obstacle_grid(size=size, density=0.3, seed=42)
    start = (0, 0)
    goal = (size - 1, size - 1)
    cost, expanded = search_grid(grid, start, goal)
    assert math.isfinite(cost)
    assert expanded > 0
