import math
import pytest

import core
from core import generate_obstacle_grid, search_grid, DIAGONAL_COST

def test_diagonal_cost():
    """Test that DIAGONAL_COST is the correct square root of 2."""
    assert isinstance(DIAGONAL_COST, float)
    assert math.isclose(DIAGONAL_COST, math.sqrt(2), rel_tol=1e-9)

def test_generate_obstacle_grid_shape():
    """Test that the generated grid has the correct dimensions."""
    size = 10
    grid = generate_obstacle_grid(size=size, density=0.5, seed=42)
    assert isinstance(grid, list)
    assert len(grid) == size
    for row in grid:
        assert isinstance(row, list)
        assert len(row) == size

def test_generate_obstacle_grid_values():
    """Test that grid cells contain only 0s and 1s."""
    size = 10
    grid = generate_obstacle_grid(size=size, density=0.5, seed=42)
    for row in grid:
        for cell in row:
            assert cell in [0, 1]

def test_generate_obstacle_grid_boundaries():
    """Test that the top row and rightmost column are always free (0)."""
    size = 15
    grid = generate_obstacle_grid(size=size, density=0.8, seed=123)
    
    # Top row (index 0) must be free
    for col in range(size):
        assert grid[0][col] == 0
    
    # Rightmost column (index size-1) must be free
    for row in range(size):
        assert grid[row][size - 1] == 0

def test_generate_obstacle_grid_density_zero():
    """Test that density=0 results in no obstacles in the free area."""
    size = 10
    grid = generate_obstacle_grid(size=size, density=0.0, seed=42)
    for row in range(size):
        for col in range(size):
            # With density 0, no obstacles should be generated randomly
            assert grid[row][col] == 0

def test_generate_obstacle_grid_density_one():
    """Test that density=1 results in obstacles everywhere except boundaries."""
    size = 10
    grid = generate_obstacle_grid(size=size, density=1.0, seed=42)
    for row in range(size):
        for col in range(size):
            # Boundaries are forced to be 0
            if row == 0 or col == size - 1:
                assert grid[row][col] == 0
            else:
                assert grid[row][col] == 1

def test_generate_obstacle_grid_reproducibility():
    """Test that the same seed produces the same grid."""
    size = 10
    grid1 = generate_obstacle_grid(size=size, density=0.5, seed=42)
    grid2 = generate_obstacle_grid(size=size, density=0.5, seed=42)
    assert grid1 == grid2

def test_search_grid_empty_path():
    """Test searching when start and goal are the same."""
    grid = [[0, 0], [0, 0]]
    cost, expanded = search_grid(grid, (0, 0), (0, 0))
    assert cost == 0
    # Expansions can be 1 or 0 depending on implementation details, but must be non-negative
    assert expanded >= 0

def test_search_grid_straight_path():
    """Test a simple horizontal path."""
    #    0 0 0
    #    0 0 0
    #    0 0 0
    grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    cost, _ = search_grid(grid, (0, 0), (0, 2))
    # Path: (0,0) -> (0,1) -> (0,2). Cost = 1 + 1 = 2.
    assert math.isclose(cost, 2.0)

def test_search_grid_diagonal_path():
    """Test a diagonal path."""
    #    0 0 0
    #    0 0 0
    #    0 0 0
    grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    cost, _ = search_grid(grid, (0, 0), (1, 1))
    # Path: (0,0) -> (1,1). Cost = sqrt(2).
    assert math.isclose(cost, DIAGONAL_COST)

def test_search_grid_unreachable():
    """Test searching when the goal is unreachable due to obstacles."""
    #    0 1 0
    #    0 1 0
    #    0 1 0
    grid = [[0, 1, 0], [0, 1, 0], [0, 1, 0]]
    cost, _ = search_grid(grid, (0, 0), (0, 2))
    assert math.isinf(cost)

def test_search_grid_obstacle_block():
    """Test that the algorithm navigates around obstacles."""
    #    0 1 0
    #    0 0 0
    #    0 0 0
    grid = [[0, 1, 0], [0, 0, 0], [0, 0, 0]]
    cost, _ = search_grid(grid, (0, 0), (0, 2))
    # Direct path is blocked by (0,1).
    # Path 1: (0,0) -> (1,1) -> (0,2). Cost = sqrt(2) + sqrt(2) = 2*sqrt(2) ≈ 2.828
    # Path 2: (0,0) -> (1,0) -> (1,1) -> (1,2) -> (0,2). Cost = 1 + 1 + 1 + 1 = 4
    # Path 3: (0,0) -> (1,0) -> (2,0)... longer
    # The shortest path is indeed the diagonal one.
    expected_cost = 2 * DIAGONAL_COST
    assert math.isclose(cost, expected_cost)

def test_search_grid_large_grid():
    """Test searching on a larger grid to ensure stability."""
    size = 5
    grid = generate_obstacle_grid(size=size, density=0.1, seed=42)
    cost, expanded = search_grid(grid, (0, 0), (size - 1, size - 1))
    # Since top row and rightmost col are free, a path must exist along the boundary
    assert cost < float('inf')
    assert expanded > 0

def test_search_grid_cost_consistency():
    """Test that the cost matches the sum of steps for a known path."""
    # 5x5 empty grid
    size = 5
    grid = [[0]*size for _ in range(size)]
    start = (0, 0)
    goal = (4, 4)
    cost, _ = search_grid(grid, start, goal)
    
    # The optimal path in an 8-connected grid from (0,0) to (4,4) uses 4 diagonal steps.
    # Each diagonal step costs sqrt(2).
    # Total cost = 4 * sqrt(2)
    expected_cost = 4 * DIAGONAL_COST
    assert math.isclose(cost, expected_cost)
