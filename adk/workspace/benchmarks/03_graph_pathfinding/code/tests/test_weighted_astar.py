import math

import numpy as np
import pytest

from weighted_astar import compute_path_cost, octile_distance, weighted_astar

SQRT2 = math.sqrt(2)


class TestOctileDistance:
    def test_identical_coordinates_returns_zero(self):
        assert octile_distance(3, 5, 3, 5) == 0.0

    def test_straight_horizontal(self):
        d = octile_distance(0, 0, 0, 5)
        assert d == pytest.approx(5.0)

    def test_straight_vertical(self):
        d = octile_distance(0, 0, 4, 0)
        assert d == pytest.approx(4.0)

    def test_pure_diagonal(self):
        d = octile_distance(0, 0, 5, 5)
        assert d == pytest.approx(5 * SQRT2)

    def test_mixed_displacement(self):
        dr, dc = 3, 5
        d = octile_distance(1, 2, 4, 7)
        expected = max(dr, dc) + (SQRT2 - 1) * min(dr, dc)
        assert d == pytest.approx(expected)

    def test_symmetry(self):
        assert octile_distance(1, 2, 7, 9) == pytest.approx(octile_distance(7, 9, 1, 2))

    def test_non_negative(self):
        for r1, c1, r2, c2 in [(0, 0, 3, 4), (10, 10, 5, 5), (2, 3, 2, 3)]:
            assert octile_distance(r1, c1, r2, c2) >= 0.0

    def test_returns_float(self):
        assert isinstance(octile_distance(0, 0, 1, 1), float)


class TestComputePathCost:
    def test_single_node_returns_zero(self):
        grid = [[0]]
        assert compute_path_cost(grid, [(0, 0)]) == pytest.approx(0.0)

    def test_all_straight_steps(self):
        grid = [[0, 0, 0], [0, 0, 0]]
        path = [(0, 0), (0, 1), (0, 2)]
        assert compute_path_cost(grid, path) == pytest.approx(2.0)

    def test_all_diagonal_steps(self):
        grid = [[0, 0], [0, 0]]
        path = [(0, 0), (1, 1)]
        assert compute_path_cost(grid, path) == pytest.approx(SQRT2)

    def test_mixed_straight_and_diagonal(self):
        grid = [[0] * 3 for _ in range(3)]
        path = [(0, 0), (1, 1), (1, 2)]
        assert compute_path_cost(grid, path) == pytest.approx(SQRT2 + 1.0)

    def test_returns_float(self):
        grid = [[0, 0]]
        assert isinstance(compute_path_cost(grid, [(0, 0), (0, 1)]), float)


class TestWeightedAstar:
    def test_start_equals_goal(self):
        grid = [[0, 0], [0, 0]]
        cost, expanded, path = weighted_astar(grid, (0, 0), (0, 0), 1.0)
        assert cost == pytest.approx(0.0)
        assert expanded == 1
        assert path == [(0, 0)]

    def test_epsilon_one_finds_optimal_straight_path(self):
        grid = [[0] * 4 for _ in range(3)]
        cost, expanded, path = weighted_astar(grid, (0, 0), (2, 3), 1.0)
        dr, dc = 2, 3
        expected = max(dr, dc) + (SQRT2 - 1) * min(dr, dc)
        assert cost == pytest.approx(expected)
        assert path[0] == (0, 0)
        assert path[-1] == (2, 3)
        assert expanded >= 1

    def test_expanded_count_positive_on_clear_grid(self):
        grid = [[0] * 4 for _ in range(3)]
        _, expanded, _ = weighted_astar(grid, (0, 0), (2, 3), 1.0)
        assert expanded > 0

    def test_goal_unreachable_by_obstacles(self):
        grid = [[0, 1, 0], [0, 1, 0], [0, 1, 0]]
        cost, expanded, path = weighted_astar(grid, (0, 0), (0, 2), 1.0)
        assert math.isinf(cost)
        assert expanded == -1
        assert path == []

    def test_start_is_obstacle(self):
        grid = [[1, 0], [0, 0]]
        cost, expanded, path = weighted_astar(grid, (0, 0), (1, 1), 1.0)
        assert math.isinf(cost)
        assert expanded == -1
        assert path == []

    def test_goal_is_obstacle(self):
        grid = [[0, 1], [0, 0]]
        cost, expanded, path = weighted_astar(grid, (0, 0), (0, 1), 1.0)
        assert math.isinf(cost)
        assert expanded == -1
        assert path == []

    def test_epsilon_one_fewer_expanded_than_epsilon_large(self):
        rng = np.random.default_rng(42)
        size = 15
        grid = [[0] * size for _ in range(size)]
        for i in range(25):
            r = int(rng.integers(0, size))
            c = int(rng.integers(0, size))
            grid[r][c] = 1
        grid[0][0] = 0
        grid[size - 1][size - 1] = 0
        _, exp_opt, _ = weighted_astar(grid, (0, 0), (size - 1, size - 1), 1.0)
        _, exp_w, _ = weighted_astar(grid, (0, 0), (size - 1, size - 1), 2.0)
        assert exp_w <= exp_opt

    def test_higher_epsilon_yields_no_longer_path(self):
        rng = np.random.default_rng(42)
        size = 15
        grid = [[0] * size for _ in range(size)]
        for i in range(25):
            r = int(rng.integers(0, size))
            c = int(rng.integers(0, size))
            grid[r][c] = 1
        grid[0][0] = 0
        grid[size - 1][size - 1] = 0
        cost_opt, _, _ = weighted_astar(grid, (0, 0), (size - 1, size - 1), 1.0)
        cost_w, _, _ = weighted_astar(grid, (0, 0), (size - 1, size - 1), 5.0)
        assert cost_w <= 5.0 * cost_opt + 1e-9

    def test_path_consecutive_adjacent(self):
        grid = [[0] * 5 for _ in range(5)]
        _, _, path = weighted_astar(grid, (0, 0), (4, 4), 1.0)
        for (r1, c1), (r2, c2) in zip(path[:-1], path[1:]):
            dr = abs(r2 - r1)
            dc = abs(c2 - c1)
            assert 1 <= dr <= 1
            assert 1 <= dc <= 1

    def test_path_cost_matches_compute_path_cost(self):
        grid = [[0] * 5 for _ in range(5)]
        cost, _, path = weighted_astar(grid, (0, 0), (3, 4), 1.0)
        assert cost == pytest.approx(compute_path_cost(grid, path))

    def test_avoids_obstacles(self):
        grid = [[0, 0, 0], [1, 1, 0], [0, 0, 0]]
        _, _, path = weighted_astar(grid, (0, 0), (0, 2), 1.0)
        for r, c in path:
            assert grid[r][c] == 0

    def test_diagonal_shortcut_on_open_grid(self):
        grid = [[0, 0], [0, 0]]
        cost, _, path = weighted_astar(grid, (0, 0), (1, 1), 1.0)
        assert cost == pytest.approx(SQRT2)
        assert len(path) == 2

    def test_return_types(self):
        grid = [[0, 0], [0, 0]]
        result = weighted_astar(grid, (0, 0), (1, 1), 1.0)
        assert isinstance(result, tuple)
        assert len(result) == 3
        cost, expanded, path = result
        assert isinstance(cost, float)
        assert isinstance(expanded, int)
        assert isinstance(path, list)

    def test_single_cell_grid(self):
        grid = [[0]]
        cost, expanded, path = weighted_astar(grid, (0, 0), (0, 0), 1.0)
        assert cost == pytest.approx(0.0)
        assert expanded == 1
        assert path == [(0, 0)]
