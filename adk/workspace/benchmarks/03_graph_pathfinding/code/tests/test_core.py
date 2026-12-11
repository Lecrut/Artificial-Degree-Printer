import math

import numpy as np
import pytest

from core import generate_obstacle_grid, search_grid, shortest_path_cost

_SQRT2 = math.sqrt(2)


class TestGenerateObstacleGrid:
    def test_grid_dimensions_and_values(self):
        grid = generate_obstacle_grid(size=10, density=0.3, seed=42)
        assert isinstance(grid, list)
        assert len(grid) == 10
        for row in grid:
            assert isinstance(row, list)
            assert len(row) == 10
            for cell in row:
                assert isinstance(cell, int)
                assert cell in (0, 1)

    def test_start_and_goal_always_free(self):
        for density in [0.0, 0.5, 0.9, 1.0]:
            size = 12
            grid = generate_obstacle_grid(size=size, density=density, seed=7)
            assert grid[0][0] == 0, f"Start cell must be free at density={density}"
            assert grid[size - 1][size - 1] == 0, f"Goal cell must be free at density={density}"

    def test_determinism_same_seed(self):
        grid_a = generate_obstacle_grid(size=20, density=0.25, seed=123)
        grid_b = generate_obstacle_grid(size=20, density=0.25, seed=123)
        assert np.array_equal(np.array(grid_a), np.array(grid_b))

    def test_different_seed_different_grid(self):
        grid_a = generate_obstacle_grid(size=20, density=0.3, seed=1)
        grid_b = generate_obstacle_grid(size=20, density=0.3, seed=2)
        assert not np.array_equal(np.array(grid_a), np.array(grid_b))

    def test_density_approximately_respected(self):
        size = 50
        density = 0.3
        grid = generate_obstacle_grid(size=size, density=density, seed=99)
        flat = [cell for row in grid for cell in row]
        obstacle_fraction = sum(flat) / len(flat)
        assert abs(obstacle_fraction - density) < 0.1

    def test_zero_density_all_free(self):
        size = 15
        grid = generate_obstacle_grid(size=size, density=0.0, seed=5)
        assert all(cell == 0 for row in grid for cell in row)

    def test_full_density_only_start_goal_free(self):
        size = 8
        grid = generate_obstacle_grid(size=size, density=1.0, seed=3)
        for r in range(size):
            for c in range(size):
                if (r, c) == (0, 0) or (r, c) == (size - 1, size - 1):
                    assert grid[r][c] == 0
                else:
                    assert grid[r][c] == 1


class TestSearchGrid:
    def test_start_equals_goal(self):
        grid = [[0, 0], [0, 0]]
        cost, expansions = search_grid(grid, (0, 0), (0, 0))
        assert cost == 0.0
        assert expansions == 1

    def test_straight_line_horizontal(self):
        grid = [[0] * 5 for _ in range(5)]
        cost, exp = search_grid(grid, (0, 0), (0, 4))
        assert math.isclose(cost, 4.0, rel_tol=1e-9)
        assert exp >= 1

    def test_straight_line_vertical(self):
        grid = [[0] * 5 for _ in range(5)]
        cost, exp = search_grid(grid, (0, 0), (4, 0))
        assert math.isclose(cost, 4.0, rel_tol=1e-9)
        assert exp >= 1

    def test_diagonal_no_obstacles(self):
        size = 5
        grid = [[0] * size for _ in range(size)]
        cost, exp = search_grid(grid, (0, 0), (4, 4))
        expected = 4.0 * _SQRT2
        assert math.isclose(cost, expected, rel_tol=1e-9)
        assert exp >= 1

    def test_mixed_straight_and_diagonal(self):
        grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        cost, exp = search_grid(grid, (0, 0), (2, 1))
        expected = _SQRT2 + 1.0
        assert math.isclose(cost, expected, rel_tol=1e-9)

    def test_path_around_obstacle(self):
        grid = [
            [0, 0, 0],
            [1, 1, 0],
            [0, 0, 0],
        ]
        cost, exp = search_grid(grid, (0, 0), (2, 0))
        assert math.isfinite(cost)
        assert cost < math.inf
        assert exp >= 1

    def test_start_is_obstacle(self):
        grid = [
            [1, 0],
            [0, 0],
        ]
        cost, exp = search_grid(grid, (0, 0), (1, 1))
        assert cost == math.inf
        assert exp == 0

    def test_goal_is_obstacle(self):
        grid = [
            [0, 0],
            [0, 1],
        ]
        cost, exp = search_grid(grid, (0, 0), (1, 1))
        assert cost == math.inf
        assert exp == 0

    def test_unreachable_goal(self):
        grid = [
            [0, 1, 0],
            [0, 1, 0],
            [0, 1, 0],
        ]
        cost, exp = search_grid(grid, (0, 0), (0, 2))
        assert cost == math.inf

    def test_expansions_count_includes_start(self):
        grid = [[0] * 3 for _ in range(3)]
        _, exp_empty = search_grid(grid, (0, 0), (0, 0))
        assert exp_empty == 1
        _, exp_path = search_grid(grid, (0, 0), (2, 2))
        assert exp_path > 1

    def test_single_cell_grid(self):
        grid = [[0]]
        cost, exp = search_grid(grid, (0, 0), (0, 0))
        assert cost == 0.0
        assert exp == 1

    def test_generated_grid_finds_path(self):
        grid = generate_obstacle_grid(size=10, density=0.1, seed=42)
        cost, exp = search_grid(grid, (0, 0), (9, 9))
        assert math.isfinite(cost)
        assert cost > 0
        assert exp >= 1

    def test_diagonal_cost_cheaper_than_two_straight(self):
        grid = [[0, 0], [0, 0]]
        cost, _ = search_grid(grid, (0, 0), (1, 1))
        assert cost < 2.0
        assert math.isclose(cost, _SQRT2, rel_tol=1e-9)


class TestShortestPathCost:
    def test_matches_search_grid_cost(self):
        grid = [
            [0, 0, 0],
            [0, 1, 0],
            [0, 0, 0],
        ]
        start, goal = (0, 0), (2, 2)
        search_cost, _ = search_grid(grid, start, goal)
        spc_cost = shortest_path_cost(grid, start, goal)
        assert math.isclose(spc_cost, search_cost, rel_tol=1e-9)

    def test_no_obstacles_diagonal(self):
        size = 5
        grid = [[0] * size for _ in range(size)]
        cost = shortest_path_cost(grid, (0, 0), (size - 1, size - 1))
        expected = (size - 1) * _SQRT2
        assert math.isclose(cost, expected, rel_tol=1e-9)

    def test_start_equals_goal(self):
        grid = [[0, 0], [0, 0]]
        cost = shortest_path_cost(grid, (1, 1), (1, 1))
        assert cost == 0.0

    def test_unreachable_returns_inf(self):
        grid = [
            [0, 1, 1],
            [1, 1, 0],
            [1, 1, 0],
        ]
        cost = shortest_path_cost(grid, (0, 0), (2, 2))
        assert cost == math.inf

    def test_generated_grid_returns_finite(self):
        grid = generate_obstacle_grid(size=15, density=0.05, seed=77)
        cost = shortest_path_cost(grid, (0, 0), (14, 14))
        assert math.isfinite(cost)
        assert cost > 0

    def test_straight_path_cost(self):
        grid = [[0] * 5 for _ in range(5)]
        cost = shortest_path_cost(grid, (0, 0), (0, 4))
        assert math.isclose(cost, 4.0, rel_tol=1e-9)

    def test_obstacle_aware_cost_higher_than_straight(self):
        grid = [
            [0, 1, 0],
            [0, 1, 0],
            [0, 0, 0],
        ]
        cost = shortest_path_cost(grid, (0, 0), (0, 2))
        assert cost > 2.0
        assert math.isfinite(cost)
