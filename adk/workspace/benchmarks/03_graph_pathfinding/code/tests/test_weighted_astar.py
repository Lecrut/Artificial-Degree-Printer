import math
import pytest

from config import COST_STRAIGHT, COST_DIAGONAL
from weighted_astar import octile_distance, weighted_astar_search


class TestOctileDistance:
    """Tests for the octile_distance function."""

    def test_same_point(self):
        """Distance from a point to itself is 0."""
        assert octile_distance((1, 1), (1, 1)) == 0.0

    def test_straight_horizontal(self):
        """Horizontal distance equals number of steps * COST_STRAIGHT."""
        dist = octile_distance((0, 0), (0, 3))
        assert dist == pytest.approx(3 * COST_STRAIGHT)

    def test_straight_vertical(self):
        """Vertical distance equals number of steps * COST_STRAIGHT."""
        dist = octile_distance((0, 0), (3, 0))
        assert dist == pytest.approx(3 * COST_STRAIGHT)

    def test_diagonal(self):
        """Diagonal distance equals number of steps * COST_DIAGONAL."""
        dist = octile_distance((0, 0), (2, 2))
        assert dist == pytest.approx(2 * COST_DIAGONAL)

    def test_mixed_move(self):
        """Mixed move: diagonal steps cost COST_DIAGONAL, remainder COST_STRAIGHT."""
        # From (0,0) to (2,5): min(2,5)=2 diagonal steps, abs(2-5)=3 straight steps.
        # Cost = 2 * COST_DIAGONAL + 3 * COST_STRAIGHT
        dist = octile_distance((0, 0), (2, 5))
        expected = 2 * COST_DIAGONAL + 3 * COST_STRAIGHT
        assert dist == pytest.approx(expected)

    def test_symmetry(self):
        """Distance should be symmetric: d(a,b) == d(b,a)."""
        d1 = octile_distance((1, 4), (3, 2))
        d2 = octile_distance((3, 2), (1, 4))
        assert d1 == pytest.approx(d2)

    def test_non_negative(self):
        """Distance must be non-negative."""
        assert octile_distance((5, 5), (2, 2)) >= 0.0


class TestWeightedAstarSearch:
    """Tests for the weighted_astar_search function."""

    def test_empty_grid_path_exists(self):
        """Path exists on an empty 3x3 grid."""
        grid = [[0, 0, 0],
                [0, 0, 0],
                [0, 0, 0]]
        cost, expansions, found = weighted_astar_search(grid, (0, 0), (2, 2))
        assert found is True
        assert cost > 0
        assert expansions > 0

    def test_no_path_obstacles(self):
        """No path when goal is surrounded by obstacles."""
        grid = [[0, 0, 0],
                [0, 1, 1],
                [0, 1, 1]]
        # (0,0) start. (2,2) is surrounded by obstacles at (1,1), (1,2), (2,1).
        cost, expansions, found = weighted_astar_search(grid, (0, 0), (2, 2))
        assert found is False
        assert cost == math.inf

    def test_start_equals_goal(self):
        """When start equals goal, cost is 0, found is True."""
        grid = [[0, 0],
                [0, 0]]
        cost, expansions, found = weighted_astar_search(grid, (0, 0), (0, 0))
        assert found is True
        assert cost == 0.0

    def test_weight_1_optimal(self):
        """With weight=1.0 (admissible), A* finds the optimal path.
        Compare against a known optimal cost computed manually."""
        # 5x5 empty grid, (0,0) to (4,4)
        # Optimal: 4 diagonal steps. Cost = 4 * COST_DIAGONAL
        grid = [[0]*5 for _ in range(5)]
        cost, expansions, found = weighted_astar_search(grid, (0, 0), (4, 4), weight=1.0)
        assert found is True
        expected_cost = 4 * COST_DIAGONAL
        assert cost == pytest.approx(expected_cost)

    def test_weight_gt1_may_expand_more(self):
        """With weight > 1, expansions should typically be <= weight=1 expansions
        (weighted A* prioritizes nodes closer to goal, potentially expanding fewer),
        but we just check that a valid path is found and cost is finite."""
        grid = [[0]*5 for _ in range(5)]
        cost_w1, exp_w1, _ = weighted_astar_search(grid, (0, 0), (4, 4), weight=1.0)
        cost_w2, exp_w2, found = weighted_astar_search(grid, (0, 0), (4, 4), weight=2.0)
        assert found is True
        # In an open grid with a straight diagonal path, weighted A* should still find the optimal cost
        assert cost_w2 == pytest.approx(cost_w1)
        # Weighted A* should not expand more nodes than unweighted on this simple case
        # (it may expand fewer, but should never expand more with higher weight on open grids)
        assert exp_w2 <= exp_w1

    def test_obstacle_forces_detour(self):
        """An obstacle in the direct diagonal path forces a longer path."""
        # 3x3 grid, (0,0) to (2,2). Direct diagonal goes through (1,1).
        # Block (1,1): must go around, e.g. (0,0)->(0,1)->(1,2)->(2,2)
        # Cost: straight(1) + diagonal(1) + diagonal(1) = 1*CS + 2*CD
        # vs direct: 2*CD
        grid = [[0, 0, 0],
                [0, 1, 0],
                [0, 0, 0]]
        cost, expansions, found = weighted_astar_search(grid, (0, 0), (2, 2), weight=1.0)
        assert found is True
        # The detour must cost more than the direct diagonal (2*CD)
        direct_cost = 2 * COST_DIAGONAL
        assert cost > direct_cost

    def test_return_types(self):
        """Verify the return types: (float, int, bool)."""
        grid = [[0, 0],
                [0, 0]]
        result = weighted_astar_search(grid, (0, 0), (1, 1))
        assert isinstance(result, tuple)
        assert len(result) == 3
        assert isinstance(result[0], float)
        assert isinstance(result[1], int)
        assert isinstance(result[2], bool)
