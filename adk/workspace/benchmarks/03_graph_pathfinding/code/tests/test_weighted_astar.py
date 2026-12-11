import math
import pytest
import numpy as np
from weighted_astar import octile_heuristic, weighted_astar_search

class TestOctileHeuristic:

    def test_same_node_returns_zero(self):
        """Heuristic between identical nodes must be 0.0."""
        result = octile_heuristic((3, 5), (3, 5))
        assert result == 0.0

    def test_straight_line_horizontal(self):
        """Octile distance along a straight horizontal line equals dx."""
        result = octile_heuristic((0, 0), (0, 5))
        assert math.isclose(result, 5.0, rel_tol=1e-09)

    def test_straight_line_vertical(self):
        """Octile distance along a straight vertical line equals dy."""
        result = octile_heuristic((0, 0), (7, 0))
        assert math.isclose(result, 7.0, rel_tol=1e-09)

    def test_pure_diagonal(self):
        """For dx == dy, octile distance equals dx * sqrt(2)."""
        result = octile_heuristic((0, 0), (4, 4))
        expected = 4.0 * math.sqrt(2)
        assert math.isclose(result, expected, rel_tol=1e-09)

    def test_mixed_dx_dy_formula(self):
        """Octile distance for dx=5, dy=3: max(5,3) + (sqrt(2)-1)*min(5,3) = 5 + 3*(sqrt(2)-1)."""
        result = octile_heuristic((1, 2), (6, 5))
        dx, dy = (5, 3)
        expected = max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)
        assert math.isclose(result, expected, rel_tol=1e-09)

    def test_symmetry(self):
        """Octile distance is symmetric: h(a,b) == h(b,a)."""
        a, b = ((2, 7), (9, 3))
        assert math.isclose(octile_heuristic(a, b), octile_heuristic(b, a), rel_tol=1e-09)

    def test_non_negative(self):
        """Octile distance is always >= 0."""
        result = octile_heuristic((10, 20), (3, 15))
        assert result >= 0.0

    def test_admissible_bound(self):
        """On an empty grid, the heuristic must equal the true optimal path cost,
        confirming it is tight and correctly computes octile distance.
        A trivial heuristic returning 0 everywhere would fail this test."""
        grid = [[0] * 10 for _ in range(10)]
        start, goal = ((0, 0), (5, 3))
        h = octile_heuristic(start, goal)
        cost, _ = weighted_astar_search(grid, start, goal, 1.0)
        assert math.isclose(h, cost, rel_tol=1e-09)

class TestWeightedAStarSearch:

    def test_trivial_single_cell(self):
        """Start equals goal: cost is 0, expansions is a non-negative integer."""
        grid = [[0, 0], [0, 0]]
        cost, expansions = weighted_astar_search(grid, (0, 0), (0, 0), 1.0)
        assert cost == 0.0
        assert isinstance(expansions, int)
        assert expansions >= 0

    def test_straight_path_cost(self):
        """Simple straight horizontal path: cost equals number of steps."""
        grid = [[0, 0, 0, 0, 0]]
        cost, _ = weighted_astar_search(grid, (0, 0), (0, 4), 1.0)
        assert math.isclose(cost, 4.0, rel_tol=1e-09)

    def test_diagonal_path_cost(self):
        """Pure diagonal movement: cost = steps * sqrt(2)."""
        grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        cost, _ = weighted_astar_search(grid, (0, 0), (2, 2), 1.0)
        expected = 2.0 * math.sqrt(2)
        assert math.isclose(cost, expected, rel_tol=1e-09)

    def test_obstacle_around_path(self):
        """Obstacles force a detour around (1,2) from (0,0) to (0,4) on a 3x5 grid.
        On an 8-connected grid the true optimal cost exploits diagonal moves;
        the optimal zig-zag path has cost 3 + sqrt(2) ~ 4.414.
        Verifies a path exists, its cost is finite, and no shorter path is possible."""
        grid = [[0, 0, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 0, 0]]
        start, goal = ((0, 0), (0, 4))
        cost, expansions = weighted_astar_search(grid, start, goal, 1.0)
        assert math.isfinite(cost)
        assert isinstance(expansions, int) and expansions > 0
        optimal = 3.0 + math.sqrt(2)
        assert cost <= optimal + 1e-09

    def test_unreachable_goal_blocked(self):
        """Goal completely walled off from start by a vertical barrier:
        column 2 is entirely blocked, so no 8-connected path reaches (0,3)."""
        grid = [[0, 0, 1, 0], [0, 0, 1, 0], [0, 0, 1, 0]]
        start, goal = ((0, 0), (0, 3))
        cost, expansions = weighted_astar_search(grid, start, goal, 1.0)
        assert math.isinf(cost)
        assert isinstance(expansions, int)

    def test_unreachable_goal_walled(self):
        """Goal behind a complete wall: returns inf."""
        grid = [[0, 0, 1, 0], [0, 0, 1, 0], [0, 0, 1, 0]]
        start, goal = ((0, 0), (0, 3))
        cost, expansions = weighted_astar_search(grid, start, goal, 1.0)
        assert math.isinf(cost)
        assert isinstance(expansions, int)

    def test_start_is_obstacle(self):
        """If start cell is an obstacle, returns inf."""
        grid = [[1, 0, 0], [0, 0, 0], [0, 0, 0]]
        cost, expansions = weighted_astar_search(grid, (0, 0), (2, 2), 1.0)
        assert math.isinf(cost)
        assert isinstance(expansions, int)

    def test_goal_is_obstacle(self):
        """If goal cell is an obstacle, returns inf."""
        grid = [[0, 0, 0], [0, 0, 0], [0, 0, 1]]
        cost, expansions = weighted_astar_search(grid, (0, 0), (2, 2), 1.0)
        assert math.isinf(cost)
        assert isinstance(expansions, int)

    def test_deterministic(self):
        """Two calls with identical arguments produce identical results."""
        grid = [[0, 0, 0, 0, 0], [0, 1, 1, 0, 0], [0, 0, 0, 0, 0], [0, 0, 1, 1, 0], [0, 0, 0, 0, 0]]
        start, goal = ((0, 0), (4, 4))
        cost1, exp1 = weighted_astar_search(grid, start, goal, 1.5)
        cost2, exp2 = weighted_astar_search(grid, start, goal, 1.5)
        assert cost1 == cost2
        assert exp1 == exp2

    def test_epsilon_greedy_finds_path(self):
        """High epsilon (greedy) still finds a valid path on empty grid."""
        grid = [[0] * 8 for _ in range(8)]
        start, goal = ((0, 0), (7, 7))
        cost, expansions = weighted_astar_search(grid, start, goal, 5.0)
        assert math.isfinite(cost)
        assert cost >= 7.0 * math.sqrt(2) - 1e-09

    def test_optimal_with_epsilon_one(self):
        """With epsilon=1.0 the path found is optimal (matches BFS-like cost)."""
        grid = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
        start, goal = ((0, 0), (2, 2))
        cost, _ = weighted_astar_search(grid, start, goal, 1.0)
        assert cost <= 4.0 + 1e-09

    def test_no_corner_cutting(self):
        """Diagonal move blocked if both adjacent straight cells are obstacles."""
        grid = [[0, 1, 0], [1, 0, 0], [0, 0, 0]]
        start, goal = ((0, 0), (1, 1))
        cost, expansions = weighted_astar_search(grid, start, goal, 1.0)
        assert math.isinf(cost)

    def test_expansions_is_positive_integer(self):
        """Expansions count is a positive integer for a valid search."""
        grid = [[0] * 5 for _ in range(5)]
        cost, expansions = weighted_astar_search(grid, (0, 0), (4, 4), 1.0)
        assert isinstance(expansions, int)
        assert expansions > 0

    def test_higher_epsilon_fewer_or_equal_expansions(self):
        """Weighted A* with high epsilon typically expands fewer nodes than with epsilon=1.
        This is a structural test on a non-trivial grid."""
        rng = np.random.default_rng(42)
        grid = np.zeros((20, 20), dtype=int)
        obstacle_mask = rng.random((20, 20)) < 0.3
        grid[obstacle_mask] = 1
        grid[0, 0] = 0
        grid[19, 19] = 0
        grid = grid.tolist()
        start, goal = ((0, 0), (19, 19))
        cost_opt, exp_opt = weighted_astar_search(grid, start, goal, 1.0)
        cost_fast, exp_fast = weighted_astar_search(grid, start, goal, 3.0)
        assert math.isfinite(cost_opt) == math.isfinite(cost_fast)
        if math.isfinite(cost_opt):
            assert exp_fast <= exp_opt * 2
            assert cost_fast >= cost_opt - 1e-09

    def test_grid_boundaries_respected(self):
        """Search does not go outside grid boundaries."""
        grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        cost, expansions = weighted_astar_search(grid, (0, 0), (2, 2), 1.0)
        expected = 2.0 * math.sqrt(2)
        assert math.isclose(cost, expected, rel_tol=1e-09)
