import pytest
import numpy as np
from grid_env import generate_grid, find_start_goal


def test_generate_grid_deterministic():
    g1 = generate_grid(size=10, density=0.3, seed=42)
    g2 = generate_grid(size=10, density=0.3, seed=42)
    assert g1 == g2


def test_generate_grid_returns_list_of_lists():
    grid = generate_grid(size=10, density=0.3, seed=42)
    assert isinstance(grid, list)
    assert isinstance(grid[0], list)
    for row in grid:
        for cell in row:
            assert isinstance(cell, int)


def test_generate_grid_shape():
    n = 8
    grid = generate_grid(size=n, density=0.3, seed=42)
    assert len(grid) == n
    for row in grid:
        assert len(row) == n


def test_generate_grid_binary_values():
    grid = generate_grid(size=10, density=0.3, seed=42)
    for row in grid:
        for cell in row:
            assert cell in (0, 1)


def test_generate_grid_has_obstacles():
    grid = generate_grid(size=15, density=0.3, seed=42)
    flat = [cell for row in grid for cell in row]
    assert sum(flat) > 0, "Grid should contain at least one obstacle at nonzero density"


def test_generate_grid_different_seeds():
    g1 = generate_grid(size=10, density=0.3, seed=42)
    g2 = generate_grid(size=10, density=0.3, seed=99)
    assert g1 != g2


def test_find_start_goal_returns_tuples():
    grid = generate_grid(size=5, density=0.2, seed=42)
    start, goal = find_start_goal(grid)
    assert isinstance(start, tuple)
    assert isinstance(goal, tuple)
    assert len(start) == 2
    assert len(goal) == 2
    assert all(isinstance(v, int) for v in start)
    assert all(isinstance(v, int) for v in goal)


def test_find_start_goal_start_in_top_left():
    grid = generate_grid(size=10, density=0.2, seed=42)
    start, _ = find_start_goal(grid)
    assert start[0] == 0, "Start row should be 0 (top row is free)"
    assert start[1] == 0, "Start col should be 0 (top-left region)"


def test_find_start_goal_goal_in_bottom_right():
    grid = generate_grid(size=10, density=0.2, seed=42)
    _, goal = find_start_goal(grid)
    assert goal[0] == grid.__len__() - 1, "Goal should be in last row"
    assert goal[1] == len(grid[0]) - 1, "Goal should be in last column"


def test_find_start_goal_cells_are_free():
    grid = generate_grid(size=10, density=0.3, seed=42)
    start, goal = find_start_goal(grid)
    assert grid[start[0]][start[1]] == 0, "Start cell must be free"
    assert grid[goal[0]][goal[1]] == 0, "Goal cell must be free"


def test_find_start_goal_raises_on_empty_grid():
    grid = [[1, 1], [1, 1]]
    with pytest.raises(ValueError):
        find_start_goal(grid)


def test_find_start_goal_correct_first_free():
    grid = [
        [1, 0, 0],
        [0, 1, 0],
        [0, 0, 1],
    ]
    start, goal = find_start_goal(grid)
    assert start == (0, 1), "First free cell in row-major order"
    assert goal == (2, 1), "Last free cell in row-major order"
