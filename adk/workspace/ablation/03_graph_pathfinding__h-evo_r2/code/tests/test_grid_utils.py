import pytest
import numpy as np
from grid_utils import generate_grid, pick_start_goal, validate_path, run_dijkstra_baseline


class TestGenerateGrid:
    """Tests for generate_grid function."""

    def test_returns_2d_list_of_ints(self):
        """generate_grid returns a 2D list structure with int values."""
        grid = generate_grid(size=10, density=0.1, seed=42)
        assert isinstance(grid, list)
        assert all(isinstance(row, list) for row in grid)
        assert all(isinstance(val, int) for row in grid for val in row)

    def test_grid_dimensions_correct(self):
        """Grid has exactly size×size dimensions."""
        for size in [5, 10, 20]:
            grid = generate_grid(size=size, density=0.2, seed=123)
            assert len(grid) == size
            assert all(len(row) == size for row in grid)

    def test_values_are_zero_or_one(self):
        """All grid values are either 0 (free) or 1 (obstacle)."""
        grid = generate_grid(size=15, density=0.3, seed=456)
        unique_values = {val for row in grid for val in row}
        assert unique_values.issubset({0, 1})

    def test_density_roughly_respected(self):
        """Obstacle density is roughly as specified (allowing some variance)."""
        target_density = 0.25
        grid = generate_grid(size=50, density=target_density, seed=789)
        total_cells = 50 * 50
        obstacle_count = sum(val for row in grid for val in row)
        actual_density = obstacle_count / total_cells
        assert abs(actual_density - target_density) < 0.15

    def test_zero_density_has_no_obstacles(self):
        """With density=0, grid contains no obstacles."""
        grid = generate_grid(size=10, density=0.0, seed=100)
        obstacle_count = sum(val for row in grid for val in row)
        assert obstacle_count == 0

    def test_deterministic_with_same_seed(self):
        """Calling with identical (size, density, seed) produces identical grids."""
        grid1 = generate_grid(size=20, density=0.2, seed=999)
        grid2 = generate_grid(size=20, density=0.2, seed=999)
        assert grid1 == grid2

    def test_different_seeds_produce_different_grids(self):
        """Different seeds produce different grids (with high probability)."""
        grid1 = generate_grid(size=30, density=0.3, seed=111)
        grid2 = generate_grid(size=30, density=0.3, seed=222)
        assert grid1 != grid2

    def test_handles_high_density(self):
        """Function handles high obstacle density without errors."""
        grid = generate_grid(size=10, density=0.8, seed=333)
        assert len(grid) == 10
        assert all(len(row) == 10 for row in grid)

    def test_nonzero_density_has_obstacles(self):
        """With nonzero density the grid actually contains obstacles."""
        grid = generate_grid(size=50, density=0.3, seed=42)
        obstacle_count = sum(val for row in grid for val in row)
        assert obstacle_count > 0


class TestPickStartGoal:
    """Tests for pick_start_goal function."""

    def test_returns_tuple_of_two_coords(self):
        """Returns a tuple containing exactly two coordinate tuples."""
        grid = generate_grid(size=10, density=0.1, seed=42)
        start, goal = pick_start_goal(grid)
        assert isinstance(start, tuple)
        assert isinstance(goal, tuple)
        assert len(start) == 2
        assert len(goal) == 2

    def test_coordinates_are_within_bounds(self):
        """Selected coordinates are within grid boundaries."""
        size = 15
        grid = generate_grid(size=size, density=0.2, seed=555)
        start, goal = pick_start_goal(grid)
        assert 0 <= start[0] < size
        assert 0 <= start[1] < size
        assert 0 <= goal[0] < size
        assert 0 <= goal[1] < size

    def test_selected_cells_are_free(self):
        """Both start and goal cells have value 0 (free)."""
        grid = generate_grid(size=20, density=0.15, seed=666)
        start, goal = pick_start_goal(grid)
        assert grid[start[0]][start[1]] == 0
        assert grid[goal[0]][goal[1]] == 0

    def test_start_and_goal_are_different(self):
        """Start and goal are distinct positions."""
        grid = generate_grid(size=12, density=0.1, seed=777)
        start, goal = pick_start_goal(grid)
        assert start != goal

    def test_raises_valueerror_on_empty_grid(self):
        """Raises ValueError when grid has no free cells."""
        empty_grid = [[1 for _ in range(5)] for _ in range(5)]
        with pytest.raises(ValueError):
            pick_start_goal(empty_grid)

    def test_works_with_sparse_obstacles(self):
        """Function works correctly with low obstacle density."""
        grid = generate_grid(size=25, density=0.05, seed=888)
        start, goal = pick_start_goal(grid)
        assert isinstance(start, tuple) and len(start) == 2
        assert isinstance(goal, tuple) and len(goal) == 2


class TestValidatePath:
    """Tests for validate_path function."""

    def test_empty_path_is_valid(self):
        """Empty path returns True."""
        grid = generate_grid(size=10, density=0.1, seed=42)
        assert validate_path(grid, []) is True

    def test_single_cell_path_is_valid(self):
        """Single-cell path at a free cell returns True."""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        assert validate_path(grid, [(5, 5)]) is True

    def test_single_cell_path_on_obstacle_is_invalid(self):
        """Single-cell path on an obstacle returns False."""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        grid[3][3] = 1
        assert validate_path(grid, [(3, 3)]) is False

    def test_valid_straight_path(self):
        """Horizontal straight path through free cells is valid."""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        path = [(5, 2), (5, 3), (5, 4), (5, 5)]
        assert validate_path(grid, path) is True

    def test_valid_diagonal_path(self):
        """Diagonal path through free cells is valid."""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        path = [(2, 2), (3, 3), (4, 4)]
        assert validate_path(grid, path) is True

    def test_path_with_obstacle_is_invalid(self):
        """Path passing through an obstacle returns False."""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        grid[3][3] = 1
        path = [(2, 2), (3, 3), (4, 4)]
        assert validate_path(grid, path) is False

    def test_path_out_of_bounds_is_invalid(self):
        """Path with coordinates outside grid bounds returns False."""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        path = [(5, 5), (5, 10)]
        assert validate_path(grid, path) is False

    def test_negative_coordinates_are_invalid(self):
        """Path with negative coordinates returns False."""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        path = [(5, 5), (-1, 5)]
        assert validate_path(grid, path) is False

    def test_non_neighbor_step_is_invalid(self):
        """Path with jump (non-adjacent cells) returns False."""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        path = [(2, 2), (5, 5)]
        assert validate_path(grid, path) is False

    def test_valid_8connected_path_mixed_directions(self):
        """Path with mixed straight and diagonal moves is valid."""
        grid = [[0 for _ in range(15)] for _ in range(15)]
        path = [(1, 1), (2, 2), (3, 2), (4, 3), (5, 4)]
        assert validate_path(grid, path) is True


class TestRunDijkstraBaseline:
    """Tests for run_dijkstra_baseline function."""

    def test_returns_tuple_with_path_cost_expansions(self):
        """Returns tuple (path, cost, expansions) with correct types."""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        start, goal = (0, 0), (5, 5)
        result = run_dijkstra_baseline(grid, start, goal)
        assert isinstance(result, tuple)
        assert len(result) == 3
        assert isinstance(result[0], list)
        assert all(isinstance(p, tuple) and len(p) == 2 for p in result[0])
        assert isinstance(result[1], (int, float))
        assert isinstance(result[2], int)

    def test_finds_path_on_clear_grid(self):
        """Finds a path on a grid with no obstacles."""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        start, goal = (0, 0), (9, 9)
        path, cost, expansions = run_dijkstra_baseline(grid, start, goal)
        assert cost >= 0
        assert expansions > 0
        assert len(path) > 0

    def test_optimal_cost_straight_line(self):
        """Cost on straight horizontal path equals distance."""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        start, goal = (5, 0), (5, 5)
        _, cost, _ = run_dijkstra_baseline(grid, start, goal)
        assert abs(cost - 5.0) < 0.01

    def test_diagonal_path_cost(self):
        """Diagonal movement costs sqrt(2) per step."""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        start, goal = (0, 0), (3, 3)
        _, cost, _ = run_dijkstra_baseline(grid, start, goal)
        expected_cost = 3 * np.sqrt(2)
        assert abs(cost - expected_cost) < 0.01

    def test_unreachable_goal_returns_empty_path_and_inf_cost(self):
        """When goal is unreachable, returns ([], inf, expansions) with positive expansions."""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        # Wall off (5,5) completely
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if not (dr == 0 and dc == 0):
                    grid[5 + dr][5 + dc] = 1
        path, cost, expansions = run_dijkstra_baseline(grid, (0, 0), (5, 5))
        assert cost == float('inf')
        assert path == []
        assert expansions > 0

    def test_same_start_and_goal(self):
        """When start equals goal, cost is 0 and path contains just that cell."""
        grid = generate_grid(size=8, density=0.0, seed=300)
        start = (3, 3)
        path, cost, expansions = run_dijkstra_baseline(grid, start, start)
        assert cost == 0.0 or cost == 0
        assert path == [start]

    def test_expansion_count_is_positive(self):
        """Expansion count is a positive integer for valid search."""
        grid = generate_grid(size=12, density=0.15, seed=400)
        free_cells = [(r, c) for r in range(12) for c in range(12) if grid[r][c] == 0]
        assert len(free_cells) >= 2
        start, goal = free_cells[0], free_cells[-1]
        _, _, expansions = run_dijkstra_baseline(grid, start, goal)
        assert expansions > 0

    def test_path_is_valid_list_of_coordinates(self):
        """First element of returned tuple is a valid path from start to goal."""
        grid = generate_grid(size=10, density=0.1, seed=500)
        free_cells = [(r, c) for r in range(10) for c in range(10) if grid[r][c] == 0]
        assert len(free_cells) >= 2
        start, goal = free_cells[0], free_cells[1]
        result = run_dijkstra_baseline(grid, start, goal)
        path = result[0]
        assert isinstance(path, list)
        assert validate_path(grid, path) is True
        if path:
            assert path[0] == start
            assert path[-1] == goal

    def test_path_endpoints_match_start_and_goal(self):
        """The returned path starts at start and ends at goal."""
        grid = [[0 for _ in range(10)] for _ in range(10)]
        start, goal = (0, 0), (4, 7)
        path, cost, _ = run_dijkstra_baseline(grid, start, goal)
        assert path[0] == start
        assert path[-1] == goal

    def test_deterministic_results(self):
        """Same grid, start, and goal always produce the same result."""
        grid = generate_grid(size=15, density=0.2, seed=50)
        start, goal = (0, 0), (14, 14)
        result1 = run_dijkstra_baseline(grid, start, goal)
        result2 = run_dijkstra_baseline(grid, start, goal)
        assert result1[0] == result2[0]
        assert result1[1] == result2[1]
        assert result1[2] == result2[2]
