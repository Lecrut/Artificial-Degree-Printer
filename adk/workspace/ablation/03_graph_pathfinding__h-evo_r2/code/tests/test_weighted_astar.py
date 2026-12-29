import math
import pytest
from weighted_astar import DIAG_COST, STRAIGHT_COST, NEIGHBOR_OFFSETS, weighted_astar

def make_grid(rows, cols, obstacles=None):
    """Create a grid with given dimensions and obstacle positions."""
    grid = [[0] * cols for _ in range(rows)]
    if obstacles:
        for r, c in obstacles:
            grid[r][c] = 1
    return grid

class TestConstants:
    """Tests for module-level constants."""

    def test_diag_cost_equals_sqrt2(self):
        assert DIAG_COST == pytest.approx(math.sqrt(2))

    def test_straight_cost_is_one(self):
        assert STRAIGHT_COST == 1.0

    def test_neighbor_offsets_has_eight_entries(self):
        assert len(NEIGHBOR_OFFSETS) == 8

    def test_neighbor_offsets_are_valid(self):
        for dr, dc in NEIGHBOR_OFFSETS:
            assert abs(dr) <= 1 and abs(dc) <= 1
            assert not (dr == 0 and dc == 0)

    def test_neighbor_offsets_all_distinct(self):
        assert len(set(NEIGHBOR_OFFSETS)) == 8

class TestWeightedAstarBasic:
    """Basic functionality tests for weighted_astar."""

    def test_start_equals_goal(self):
        grid = make_grid(5, 5)
        path, cost, expansions = weighted_astar(grid, (2, 2), (2, 2), 1.0)
        assert path == [(2, 2)]
        assert cost == 0.0
        assert expansions == 1

    def test_empty_grid_straight_path(self):
        grid = make_grid(5, 5)
        path, cost, expansions = weighted_astar(grid, (0, 0), (0, 4), 1.0)
        assert path is not None
        assert path[0] == (0, 0)
        assert path[-1] == (0, 4)
        assert cost == pytest.approx(4.0)
        assert expansions >= 1

    def test_empty_grid_diagonal_path(self):
        grid = make_grid(5, 5)
        path, cost, expansions = weighted_astar(grid, (0, 0), (4, 4), 1.0)
        assert path is not None
        assert path[0] == (0, 0)
        assert path[-1] == (4, 4)
        assert cost == pytest.approx(4 * math.sqrt(2))

    def test_path_is_valid_sequence(self):
        grid = make_grid(10, 10)
        path, cost, expansions = weighted_astar(grid, (0, 0), (9, 9), 1.0)
        assert path is not None
        assert path[0] == (0, 0)
        assert path[-1] == (9, 9)
        for i in range(len(path) - 1):
            r1, c1 = path[i]
            r2, c2 = path[i + 1]
            dr = abs(r2 - r1)
            dc = abs(c2 - c1)
            assert dr <= 1 and dc <= 1
            assert dr + dc > 0

class TestWeightedAstarObstacles:
    """Tests for pathfinding around obstacles."""

    def test_path_around_single_obstacle(self):
        grid = make_grid(5, 5, obstacles=[(2, 2)])
        path, cost, expansions = weighted_astar(grid, (0, 0), (4, 4), 1.0)
        assert path is not None
        assert (2, 2) not in path
        assert path[0] == (0, 0)
        assert path[-1] == (4, 4)

    def test_corridor_navigation(self):
        grid = make_grid(3, 7, obstacles=[(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (2, 1), (2, 2), (2, 3), (2, 4), (2, 5)])
        path, cost, expansions = weighted_astar(grid, (0, 0), (0, 6), 1.0)
        assert path is not None
        assert path[0] == (0, 0)
        assert path[-1] == (0, 6)
        for node in path:
            assert node[1] != 0 or (node[0] == 0 and node[1] in (0, 6))

    def test_unreachable_goal(self):
        grid = make_grid(5, 5, obstacles=[(0, 1), (1, 0), (1, 1), (1, 2), (2, 1)])
        path, cost, expansions = weighted_astar(grid, (0, 0), (2, 2), 1.0)
        assert path is None
        assert cost == float('inf')
        assert expansions >= 1

class TestWeightedAstarWeight:
    """Tests for weight parameter behavior."""

    def test_weight_one_finds_optimal(self):
        grid = make_grid(10, 10)
        _, cost_w1, _ = weighted_astar(grid, (0, 0), (5, 5), 1.0)
        assert cost_w1 == pytest.approx(5 * math.sqrt(2))

    def test_weight_greater_than_one_bounded_suboptimality(self):
        grid = make_grid(10, 10, obstacles=[(2, 3), (3, 3), (4, 3), (5, 3)])
        _, cost_opt, _ = weighted_astar(grid, (0, 0), (9, 9), 1.0)
        _, cost_w15, _ = weighted_astar(grid, (0, 0), (9, 9), 1.5)
        assert cost_w15 <= 1.5 * cost_opt + 1e-09

    def test_higher_weight_fewer_expansions(self):
        """Higher weight typically expands fewer nodes (greedier search)."""
        grid = make_grid(20, 20, obstacles=[(10, 10)] * 50)
        grid = make_grid(20, 20)
        obstacles = [(r, c) for r in range(5, 15) for c in range(5, 15) if (r + c) % 3 == 0]
        grid = make_grid(20, 20, obstacles=obstacles)
        _, _, exp_w1 = weighted_astar(grid, (0, 0), (19, 19), 1.0)
        _, _, exp_w3 = weighted_astar(grid, (0, 0), (19, 19), 3.0)
        assert exp_w3 <= exp_w1

    def test_weight_affects_path_but_not_validity(self):
        grid = make_grid(10, 10, obstacles=[(3, 4), (4, 4), (5, 4)])
        path1, _, _ = weighted_astar(grid, (0, 0), (9, 9), 1.0)
        path2, _, _ = weighted_astar(grid, (0, 0), (9, 9), 2.0)
        assert path1 is not None
        assert path2 is not None
        assert path1[0] == (0, 0) and path1[-1] == (9, 9)
        assert path2[0] == (0, 0) and path2[-1] == (9, 9)

class TestWeightedAstarDeterminism:
    """Tests for determinism of the algorithm."""

    def test_same_input_same_result(self):
        grid = make_grid(10, 10, obstacles=[(3, 3), (4, 4)])
        result1 = weighted_astar(grid, (0, 0), (9, 9), 1.5)
        result2 = weighted_astar(grid, (0, 0), (9, 9), 1.5)
        assert result1 == result2

    def test_deterministic_with_different_weights(self):
        grid = make_grid(8, 8, obstacles=[(2, 2), (3, 5)])
        r1 = weighted_astar(grid, (0, 0), (7, 7), 1.0)
        r2 = weighted_astar(grid, (0, 0), (7, 7), 2.0)
        assert weighted_astar(grid, (0, 0), (7, 7), 1.0) == r1
        assert weighted_astar(grid, (0, 0), (7, 7), 2.0) == r2

class TestWeightedAstarEdgeCases:
    """Edge cases and boundary conditions."""

    def test_adjacent_cells_horizontal(self):
        grid = make_grid(5, 5)
        path, cost, _ = weighted_astar(grid, (2, 2), (2, 3), 1.0)
        assert path == [(2, 2), (2, 3)]
        assert cost == pytest.approx(1.0)

    def test_adjacent_cells_diagonal(self):
        grid = make_grid(5, 5)
        path, cost, _ = weighted_astar(grid, (2, 2), (3, 3), 1.0)
        assert path == [(2, 2), (3, 3)]
        assert cost == pytest.approx(math.sqrt(2))

    def test_single_row_grid(self):
        grid = make_grid(1, 10)
        path, cost, _ = weighted_astar(grid, (0, 0), (0, 9), 1.0)
        assert path is not None
        assert cost == pytest.approx(9.0)

    def test_single_column_grid(self):
        grid = make_grid(10, 1)
        path, cost, _ = weighted_astar(grid, (0, 0), (9, 0), 1.0)
        assert path is not None
        assert cost == pytest.approx(9.0)

    def test_return_type_is_tuple_of_three(self):
        grid = make_grid(5, 5)
        result = weighted_astar(grid, (0, 0), (4, 4), 1.0)
        assert isinstance(result, tuple)
        assert len(result) == 3
        path, cost, expansions = result
        assert isinstance(path, list)
        assert isinstance(cost, float)
        assert isinstance(expansions, int)

    def test_path_nodes_are_tuples(self):
        grid = make_grid(5, 5)
        path, _, _ = weighted_astar(grid, (0, 0), (2, 2), 1.0)
        assert path is not None
        for node in path:
            assert isinstance(node, tuple)
            assert len(node) == 2
            assert all((isinstance(v, int) for v in node))

    def test_expansions_positive_when_path_exists(self):
        grid = make_grid(10, 10)
        _, _, expansions = weighted_astar(grid, (0, 0), (9, 9), 1.0)
        assert expansions >= 1

    def test_expansions_positive_when_unreachable(self):
        grid = make_grid(5, 5, obstacles=[(1, 1), (1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2), (3, 3)])
        _, _, expansions = weighted_astar(grid, (0, 0), (2, 2), 1.0)
        assert expansions >= 1

class TestWeightedAstarPositiveBehavior:
    """Tests ensuring the algorithm does meaningful work (not trivial/zero)."""

    def test_finds_non_trivial_path_around_obstacles(self):
        """Verify the algorithm finds a longer path when obstacles force detour."""
        grid = make_grid(5, 5, obstacles=[(0, 3), (1, 3), (2, 3), (3, 3)])
        path, cost, _ = weighted_astar(grid, (0, 0), (0, 4), 1.0)
        assert path is not None
        assert cost > 4.0

    def test_expansions_increase_with_grid_size(self):
        """Larger grids should require more expansions."""
        grid_small = make_grid(5, 5)
        grid_large = make_grid(30, 30)
        _, _, exp_small = weighted_astar(grid_small, (0, 0), (4, 4), 1.0)
        _, _, exp_large = weighted_astar(grid_large, (0, 0), (29, 29), 1.0)
        assert exp_large > exp_small

    def test_obstacles_increase_expansions(self):
        """Grid with obstacles should expand more nodes than empty grid."""
        grid_empty = make_grid(15, 15)
        obstacles = [(r, c) for r in range(3, 12) for c in range(3, 12) if (r + c) % 2 == 0 and (not (r == 3 and c == 3))]
        grid_obstacles = make_grid(15, 15, obstacles=obstacles)
        _, _, exp_empty = weighted_astar(grid_empty, (0, 0), (14, 14), 1.0)
        _, _, exp_obs = weighted_astar(grid_obstacles, (0, 0), (14, 14), 1.0)
        assert exp_obs > exp_empty

    def test_cost_matches_path_length(self):
        """Verify cost equals the sum of actual step costs along the path."""
        grid = make_grid(10, 10, obstacles=[(3, 3), (4, 5)])
        path, cost, _ = weighted_astar(grid, (0, 0), (9, 9), 1.5)
        assert path is not None
        computed_cost = 0.0
        for i in range(len(path) - 1):
            r1, c1 = path[i]
            r2, c2 = path[i + 1]
            if abs(r2 - r1) == 1 and abs(c2 - c1) == 1:
                computed_cost += DIAG_COST
            else:
                computed_cost += STRAIGHT_COST
        assert cost == pytest.approx(computed_cost)

    def test_weight_one_is_optimal_vs_higher_weight(self):
        """With weight=1, cost should be <= cost with weight>1."""
        grid = make_grid(10, 10, obstacles=[(2, 2), (2, 3), (3, 2), (4, 4), (5, 5)])
        _, cost_opt, _ = weighted_astar(grid, (0, 0), (9, 9), 1.0)
        _, cost_sub, _ = weighted_astar(grid, (0, 0), (9, 9), 2.0)
        assert cost_opt <= cost_sub + 1e-09
