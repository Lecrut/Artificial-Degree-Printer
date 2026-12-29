import math
import numpy as np
import pytest
from weighted_astar import octile_distance, weighted_astar, STRAIGHT_COST, OBSTACLE_VALUE

class TestOctileDistance:
    """Tests for octile_distance."""

    def test_same_point_returns_zero(self):
        assert octile_distance((3, 4), (3, 4)) == 0.0

    def test_straight_horizontal(self):
        assert octile_distance((0, 0), (0, 5)) == pytest.approx(5.0)

    def test_straight_vertical(self):
        assert octile_distance((0, 0), (7, 0)) == pytest.approx(7.0)

    def test_pure_diagonal(self):
        dr = dc = 4
        expected = dr * math.sqrt(2)
        assert octile_distance((1, 1), (5, 5)) == pytest.approx(expected)

    def test_mixed_movement(self):
        expected = 3 + (math.sqrt(2) - 1) * 1
        assert octile_distance((0, 0), (3, 1)) == pytest.approx(expected)

    def test_symmetry(self):
        a = (2, 7)
        b = (9, 3)
        assert octile_distance(a, b) == pytest.approx(octile_distance(b, a))

    def test_non_negative(self):
        pairs = [((0, 0), (10, 0)), ((5, 5), (0, 0)), ((0, 0), (0, 0)), ((3, 8), (7, 2))]
        for a, b in pairs:
            assert octile_distance(a, b) >= 0.0

class TestConstants:
    """Tests for module-level constants."""

    def test_straight_cost_is_one(self):
        assert STRAIGHT_COST == 1

    def test_obstacle_value_is_one(self):
        assert OBSTACLE_VALUE == 1

class TestWeightedAstar:
    """Tests for weighted_astar."""

    def test_start_equals_goal(self):
        """If start == goal and passable, return (0.0, 1)."""
        grid = [[0, 0], [0, 0]]
        path_cost, expanded = weighted_astar(grid, (0, 0), (0, 0), 1.0)
        assert path_cost == 0.0
        assert expanded == 1

    def test_empty_grid_straight_path(self):
        """Simple 2x2 grid, straight horizontal move."""
        grid = [[0, 0], [0, 0]]
        path_cost, expanded = weighted_astar(grid, (0, 0), (0, 1), 1.0)
        assert path_cost == pytest.approx(1.0)
        assert expanded >= 1

    def test_empty_grid_diagonal_path(self):
        """Simple 2x2 grid, diagonal move."""
        grid = [[0, 0], [0, 0]]
        path_cost, expanded = weighted_astar(grid, (0, 0), (1, 1), 1.0)
        assert path_cost == pytest.approx(math.sqrt(2))
        assert expanded >= 1

    def test_finds_path_through_obstacle_gap(self):
        """A corridor exists through obstacles; algorithm should find it."""
        grid = [[0, 0, 0, 0, 0], [1, 1, 0, 1, 1], [0, 0, 0, 0, 0]]
        path_cost, expanded = weighted_astar(grid, (0, 0), (2, 4), 1.0)
        assert not math.isinf(path_cost)
        assert expanded >= 1
        h = octile_distance((0, 0), (2, 4))
        assert path_cost >= h - 1e-09

    def test_unreachable_goal_returns_inf(self):
        """Goal completely surrounded by obstacles."""
        grid = [[0, 1], [1, 0]]
        grid = [[0, 1, 1], [1, 1, 1], [1, 1, 0]]
        path_cost, expanded = weighted_astar(grid, (0, 0), (2, 2), 1.0)
        assert math.isinf(path_cost)
        assert expanded >= 1

    def test_weight_one_matches_dijkstra_optimality(self):
        """With weight=1.0, A* should find an optimal path."""
        grid = [[0] * 5 for _ in range(5)]
        path_cost, expanded = weighted_astar(grid, (0, 0), (4, 4), 1.0)
        optimal = 4 * math.sqrt(2)
        assert path_cost == pytest.approx(optimal, rel=1e-09)

    def test_higher_weight_may_expand_fewer_nodes(self):
        """On a larger open grid, weight > 1 should expand no more nodes than weight=1
        (A* with w>=1 is at least as efficient in expansions; this tests basic behavior)."""
        grid = [[0] * 10 for _ in range(10)]
        _, exp_w1 = weighted_astar(grid, (0, 0), (9, 9), 1.0)
        _, exp_w2 = weighted_astar(grid, (0, 0), (9, 9), 2.0)
        assert exp_w2 <= exp_w1

    def test_determinism_same_inputs_same_output(self):
        """Calling twice with the same inputs yields the same result."""
        grid = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
        r1 = weighted_astar(grid, (0, 0), (2, 2), 1.5)
        r2 = weighted_astar(grid, (0, 0), (2, 2), 1.5)
        assert r1[0] == pytest.approx(r2[0])
        assert r1[1] == r2[1]

    def test_path_cost_is_at_least_octile_distance(self):
        """The returned path cost must be >= octile distance (lower bound)."""
        grid = [[0] * 8 for _ in range(8)]
        grid[3][3] = 1
        path_cost, expanded = weighted_astar(grid, (0, 0), (7, 7), 1.5)
        h = octile_distance((0, 0), (7, 7))
        assert path_cost >= h - 1e-09

    def test_expanded_nodes_is_positive_integer(self):
        """Expanded count is a positive int when a path exists."""
        grid = [[0, 0], [0, 0]]
        path_cost, expanded = weighted_astar(grid, (0, 0), (1, 1), 1.2)
        assert isinstance(expanded, int)
        assert expanded >= 1

    def test_multi_step_path_cost(self):
        """A path of 3 straight steps right should cost 3."""
        grid = [[0, 0, 0, 0]]
        path_cost, expanded = weighted_astar(grid, (0, 0), (0, 3), 1.0)
        assert path_cost == pytest.approx(3.0)

    def test_larger_grid_with_obstacles(self):
        """Weighted A* on a grid with scattered obstacles still returns valid results."""
        size = 6
        grid = np.zeros((size, size), dtype=int).tolist()
        grid[2][1] = 1
        grid[2][2] = 1
        grid[4][3] = 1
        path_cost, expanded = weighted_astar(grid, (0, 0), (5, 5), 1.5)
        assert isinstance(expanded, int)
        assert expanded >= 1
        h = octile_distance((0, 0), (5, 5))
        if not math.isinf(path_cost):
            assert path_cost >= h - 1e-09
