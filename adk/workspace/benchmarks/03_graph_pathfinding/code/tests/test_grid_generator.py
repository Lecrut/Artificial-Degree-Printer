import pytest
import numpy as np
from grid_generator import generate_grid, get_free_cells


class TestGenerateGrid:
    """Tests for the generate_grid function."""

    def test_return_type_is_tuple_of_three_elements(self):
        """Verify that generate_grid returns a tuple of (grid, start, goal)."""
        result = generate_grid(size=10, density=0.1, seed_offset=123)
        assert isinstance(result, tuple)
        assert len(result) == 3
        grid, start, goal = result
        assert isinstance(grid, list)
        assert isinstance(start, tuple)
        assert isinstance(goal, tuple)

    def test_grid_dimensions(self):
        """Verify the grid is square with size `size` x `size`."""
        size = 10
        grid, start, goal = generate_grid(size=size, density=0.1, seed_offset=42)
        height = len(grid)
        width = len(grid[0])
        assert height == size, f"Grid height {height} != expected {size}"
        assert width == size, f"Grid width {width} != expected {size}"

    def test_cell_values_are_valid(self):
        """Verify all cells contain either 0 (free) or 1 (obstacle)."""
        grid, start, goal = generate_grid(size=10, density=0.1, seed_offset=42)
        for row in grid:
            for cell in row:
                assert cell in (0, 1), f"Cell value {cell} is not 0 or 1"

    def test_deterministic_output(self):
        """Verify that the same parameters produce the exact same grid."""
        g1, s1, go1 = generate_grid(size=10, density=0.1, seed_offset=0)
        g2, s2, go2 = generate_grid(size=10, density=0.1, seed_offset=0)
        assert len(g1) == len(g2)
        for r1, r2 in zip(g1, g2):
            assert np.array_equal(r1, r2), "Grids differ for the same parameters"
        assert s1 == s2, "Start coordinates differ"
        assert go1 == go2, "Goal coordinates differ"

    def test_different_seeds_produce_different_grids(self):
        """Verify that different seed_offsets generally produce different grids."""
        g1, s1, _ = generate_grid(size=10, density=0.5, seed_offset=1)
        g2, s2, _ = generate_grid(size=10, density=0.5, seed_offset=2)
        grids_different = False
        for r1, r2 in zip(g1, g2):
            if not np.array_equal(r1, r2):
                grids_different = True
                break
        assert grids_different, "Different seeds produced identical grids"

    def test_density_zero_has_no_obstacles(self):
        """Verify that density 0 produces a grid with no obstacles."""
        grid, start, goal = generate_grid(size=10, density=0.0, seed_offset=0)
        has_obstacle = any(cell == 1 for row in grid for cell in row)
        assert not has_obstacle, "Density 0 should have no obstacles"

    def test_density_one_has_only_obstacles(self):
        """Verify that density 1 raises ValueError as there are no free cells."""
        # With density 1.0, all cells are obstacles, so no start/goal can be found.
        with pytest.raises(ValueError):
            generate_grid(size=10, density=1.0, seed_offset=0)

    def test_start_and_goal_are_on_free_cells(self):
        """Verify that start and goal are located on free cells (value 0)."""
        grid, start, goal = generate_grid(size=10, density=0.1, seed_offset=42)
        sr, sc = start
        gr, gc = goal
        
        assert 0 <= sr < len(grid), "Start row out of bounds"
        assert 0 <= sc < len(grid[0]), "Start col out of bounds"
        assert grid[sr][sc] == 0, f"Start ({sr}, {sc}) is not free"
        
        assert 0 <= gr < len(grid), "Goal row out of bounds"
        assert 0 <= gc < len(grid[0]), "Goal col out of bounds"
        assert grid[gr][gc] == 0, f"Goal ({gr}, {gc}) is not free"


class TestGetFreeCells:
    """Tests for the get_free_cells function."""

    def test_correct_count_of_free_cells(self):
        """Verify that the number of free cells matches the count in the grid."""
        grid, start, goal = generate_grid(size=10, density=0.1, seed_offset=100)
        free_cells = get_free_cells(grid)
        
        expected_count = 0
        for row in grid:
            for cell in row:
                if cell == 0:
                    expected_count += 1
                    
        assert len(free_cells) == expected_count, f"Expected {expected_count} free cells, got {len(free_cells)}"

    def test_free_cells_coordinates_are_correct(self):
        """Verify that returned coordinates actually correspond to free cells in the grid."""
        grid, start, goal = generate_grid(size=10, density=0.1, seed_offset=42)
        free_cells = get_free_cells(grid)
        
        for (r, c) in free_cells:
            assert 0 <= r < len(grid), f"Row index {r} out of bounds"
            assert 0 <= c < len(grid[0]), f"Col index {c} out of bounds"
            assert grid[r][c] == 0, f"Cell at ({r}, {c}) is not free (value: {grid[r][c]})"

    def test_free_cells_coordinates_are_unique(self):
        """Verify that no coordinate is returned twice."""
        grid, start, goal = generate_grid(size=10, density=0.1, seed_offset=42)
        free_cells = get_free_cells(grid)
        
        # Use a set to check for uniqueness
        unique_cells = set(free_cells)
        assert len(unique_cells) == len(free_cells), "Duplicate coordinates found in free cells"

    def test_empty_grid_returns_empty_list(self):
        """Verify that a grid with no free cells returns an empty list."""
        # Create a dummy grid with all obstacles (value 1)
        all_obstacle_grid = [
            [1] * 10 
            for _ in range(10)
        ]
        free_cells = get_free_cells(all_obstacle_grid)
        assert len(free_cells) == 0, f"Expected empty list for all-obstacle grid, got {free_cells}"

    def test_all_free_grid_returns_all_coords(self):
        """Verify that a grid with no obstacles returns all coordinates."""
        # Create a dummy grid with no obstacles (value 0)
        all_free_grid = [
            [0] * 10 
            for _ in range(10)
        ]
        free_cells = get_free_cells(all_free_grid)
        expected_total = 10 * 10
        assert len(free_cells) == expected_total, f"Expected {expected_total} free cells, got {len(free_cells)}"
        
        # Verify all coordinates are present
        coords_set = set(free_cells)
        for r in range(10):
            for c in range(10):
                assert (r, c) in coords_set, f"Missing coordinate ({r}, {c})"

    def test_row_major_order(self):
        """Verify that free cells are returned in row-major order."""
        grid, start, goal = generate_grid(size=10, density=0.1, seed_offset=42)
        free_cells = get_free_cells(grid)
        
        # Manual construction of expected list
        expected = []
        for r in range(len(grid)):
            for c in range(len(grid[0])):
                if grid[r][c] == 0:
                    expected.append((r, c))
        
        assert free_cells == expected, "Free cells are not in row-major order"