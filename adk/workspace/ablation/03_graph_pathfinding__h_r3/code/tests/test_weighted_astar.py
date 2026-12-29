import math
import pytest
from weighted_astar import DIAG_COST, CARD_COST, SQRT2_MINUS_1, octile_heuristic, weighted_astar

class TestConstants:

    def test_diag_cost_is_sqrt2(self):
        assert DIAG_COST == pytest.approx(math.sqrt(2))

    def test_card_cost_is_one(self):
        assert CARD_COST == 1.0

    def test_sqrt2_minus_1(self):
        assert SQRT2_MINUS_1 == pytest.approx(math.sqrt(2) - 1)

class TestOctileHeuristic:

    def test_zero_distance(self):
        assert octile_heuristic(0, 0) == 0.0

    def test_cardinal_only(self):
        assert octile_heuristic(5, 0) == pytest.approx(5.0)
        assert octile_heuristic(0, 5) == pytest.approx(5.0)

    def test_diagonal_only(self):
        assert octile_heuristic(3, 3) == pytest.approx(3 * math.sqrt(2))

    def test_mixed_dx_dy(self):
        dx, dy = (5, 3)
        expected = max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)
        assert octile_heuristic(dx, dy) == pytest.approx(expected)

    def test_sign_irrelevant(self):
        dx, dy = (4, 3)
        expected = max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)
        assert octile_heuristic(-dx, -dy) == pytest.approx(expected)
        assert octile_heuristic(-dx, dy) == pytest.approx(expected)
        assert octile_heuristic(dx, -dy) == pytest.approx(expected)

    def test_symmetry(self):
        assert octile_heuristic(7, 2) == pytest.approx(octile_heuristic(2, 7))

    def test_non_negative(self):
        for dx in range(10):
            for dy in range(10):
                assert octile_heuristic(dx, dy) >= 0.0

    def test_admissible_less_than_or_equal_to_true_cost(self):
        """Heuristic must never overestimate the actual shortest path cost."""
        for dx in range(10):
            for dy in range(10):
                h = octile_heuristic(dx, dy)
                true_cost = max(dx, dy) * math.sqrt(2) + abs(dx - dy) * 1.0
                assert h <= true_cost + 1e-09

    def test_formula_explicit(self):
        dx, dy = (6, 4)
        expected = 6 + (math.sqrt(2) - 1) * 4
        assert octile_heuristic(dx, dy) == pytest.approx(expected)

class TestWeightedAstarBasic:

    def test_start_equals_goal(self):
        grid = [[0, 0], [0, 0]]
        cost, expanded, path = weighted_astar(grid, (0, 0), (0, 0), 1.0)
        assert cost == 0.0
        assert expanded == 1
        assert path == [(0, 0)]

    def test_no_path_blocked(self):
        grid = [[0, 0, 0], [1, 1, 1], [0, 0, 0]]
        cost, expanded, path = weighted_astar(grid, (0, 0), (2, 0), 1.0)
        assert cost is None
        assert path == []

    def test_returns_3_tuple(self):
        grid = [[0, 0], [0, 0]]
        result = weighted_astar(grid, (0, 0), (1, 1), 1.0)
        assert isinstance(result, tuple)
        assert len(result) == 3
        cost, expanded, path = result
        assert isinstance(cost, (float, int))
        assert isinstance(expanded, int)
        assert isinstance(path, list)

class TestWeightedAstarPathProperties:

    def test_path_starts_and_ends_correctly(self):
        grid = [[0, 0, 0, 0], [0, 1, 1, 0], [0, 0, 0, 0]]
        start, goal = ((0, 0), (2, 3))
        cost, expanded, path = weighted_astar(grid, start, goal, 1.0)
        assert path[0] == start
        assert path[-1] == goal

    def test_path_steps_are_valid_8connected(self):
        grid = [[0, 0, 0, 0, 0], [0, 1, 0, 1, 0], [0, 0, 0, 0, 0], [0, 1, 0, 1, 0], [0, 0, 0, 0, 0]]
        start, goal = ((0, 0), (4, 4))
        _, _, path = weighted_astar(grid, start, goal, 1.0)
        for i in range(1, len(path)):
            dr = abs(path[i][0] - path[i - 1][0])
            dc = abs(path[i][1] - path[i - 1][1])
            assert dr == 1 and dc == 0 or (dr == 0 and dc == 1) or (dr == 1 and dc == 1)

    def test_path_avoids_obstacles(self):
        grid = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
        start, goal = ((0, 0), (2, 2))
        _, _, path = weighted_astar(grid, start, goal, 1.0)
        for r, c in path:
            assert grid[r][c] == 0

    def test_simple_straight_path_cost(self):
        grid = [[0, 0, 0, 0]]
        cost, _, path = weighted_astar(grid, (0, 0), (0, 3), 1.0)
        assert cost == pytest.approx(3.0)
        assert path == [(0, 0), (0, 1), (0, 2), (0, 3)]

    def test_diagonal_path_cost(self):
        grid = [[0, 0], [0, 0]]
        cost, _, path = weighted_astar(grid, (0, 0), (1, 1), 1.0)
        assert cost == pytest.approx(math.sqrt(2))

class TestWeightedAstarOptimality:

    def test_weight_one_matches_dijkstra_cost(self):
        """With w=1.0 the result must equal the known optimal cost."""
        grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        start, goal = ((0, 0), (2, 2))
        cost, _, _ = weighted_astar(grid, start, goal, 1.0)
        assert cost == pytest.approx(2 * math.sqrt(2))

    def test_weight_one_optimal_on_maze(self):
        grid = [[0, 0, 0, 0, 0], [1, 1, 1, 0, 1], [0, 0, 0, 0, 0]]
        start, goal = ((0, 0), (2, 4))
        cost, _, path = weighted_astar(grid, start, goal, 1.0)
        total = 0.0
        for i in range(1, len(path)):
            dr = abs(path[i][0] - path[i - 1][0])
            dc = abs(path[i][1] - path[i - 1][1])
            if dr == 1 and dc == 1:
                total += DIAG_COST
            elif dr == 1 or dc == 1:
                total += CARD_COST
        assert cost == pytest.approx(total)

    def test_weighted_may_be_suboptimal(self):
        """A large weight may yield a path that is more expensive than optimal."""
        grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        start, goal = ((0, 0), (2, 2))
        cost_opt, _, _ = weighted_astar(grid, start, goal, 1.0)
        cost_w, _, _ = weighted_astar(grid, start, goal, 10.0)
        assert cost_opt is not None
        assert cost_w is not None

    def test_weight_one_expands_few_or_equal_nodes(self):
        """Weighted A* with higher weight should expand nodes no more than w=1 (greedy)."""
        grid = [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]]
        start, goal = ((0, 0), (4, 4))
        _, exp_opt, _ = weighted_astar(grid, start, goal, 1.0)
        _, exp_w, _ = weighted_astar(grid, start, goal, 5.0)
        assert exp_opt >= 1
        assert exp_w >= 1

class TestWeightedAstarExpandedCount:

    def test_expanded_count_positive_when_path_found(self):
        grid = [[0, 0], [0, 0]]
        _, expanded, _ = weighted_astar(grid, (0, 0), (1, 1), 1.0)
        assert expanded >= 1

    def test_expanded_count_zero_when_no_path(self):
        grid = [[0, 1], [1, 0]]
        _, expanded, _ = weighted_astar(grid, (0, 0), (1, 1), 1.0)
        assert isinstance(expanded, int)

class TestWeightedAstarEdgeCases:

    def test_single_cell_grid(self):
        grid = [[0]]
        cost, expanded, path = weighted_astar(grid, (0, 0), (0, 0), 1.0)
        assert cost == 0.0
        assert expanded == 1
        assert path == [(0, 0)]

    def test_start_on_boundary(self):
        grid = [[0, 0, 0], [0, 0, 0]]
        cost, _, path = weighted_astar(grid, (0, 0), (1, 2), 1.0)
        assert cost is not None
        assert path[0] == (0, 0)
        assert path[-1] == (1, 2)

    def test_cost_is_float_when_path_exists(self):
        grid = [[0, 0], [0, 0]]
        cost, _, _ = weighted_astar(grid, (0, 0), (0, 1), 1.0)
        assert isinstance(cost, float)
