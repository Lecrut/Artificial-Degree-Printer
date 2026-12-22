import numpy as np
import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from grid import FREE, OBSTACLE, SQRT2, octile_distance, generate_grid
from weighted_astar import weighted_astar_search

def test_weighted_astar_straight_line_path():
    """Start == goal: path is [(start,)], cost is 0.0."""
    grid = [[FREE] * 3 for _ in range(3)]
    cost, expanded, path = weighted_astar_search(grid, (1, 1), (1, 1), 1.0)
    assert cost == 0.0
    assert path == [(1, 1)]
    assert expanded >= 1

def test_weighted_astar_finds_path_on_clear_grid():
    """An obstacle-free grid has a valid path between any two free cells."""
    grid = [[FREE] * 5 for _ in range(5)]
    cost, expanded, path = weighted_astar_search(grid, (0, 0), (4, 4), 1.0)
    assert cost > 0.0
    assert len(path) >= 2
    assert path[0] == (0, 0)
    assert path[-1] == (4, 4)
    assert expanded >= 1

def test_weighted_astar_inadmissible_cost_bounded():
    """With weight > 1 the cost may exceed optimal but is bounded by weight * optimal."""
    size = 8
    grid = generate_grid(size, 0.2, seed=123)
    start = (0, 0)
    goal = (size - 1, size - 1)
    grid[start[0]][start[1]] = FREE
    grid[goal[0]][goal[1]] = FREE
    weight = 2.0
    cost_w, _, path_w = weighted_astar_search(grid, start, goal, weight)
    cost_1, _, _ = weighted_astar_search(grid, start, goal, 1.0)
    if cost_1 < float('inf'):
        assert path_w[0] == start
        assert path_w[-1] == goal
        assert cost_w >= cost_1 - 1e-09
        assert cost_w <= weight * cost_1 + 1e-09

def test_weighted_astar_unreachable_goal():
    """Goal completely surrounded by obstacles: returns (inf, expanded, [])."""
    grid = [[FREE] * 5 for _ in range(5)]
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]:
        grid[2 + dr][2 + dc] = OBSTACLE
    grid[2][2] = OBSTACLE
    cost, expanded, path = weighted_astar_search(grid, (0, 0), (2, 2), 1.0)
    assert cost == float('inf')
    assert path == []
    assert expanded >= 0

def test_weighted_astar_determinism():
    """Same inputs produce identical outputs."""
    grid = generate_grid(6, 0.15, seed=7)
    start = (0, 0)
    goal = (5, 5)
    grid[start[0]][start[1]] = FREE
    grid[goal[0]][goal[1]] = FREE
    result1 = weighted_astar_search(grid, start, goal, 1.5)
    result2 = weighted_astar_search(grid, start, goal, 1.5)
    assert result1 == result2

def test_weighted_astar_expanded_nodes_positive():
    """expanded_nodes is always >= 1."""
    grid = [[FREE] * 3 for _ in range(3)]
    cost, expanded, path = weighted_astar_search(grid, (0, 0), (2, 2), 1.0)
    assert expanded >= 1

def test_weighted_astar_path_valid_on_generated_grid():
    """Path found on a generated grid with obstacles is valid (all cells free, contiguous)."""
    size = 10
    grid = generate_grid(size, 0.3, seed=99)
    start = (0, 0)
    goal = (size - 1, size - 1)
    grid[start[0]][start[1]] = FREE
    grid[goal[0]][goal[1]] = FREE
    cost, expanded, path = weighted_astar_search(grid, start, goal, 1.0)
    if cost < float('inf'):
        assert path[0] == start
        assert path[-1] == goal
        for r, c in path:
            assert 0 <= r < size
            assert 0 <= c < size
            assert grid[r][c] == FREE
        for i in range(len(path) - 1):
            dr = abs(path[i + 1][0] - path[i][0])
            dc = abs(path[i + 1][1] - path[i][1])
            assert dr <= 1 and dc <= 1 and (dr + dc > 0)
