import pytest
import numpy as np
from grid import FREE, OBSTACLE, SQRT2, generate_grid, octile_distance

def test_free_constant_is_zero():
    assert FREE == 0

def test_obstacle_constant_is_one():
    assert OBSTACLE == 1

def test_sqrt2_value():
    assert abs(SQRT2 - np.sqrt(2.0)) < 1e-12

def test_octile_same_position():
    assert octile_distance(3, 3, 3, 3) == pytest.approx(0.0)

def test_octile_horizontal():
    assert octile_distance(0, 0, 0, 5) == pytest.approx(5.0)

def test_octile_vertical():
    assert octile_distance(0, 0, 7, 0) == pytest.approx(7.0)

def test_octile_diagonal():
    expected = 3 + (np.sqrt(2) - 1) * 3
    assert octile_distance(1, 1, 4, 4) == pytest.approx(expected)

def test_octile_asymmetric():
    expected = 5 + (np.sqrt(2) - 1) * 2
    assert octile_distance(0, 0, 5, 2) == pytest.approx(expected)

def test_octile_symmetry():
    d1 = octile_distance(2, 3, 8, 7)
    d2 = octile_distance(8, 7, 2, 3)
    assert d1 == pytest.approx(d2)

def test_octile_non_negative():
    assert octile_distance(10, 20, 3, 7) >= 0.0

def test_generate_grid_returns_list_of_lists():
    grid = generate_grid(5, 0.2, seed=42)
    assert isinstance(grid, list)
    assert all(isinstance(row, list) for row in grid)

def test_generate_grid_correct_dimensions():
    size = 10
    grid = generate_grid(size, 0.3, seed=1)
    assert len(grid) == size
    assert all(len(row) == size for row in grid)

def test_generate_grid_cells_are_free_or_obstacle():
    grid = generate_grid(8, 0.4, seed=7)
    for row in grid:
        for cell in row:
            assert cell in (FREE, OBSTACLE)

def test_generate_grid_start_and_goal_are_free():
    size = 12
    grid = generate_grid(size, 0.5, seed=99)
    assert grid[0][0] == FREE
    assert grid[size - 1][size - 1] == FREE

def test_generate_grid_deterministic():
    g1 = generate_grid(9, 0.3, seed=123)
    g2 = generate_grid(9, 0.3, seed=123)
    assert g1 == g2

def test_generate_grid_different_seeds_differ():
    g1 = generate_grid(10, 0.4, seed=1)
    g2 = generate_grid(10, 0.4, seed=2)
    assert g1 != g2

def test_generate_grid_zero_density_all_free():
    size = 7
    grid = generate_grid(size, 0.0, seed=5)
    for row in grid:
        for cell in row:
            assert cell == FREE

def test_generate_grid_high_density_mostly_obstacles():
    size = 10
    grid = generate_grid(size, 0.9, seed=10)
    assert grid[0][0] == FREE
    assert grid[size - 1][size - 1] == FREE
    obstacle_count = sum(cell == OBSTACLE for row in grid for cell in row)
    free_count = size * size - obstacle_count
    assert free_count > obstacle_count

def test_generate_grid_edge_size_one():
    grid = generate_grid(1, 0.5, seed=0)
    assert isinstance(grid, list)
    assert len(grid) == 1
    assert grid[0][0] == FREE

def test_generate_grid_edge_size_zero():
    grid = generate_grid(0, 0.3, seed=0)
    assert isinstance(grid, list)
    assert len(grid) == 1
    assert grid[0] == []

def test_generate_grid_negative_size():
    grid = generate_grid(-3, 0.3, seed=0)
    assert isinstance(grid, list)
    assert len(grid) == 1
    assert grid[0] == []

def test_generate_grid_obstacle_count_scales_with_density():
    size = 20
    low = generate_grid(size, 0.1, seed=55)
    high = generate_grid(size, 0.6, seed=55)
    low_count = sum(cell == OBSTACLE for row in low for cell in row)
    high_count = sum(cell == OBSTACLE for row in high for cell in row)
    assert high_count > low_count

def test_generate_grid_path_exists():
    grid = generate_grid(15, 0.3, seed=42)
    from collections import deque
    size = len(grid)
    visited = {(0, 0)}
    queue = deque([(0, 0)])
    found = False
    while queue:
        r, c = queue.popleft()
        if (r, c) == (size - 1, size - 1):
            found = True
            break
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]:
            nr, nc = (r + dr, c + dc)
            if 0 <= nr < size and 0 <= nc < size and (nr, nc) not in visited and grid[nr][nc] == FREE:
                visited.add((nr, nc))
                queue.append((nr, nc))
    assert found
