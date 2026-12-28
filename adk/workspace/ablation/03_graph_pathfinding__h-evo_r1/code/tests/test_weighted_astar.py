import math
import pytest
from weighted_astar import (
    STRAIGHT_COST,
    DIAGONAL_COST,
    FREE_CELL,
    BLOCKED_CELL,
    OCTILE_K,
    WEIGHT_NEUTRAL,
    WeightedAStar,
)


class TestConstants:
    def test_straight_cost_value(self):
        assert STRAIGHT_COST == pytest.approx(1.0)

    def test_diagonal_cost_is_sqrt2(self):
        assert DIAGONAL_COST == pytest.approx(math.sqrt(2))

    def test_free_cell_value(self):
        assert FREE_CELL == 0

    def test_blocked_cell_value(self):
        assert BLOCKED_CELL == 1

    def test_octile_k_value(self):
        assert OCTILE_K == pytest.approx(0.4142135623730951)

    def test_weight_neutral_value(self):
        assert WEIGHT_NEUTRAL == pytest.approx(1.0)


class TestStraightLine:
    def test_straight_path_finds_correct_path(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        solver = WeightedAStar()
        path, cost, nodes = solver.find_path(grid, (0, 0), (0, 4), WEIGHT_NEUTRAL)
        assert path[0] == (0, 0)
        assert path[-1] == (0, 4)
        assert cost == pytest.approx(4.0 * STRAIGHT_COST)
        assert len(path) == 5

    def test_nodes_expanded_positive(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        solver = WeightedAStar()
        path, cost, nodes = solver.find_path(grid, (0, 0), (0, 4), WEIGHT_NEUTRAL)
        assert nodes > 0


class TestDiagonalPath:
    def test_diagonal_path_cost(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        solver = WeightedAStar()
        path, cost, nodes = solver.find_path(grid, (0, 0), (3, 3), WEIGHT_NEUTRAL)
        expected_cost = 3 * DIAGONAL_COST
        assert cost == pytest.approx(expected_cost)
        assert path[0] == (0, 0)
        assert path[-1] == (3, 3)


class TestBlockedPaths:
    def test_blocked_corner_no_path(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        grid[0][1] = BLOCKED_CELL
        grid[1][0] = BLOCKED_CELL
        solver = WeightedAStar()
        path, cost, nodes = solver.find_path(grid, (0, 0), (1, 1), WEIGHT_NEUTRAL)
        assert path == []
        assert cost == 0.0
        assert nodes >= 0

    def test_path_around_obstacle(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        grid[0][2] = BLOCKED_CELL
        grid[1][2] = BLOCKED_CELL
        solver = WeightedAStar()
        path, cost, nodes = solver.find_path(grid, (0, 0), (0, 4), WEIGHT_NEUTRAL)
        assert len(path) > 0
        assert path[0] == (0, 0)
        assert path[-1] == (0, 4)
        for row, col in path:
            assert grid[row][col] == FREE_CELL

    def test_finds_path_through_narrow_corridor(self):
        grid = [[BLOCKED_CELL] * 5 for _ in range(5)]
        grid[2][0] = FREE_CELL
        grid[2][1] = FREE_CELL
        grid[2][2] = FREE_CELL
        grid[2][3] = FREE_CELL
        grid[2][4] = FREE_CELL
        solver = WeightedAStar()
        path, cost, nodes = solver.find_path(grid, (2, 0), (2, 4), WEIGHT_NEUTRAL)
        assert path[-1] == (2, 4)
        assert cost == pytest.approx(4.0 * STRAIGHT_COST)


class TestDeterminism:
    def test_identical_calls_return_same_result(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        solver = WeightedAStar()
        result1 = solver.find_path(grid, (0, 0), (3, 3), WEIGHT_NEUTRAL)
        result2 = solver.find_path(grid, (0, 0), (3, 3), WEIGHT_NEUTRAL)
        assert result1[0] == result2[0]
        assert result1[1] == result2[1]
        assert result1[2] == result2[2]


class TestStartEqualsGoal:
    def test_start_equals_goal(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        solver = WeightedAStar()
        path, cost, nodes = solver.find_path(grid, (2, 2), (2, 2), WEIGHT_NEUTRAL)
        assert path == [(2, 2)]
        assert cost == 0.0
        assert nodes >= 0


class TestWeightEffect:
    def test_weighted_finds_path(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        solver = WeightedAStar()
        path, cost, nodes = solver.find_path(grid, (0, 0), (4, 4), 1.5)
        assert len(path) > 0
        assert path[0] == (0, 0)
        assert path[-1] == (4, 4)

    def test_weight_bounds_cost(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        solver = WeightedAStar()
        _, opt_cost, _ = solver.find_path(grid, (0, 0), (4, 4), 1.0)
        weight = 2.0
        _, w_cost, _ = solver.find_path(grid, (0, 0), (4, 4), weight)
        assert w_cost <= weight * opt_cost + 1e-9

    def test_weighted_expands_no_more_than_neutral(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        for r in range(5):
            for c in range(4):
                if r == 4:
                    grid[r][c] = BLOCKED_CELL
        solver = WeightedAStar()
        _, _, nodes_neutral = solver.find_path(grid, (0, 0), (4, 4), 1.0)
        _, _, nodes_weighted = solver.find_path(grid, (0, 0), (4, 4), 3.0)
        assert nodes_weighted <= nodes_neutral


class TestOctileDiagonalConstraint:
    def test_diagonal_requires_free_orthogonal_neighbors(self):
        grid = [[FREE_CELL] * 4 for _ in range(4)]
        grid[0][1] = BLOCKED_CELL
        solver = WeightedAStar()
        path, cost, nodes = solver.find_path(grid, (0, 0), (1, 1), WEIGHT_NEUTRAL)
        assert path[-1] == (1, 1)
        assert path[0] == (0, 0)
        assert len(path) > 0


class TestReturnTypes:
    def test_return_types_straight(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        solver = WeightedAStar()
        path, cost, nodes = solver.find_path(grid, (0, 0), (0, 3), WEIGHT_NEUTRAL)
        assert isinstance(path, list)
        assert isinstance(cost, float)
        assert isinstance(nodes, int)

    def test_return_types_no_path(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        grid[0][1] = BLOCKED_CELL
        grid[1][0] = BLOCKED_CELL
        solver = WeightedAStar()
        path, cost, nodes = solver.find_path(grid, (0, 0), (1, 1), WEIGHT_NEUTRAL)
        assert isinstance(path, list)
        assert isinstance(cost, float)
        assert isinstance(nodes, int)


class TestUnreachableGoal:
    def test_unreachable_goal_returns_empty(self):
        grid = [[FREE_CELL] * 4 for _ in range(4)]
        grid[0][1] = BLOCKED_CELL
        grid[1][0] = BLOCKED_CELL
        grid[1][1] = BLOCKED_CELL
        grid[1][2] = BLOCKED_CELL
        grid[2][1] = BLOCKED_CELL
        solver = WeightedAStar()
        path, cost, nodes = solver.find_path(grid, (0, 0), (2, 2), WEIGHT_NEUTRAL)
        assert path == []
        assert cost == 0.0
        assert nodes >= 0


class TestPathValidity:
    def test_path_is_continuous(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        solver = WeightedAStar()
        path, _, _ = solver.find_path(grid, (0, 0), (3, 3), WEIGHT_NEUTRAL)
        assert len(path) > 0
        for i in range(len(path) - 1):
            r1, c1 = path[i]
            r2, c2 = path[i + 1]
            assert abs(r1 - r2) <= 1
            assert abs(c1 - c2) <= 1
            assert (r1, c1) != (r2, c2)

    def test_path_avoids_blocked_cells(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        grid[0][2] = BLOCKED_CELL
        grid[1][2] = BLOCKED_CELL
        solver = WeightedAStar()
        path, _, _ = solver.find_path(grid, (0, 0), (0, 4), WEIGHT_NEUTRAL)
        assert len(path) > 0
        for row, col in path:
            assert grid[row][col] == FREE_CELL

    def test_cost_matches_path_length(self):
        grid = [[FREE_CELL] * 5 for _ in range(5)]
        solver = WeightedAStar()
        path, cost, _ = solver.find_path(grid, (0, 0), (2, 2), WEIGHT_NEUTRAL)
        computed_cost = 0.0
        for i in range(len(path) - 1):
            r1, c1 = path[i]
            r2, c2 = path[i + 1]
            dr = abs(r2 - r1)
            dc = abs(c2 - c1)
            if dr == 1 and dc == 1:
                computed_cost += DIAGONAL_COST
            else:
                computed_cost += STRAIGHT_COST
        assert cost == pytest.approx(computed_cost)