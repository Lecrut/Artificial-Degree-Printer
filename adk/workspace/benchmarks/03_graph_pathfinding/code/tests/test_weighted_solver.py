import math
import pytest
from weighted_solver import weighted_a_star


class TestWeightedASolver:
    """Tests for the weighted_a_star function based on specification."""

    def test_start_equals_goal_returns_zero_cost(self):
        """Test case: Start equals goal returns cost 0 and expanded nodes >= 1.
        
        When start == goal, the algorithm should immediately return cost 0.
        The start node is typically expanded (popped) before termination,
        so nodes_expanded should be at least 1."""
        grid = [[0, 0], [0, 0]]
        start = (0, 0)
        goal = (0, 0)
        
        cost, nodes_expanded = weighted_a_star(grid, start, goal, weight=1.0)
        
        assert cost == 0
        assert nodes_expanded >= 1

    def test_blocked_path_returns_inf(self):
        """Test case: Blocked path returns infinity cost.
        
        If there is no path between start and goal (e.g., surrounded by walls),
        the function should return float('inf') for cost."""
        # Grid:
        # 0 1 0
        # 1 1 1
        # 0 1 0
        # Start (0,0), Goal (2,2). No path.
        grid = [
            [0, 1, 0],
            [1, 1, 1],
            [0, 1, 0]
        ]
        start = (0, 0)
        goal = (2, 2)
        
        cost, nodes_expanded = weighted_a_star(grid, start, goal, weight=1.0)
        
        assert math.isinf(cost)

    def test_optimality_on_open_grid(self):
        """Test case: Cost on open grid is >= optimal octile distance.
        
        On an open grid (all 0s), the shortest path between two points
        in 8-directional movement with costs 1 (orthogonal) and sqrt(2) (diagonal)
        is given by the octile distance heuristic formula itself when weight=1
        or generally, the found cost must be >= true optimal.
        We use a 10x10 grid from (0,0) to (9,9).
        Optimal: 9 diagonal steps -> 9 * sqrt(2)."""
        size = 10
        grid = [[0] * size for _ in range(size)]
        start = (0, 0)
        goal = (size - 1, size - 1)
        
        cost, nodes_expanded = weighted_a_star(grid, start, goal, weight=1.5)
        
        # Theoretical optimal is 9 * sqrt(2)
        optimal_cost = 9 * math.sqrt(2)
        
        # Allow small floating point tolerance
        assert cost >= optimal_cost - 1e-9

    def test_weight_influence_on_nodes_expanded(self):
        """Test case: Higher weight reduces nodes expanded.
        
        Weighted A* with a higher weight expands fewer nodes than with weight=1.0
        (assuming consistent heuristic and same grid), though it may sacrifice optimality.
        This verifies the 'optimization' aspect of reducing search space."""
        size = 50
        grid = [[0] * size for _ in range(size)]
        start = (0, 0)
        goal = (size - 1, size - 1)
        
        _, nodes_expanded_low_weight = weighted_a_star(grid, start, goal, weight=1.0)
        _, nodes_expanded_high_weight = weighted_a_star(grid, start, goal, weight=2.5)
        
        # Higher weight should expand fewer or equal nodes
        assert nodes_expanded_high_weight <= nodes_expanded_low_weight
        # And finite
        assert nodes_expanded_high_weight > 0

    def test_diagonal_path_cost_accuracy(self):
        """Test case: Cost of a pure diagonal path is calculated correctly.
        
        In a grid with only diagonal movement possible (e.g., orthogonal neighbors blocked),
        the cost should be steps * sqrt(2)."""
        # Grid:
        # 0 1 1
        # 1 0 1
        # 1 1 0
        # Path: (0,0) -> (1,1) -> (2,2). Both diagonal.
        grid = [
            [0, 1, 1],
            [1, 0, 1],
            [1, 1, 0]
        ]
        start = (0, 0)
        goal = (2, 2)
        
        cost, nodes_expanded = weighted_a_star(grid, start, goal, weight=1.0)
        
        # Expected cost: 2 * sqrt(2)
        expected_cost = 2 * math.sqrt(2)
        assert math.isclose(cost, expected_cost, rel_tol=1e-9)