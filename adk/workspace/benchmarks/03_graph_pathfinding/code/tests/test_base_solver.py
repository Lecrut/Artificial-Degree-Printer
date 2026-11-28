import math

import pytest

from base_solver import dijkstra_search


def _make_grid(rows: int, cols: int, obstacles: set = None) -> list[list[int]]:
    """Helper to create a grid with optional obstacles."""
    if obstacles is None:
        obstacles = set()
    return [
        [1 if (r, c) in obstacles else 0 for c in range(cols)]
        for r in range(rows)
    ]


def _make_empty_grid(rows: int, cols: int) -> list[list[int]]:
    """Helper to create a completely free grid."""
    return [[0 for _ in range(cols)] for _ in range(rows)]


class TestDijkstraSearchStartEqualsGoal:
    """Test edge case where start equals goal."""

    def test_start_equals_goal(self):
        grid = _make_empty_grid(5, 5)
        start = (2, 2)
        goal = (2, 2)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert cost == 0.0
        assert nodes_expanded == 1

    def test_start_equals_goal_with_obstacles_nearby(self):
        grid = _make_grid(
            rows=5, cols=5, obstacles={(0, 0), (4, 4)}
        )
        start = (2, 2)
        goal = (2, 2)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert cost == 0.0
        assert nodes_expanded == 1


class TestDijkstraSearchInvalidInput:
    """Test edge cases for invalid inputs (obstacles and boundaries)."""

    def test_start_is_obstacle(self):
        grid = _make_grid(rows=5, cols=5, obstacles={(2, 2)})
        start = (2, 2)
        goal = (4, 4)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert cost == float("inf")
        assert nodes_expanded == 0

    def test_goal_is_obstacle(self):
        grid = _make_grid(rows=5, cols=5, obstacles={(4, 4)})
        start = (2, 2)
        goal = (4, 4)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert cost == float("inf")
        assert nodes_expanded == 0

    def test_start_and_goal_are_obstacles(self):
        grid = _make_grid(rows=5, cols=5, obstacles={(2, 2), (4, 4)})
        start = (2, 2)
        goal = (4, 4)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert cost == float("inf")
        assert nodes_expanded == 0

    def test_start_out_of_bounds(self):
        grid = _make_empty_grid(5, 5)
        start = (6, 2)  # Out of bounds row
        goal = (4, 4)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert cost == float("inf")
        assert nodes_expanded == 0

    def test_goal_out_of_bounds(self):
        grid = _make_empty_grid(5, 5)
        start = (2, 2)
        goal = (6, 4)  # Out of bounds row

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert cost == float("inf")
        assert nodes_expanded == 0

    def test_start_and_goal_out_of_bounds(self):
        grid = _make_empty_grid(5, 5)
        start = (6, 2)  # Out of bounds row
        goal = (4, 6)  # Out of bounds col

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert cost == float("inf")
        assert nodes_expanded == 0


class TestDijkstraSearchBasicPaths:
    """Test standard pathfinding scenarios on small grids."""

    def test_no_obstacles_orthogonal(self):
        # Simple 1x3 grid: (0,0) -> (0,2). Cost should be 2.0.
        grid = _make_empty_grid(1, 3)
        start = (0, 0)
        goal = (0, 2)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert math.isclose(cost, 2.0)
        assert nodes_expanded > 0

    def test_no_obstacles_diagonal(self):
        # 2x2 grid: (0,0) -> (1,1). Cost should be sqrt(2).
        grid = _make_empty_grid(2, 2)
        start = (0, 0)
        goal = (1, 1)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert math.isclose(cost, math.sqrt(2))
        assert nodes_expanded > 0

    def test_no_obstacles_orthogonal_larger(self):
        # 3x3 grid: (0,0) -> (0,2). Cost should be 2.0.
        grid = _make_empty_grid(3, 3)
        start = (0, 0)
        goal = (0, 2)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert math.isclose(cost, 2.0)
        assert nodes_expanded > 0

    def test_no_obstacles_diagonal_larger(self):
        # 3x3 grid: (0,0) -> (2,2). Cost should be 2*sqrt(2).
        grid = _make_empty_grid(3, 3)
        start = (0, 0)
        goal = (2, 2)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert math.isclose(cost, 2.0 * math.sqrt(2))
        assert nodes_expanded > 0

    def test_single_step_orthogonal(self):
        # 1x2 grid: (0,0) -> (0,1). Cost should be 1.0.
        grid = _make_empty_grid(1, 2)
        start = (0, 0)
        goal = (0, 1)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert math.isclose(cost, 1.0)
        assert nodes_expanded > 0

    def test_single_step_diagonal(self):
        # 2x2 grid: (0,0) -> (1,1). Cost should be sqrt(2).
        grid = _make_empty_grid(2, 2)
        start = (0, 0)
        goal = (1, 1)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert math.isclose(cost, math.sqrt(2))
        assert nodes_expanded > 0


class TestDijkstraSearchObstacles:
    """Test pathfinding with obstacles."""

    def test_simple_obstacle_avoidance(self):
        # Grid:
        # S . X
        # . . G
        # Obstacle at (0,2). Goal (1,2). Start (0,0).
        # Path (0,0)->(1,1)diag(sqrt2)->(1,2)(1) = 1+sqrt2 ~ 2.414
        
        grid = _make_grid(rows=2, cols=3, obstacles={(0, 2)})
        start = (0, 0)
        goal = (1, 2)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert math.isclose(cost, 1.0 + math.sqrt(2))
        assert nodes_expanded > 0

    def test_blocked_goal_no_path(self):
        # Grid:
        # S . X
        # X X G
        # Start (0,0), Goal (2,2) in 3x3 grid with obstacles at (0,2), (1,0), (1,1), (1,2).
        # Row 1 is fully blocked.
        
        grid = _make_grid(
            rows=3, 
            cols=3, 
            obstacles={(0, 2), (1, 0), (1, 1), (1, 2)}
        )
        start = (0, 0)
        goal = (2, 2)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert cost == float("inf")
        assert nodes_expanded > 0

    def test_complex_obstacle_avoidance(self):
        # Grid 3x3:
        # S . X
        # . X G
        # . . X
        # Obstacles at (0,2), (1,1), (2,2).
        # Start (0,0), Goal (1,2).
        # Cost via (0,1) is 1 + sqrt(2). 

        grid = _make_grid(
            rows=3, 
            cols=3, 
            obstacles={(0, 2), (1, 1), (2, 2)}
        )
        start = (0, 0)
        goal = (1, 2)

        cost, nodes_expanded = dijkstra_search(grid, start, goal)

        assert math.isclose(cost, 1.0 + math.sqrt(2))
        assert nodes_expanded > 0
