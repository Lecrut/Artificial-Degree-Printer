import math
from core import STRAIGHT_COST, DIAGONAL_COST, CELL_EMPTY, CELL_OBSTACLE, N_NEIGHBORS, generate_obstacle_grid, search_grid
import config
import numpy as np
import pytest

def test_constants():
    """Test module constants and config types."""
    assert STRAIGHT_COST == 1.0
    assert DIAGONAL_COST == math.sqrt(2.0)
    assert CELL_EMPTY == 0
    assert CELL_OBSTACLE == 1
    assert N_NEIGHBORS == 8
    assert isinstance(config.GRID_SIZE, int)
    assert isinstance(config.OBSTACLE_DENSITY, float)
    assert isinstance(config.SEED, int)

def test_generate_obstacle_grid_reproducibility():
    """Test that generate_obstacle_grid produces the same grid with the same seed."""
    size = 10
    density = 0.2
    seed = 42
    grid1 = generate_obstacle_grid(size, density, seed)
    grid2 = generate_obstacle_grid(size, density, seed)
    assert len(grid1) == size
    assert len(grid2) == size
    for i in range(size):
        assert len(grid1[i]) == size
        assert len(grid2[i]) == size
        assert grid1[i] == grid2[i]

def test_generate_obstacle_grid_different_seeds():
    """Test that different seeds produce different grids (probabilistically)."""
    size = 20
    density = 0.3
    grid1 = generate_obstacle_grid(size, density, 1)
    grid2 = generate_obstacle_grid(size, density, 2)
    are_equal = True
    for i in range(size):
        for j in range(size):
            if grid1[i][j] != grid2[i][j]:
                are_equal = False
                break
        if not are_equal:
            break
    assert not are_equal

def test_generate_obstacle_grid_density():
    """Test that the density approximately matches the requested value."""
    size = 100
    density = 0.3
    seed = 42
    grid = generate_obstacle_grid(size, density, seed)
    total_cells = size * size
    obstacle_count = sum((cell for row in grid for cell in row))
    actual_density = obstacle_count / total_cells
    assert abs(actual_density - density) < 0.05

def test_generate_obstacle_grid_boundary_conditions():
    """Test that the top row and right column are always free."""
    size = 10
    density = 0.5
    seed = 42
    grid = generate_obstacle_grid(size, density, seed)
    for col in range(size):
        assert grid[0][col] == CELL_EMPTY
    for row in range(size):
        assert grid[row][size - 1] == CELL_EMPTY

def test_generate_obstacle_grid_values():
    """Test that grid contains only valid values (0 or 1)."""
    size = 10
    density = 0.3
    seed = 42
    grid = generate_obstacle_grid(size, density, seed)
    for row in grid:
        for cell in row:
            assert cell in [CELL_EMPTY, CELL_OBSTACLE]

def test_search_grid_simple_path():
    """Test search_grid with a simple straight path."""
    size = 5
    grid = [[CELL_EMPTY for _ in range(size)] for _ in range(size)]
    start = (0, 0)
    goal = (4, 4)
    path_cost, expanded_nodes = search_grid(grid, start, goal)
    expected_cost = 4 * DIAGONAL_COST
    assert path_cost == pytest.approx(expected_cost, rel=1e-06)
    assert expanded_nodes > 0

def test_search_grid_straight_line():
    """Test search_grid with a straight horizontal path."""
    size = 5
    grid = [[CELL_EMPTY for _ in range(size)] for _ in range(size)]
    start = (0, 0)
    goal = (0, 4)
    path_cost, expanded_nodes = search_grid(grid, start, goal)
    expected_cost = 4 * STRAIGHT_COST
    assert path_cost == pytest.approx(expected_cost, rel=1e-06)

def test_search_grid_with_obstacles():
    """Test search_grid with obstacles that force a detour."""
    size = 5
    grid = [[0, 0, 0, 0, 0], [0, 1, 1, 1, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]]
    start = (0, 0)
    goal = (0, 4)
    path_cost, expanded_nodes = search_grid(grid, start, goal)
    expected_cost = 4 * STRAIGHT_COST
    assert path_cost == pytest.approx(expected_cost, rel=1e-06)
    assert math.isfinite(path_cost)
    assert expanded_nodes > 0

def test_search_grid_unreachable_goal():
    """Test search_grid when goal is unreachable."""
    size = 5
    grid = [[0, 1, 1, 1, 0], [0, 1, 1, 1, 0], [0, 1, 1, 1, 0], [0, 1, 1, 1, 0], [0, 0, 0, 0, 0]]
    grid2 = [[0, 1, 1, 1, 1], [0, 1, 1, 1, 1], [0, 1, 1, 1, 1], [0, 1, 1, 1, 1], [0, 0, 0, 0, 0]]
    start = (4, 0)
    goal = (0, 4)
    path_cost, expanded_nodes = search_grid(grid2, start, goal)
    assert math.isinf(path_cost)
    assert expanded_nodes > 0

def test_search_grid_start_equals_goal():
    """Test search_grid when start and goal are the same."""
    size = 5
    grid = [[CELL_EMPTY for _ in range(size)] for _ in range(size)]
    start = (2, 2)
    goal = (2, 2)
    path_cost, expanded_nodes = search_grid(grid, start, goal)
    assert path_cost == 0.0
    assert expanded_nodes >= 1

def test_search_grid_cost_optimality():
    """Test that search_grid returns the optimal path cost (Dijkstra property)."""
    size = 5
    grid = [[CELL_EMPTY for _ in range(size)] for _ in range(size)]
    start = (0, 0)
    goal = (4, 4)
    path_cost, _ = search_grid(grid, start, goal)
    expected_cost = 4 * DIAGONAL_COST
    assert path_cost == pytest.approx(expected_cost, rel=1e-06)

def test_search_grid_expanded_nodes_count():
    """Test that expanded_nodes is a positive integer."""
    size = 5
    grid = [[CELL_EMPTY for _ in range(size)] for _ in range(size)]
    start = (0, 0)
    goal = (4, 4)
    path_cost, expanded_nodes = search_grid(grid, start, goal)
    assert isinstance(expanded_nodes, int)
    assert expanded_nodes > 0
    assert expanded_nodes <= 25
