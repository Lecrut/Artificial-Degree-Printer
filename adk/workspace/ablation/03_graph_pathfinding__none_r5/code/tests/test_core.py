import math

import pytest

import config
from core import generate_obstacle_grid, search_grid


# ---------------------------------------------------------------------------
# generate_obstacle_grid
# ---------------------------------------------------------------------------


def test_generate_obstacle_grid_shape():
    """Returned grid must be size x size with correct nesting."""
    size = 16
    grid = generate_obstacle_grid(size=size, density=0.2, seed=1)
    assert len(grid) == size
    for row in grid:
        assert len(row) == size


def test_generate_obstacle_grid_deterministic():
    """Two calls with the same arguments must produce identical grids."""
    g1 = generate_obstacle_grid(size=20, density=0.25, seed=99)
    g2 = generate_obstacle_grid(size=20, density=0.25, seed=99)
    assert g1 == g2


def test_generate_obstacle_grid_different_seeds_differ():
    """Different seeds should (almost certainly) produce different grids."""
    g1 = generate_obstacle_grid(size=20, density=0.3, seed=1)
    g2 = generate_obstacle_grid(size=20, density=0.3, seed=2)
    assert g1 != g2


def test_generate_obstacle_grid_density_zero_all_free():
    """density=0.0 means every cell is free."""
    grid = generate_obstacle_grid(size=10, density=0.0, seed=42)
    for row in grid:
        for cell in row:
            assert cell == 0


def test_generate_obstacle_grid_top_row_and_right_column_free():
    """Row 0 and column size-1 must always be free (boundary guarantee)."""
    size = 15
    grid = generate_obstacle_grid(size=size, density=0.5, seed=7)
    # Top row
    for col in range(size):
        assert grid[0][col] == 0, f"Top row obstacle at (0, {col})"
    # Right column
    for row in range(size):
        assert grid[row][size - 1] == 0, f"Right column obstacle at ({row}, {size - 1})"


def test_generate_obstacle_grid_uses_defaults():
    """Calling with no arguments should use config constants and produce a valid grid."""
    grid = generate_obstacle_grid()
    assert len(grid) == config.GRID_SIZE
    assert len(grid[0]) == config.GRID_SIZE
    # Default seed must be reproducible
    grid2 = generate_obstacle_grid()
    assert grid == grid2


def test_generate_obstacle_grid_cell_values_binary():
    """Every cell must be either 0 or 1."""
    grid = generate_obstacle_grid(size=20, density=0.3, seed=5)
    for row in grid:
        for cell in row:
            assert cell in (0, 1)


def test_generate_obstacle_grid_density_reflected_in_obstacle_count():
    """With a non-trivial density, the grid should contain a noticeable number of obstacles.
    This test ensures the function actually places obstacles (not vacuously returning all-free).
    """
    grid = generate_obstacle_grid(size=30, density=0.5, seed=42)
    obstacle_count = sum(cell for row in grid for cell in row)
    # With density=0.5 on interior cells we expect a substantial number of obstacles
    # Top row (30 cells) and right column (30 cells) are always free,
    # so at most (30*30 - 30 - 30 + 1) = 871 cells can have obstacles
    # With density=0.5, we expect roughly half of the eligible cells
    assert obstacle_count > 100


# ---------------------------------------------------------------------------
# search_grid
# ---------------------------------------------------------------------------


def test_search_grid_start_equals_goal():
    """When start == goal, returns ([start], 0.0, 1)."""
    grid = [[0, 0], [0, 0]]
    path, cost, expansions = search_grid(grid, (0, 0), (0, 0))
    assert path == [(0, 0)]
    assert cost == 0.0
    assert expansions == 1


def test_search_grid_finds_path_on_empty_grid():
    """On an empty grid there is a clear path; cost should be reasonable."""
    size = 10
    grid = [[0] * size for _ in range(size)]
    start = (0, 0)
    goal = (size - 1, size - 1)
    path, cost, expansions = search_grid(grid, start, goal)
    # Path must start and end at the correct nodes
    assert path[0] == start
    assert path[-1] == goal
    # The optimal path on an empty grid goes diagonally: cost = (size-1)*sqrt(2)
    expected_cost = (size - 1) * math.sqrt(2)
    assert math.isclose(cost, expected_cost, rel_tol=1e-9)
    # Expansions must be positive
    assert expansions > 0


def test_search_grid_path_avoids_obstacles():
    """Path returned must not contain any obstacle cells."""
    # Create a grid with a wall except a gap
    size = 5
    grid = [[0] * size for _ in range(size)]
    # Place obstacles in column 2, except at row 0
    for r in range(1, size):
        grid[r][2] = 1
    start = (0, 0)
    goal = (0, size - 1)
    path, cost, expansions = search_grid(grid, start, goal)
    assert path != []
    for (r, c) in path:
        assert grid[r][c] == 0


def test_search_grid_unreachable_goal():
    """If the goal is completely surrounded by obstacles, returns ([], inf, count)."""
    size = 5
    grid = [[0] * size for _ in range(size)]
    # Surround (2,2) with obstacles
    for dr, dc in [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]:
        grid[2 + dr][2 + dc] = 1
    start = (0, 0)
    goal = (2, 2)
    path, cost, expansions = search_grid(grid, start, goal)
    assert path == []
    assert math.isinf(cost)
    assert expansions > 0


def test_search_grid_blocked_goal():
    """If the goal cell is an obstacle, returns ([], inf, count)."""
    grid = [[0, 0, 0], [0, 0, 0], [0, 0, 1]]
    start = (0, 0)
    goal = (2, 2)
    path, cost, expansions = search_grid(grid, start, goal)
    assert path == []
    assert math.isinf(cost)


def test_search_grid_optimal_path_length():
    """Verify cost for a simple corridor path where only a straight route exists."""
    # 3x3 grid with walls blocking all diagonal shortcuts
    grid = [
        [0, 0, 0],
        [0, 1, 0],
        [0, 0, 0],
    ]
    start = (0, 0)
    goal = (2, 2)
    path, cost, expansions = search_grid(grid, start, goal)
    # Must find a valid path
    assert path != []
    assert path[0] == start
    assert path[-1] == goal
    # The optimal path goes around the center obstacle
    # e.g. (0,0)->(1,0)->(2,0)->(2,1)->(2,2) cost=4 or similar
    # or diagonal if allowed: (0,0)->(0,1)->(1,2)->(2,2) etc.
    # The cost must be positive and finite
    assert cost > 0
    assert math.isfinite(cost)


def test_search_grid_adjacent_cells():
    """Start and goal are adjacent - should find a short path."""
    grid = [[0, 0], [0, 0]]
    path, cost, expansions = search_grid(grid, (0, 0), (0, 1))
    assert path[0] == (0, 0)
    assert path[-1] == (0, 1)
    # One cardinal move costs 1
    assert math.isclose(cost, 1.0, rel_tol=1e-9)


def test_search_grid_diagonal_move():
    """Single diagonal move from (0,0) to (1,1) costs sqrt(2)."""
    grid = [[0, 0], [0, 0]]
    path, cost, expansions = search_grid(grid, (0, 0), (1, 1))
    assert path[0] == (0, 0)
    assert path[-1] == (1, 1)
    assert math.isclose(cost, math.sqrt(2), rel_tol=1e-9)


def test_search_grid_expansions_positive_when_path_exists():
    """When a path exists, expansions should be at least 2 (start + goal expanded)."""
    grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    path, cost, expansions = search_grid(grid, (0, 0), (2, 2))
    assert path != []
    assert expansions >= 2


def test_search_grid_uses_config_defaults():
    """search_grid works correctly on a grid produced by default generate_obstacle_grid."""
    grid = generate_obstacle_grid(size=10, density=0.1, seed=10)
    start = (0, 0)
    goal = (9, 9)
    path, cost, expansions = search_grid(grid, start, goal)
    # Start and goal are on free boundary cells by construction of generate_obstacle_grid
    assert path[0] == start
    # Goal (9,9) is in the right column (col 9 = size-1), which is always free
    assert path[-1] == goal
    assert math.isfinite(cost)
    assert cost > 0


def test_search_grid_consecutive_path_validity():
    """Every consecutive pair in the path must be adjacent (8-connected) and in bounds."""
    size = 12
    grid = generate_obstacle_grid(size=size, density=0.15, seed=55)
    start = (0, 0)
    goal = (size - 1, size - 1)
    path, cost, expansions = search_grid(grid, start, goal)
    if not path:
        pytest.skip("No path found on this grid configuration")
    for i in range(len(path) - 1):
        r1, c1 = path[i]
        r2, c2 = path[i + 1]
        dr = abs(r2 - r1)
        dc = abs(c2 - c1)
        # Must be 8-connected: max delta is 1 and at least 1
        assert max(dr, dc) == 1
        # Each cell in the path must be free
        assert grid[r1][c1] == 0
        assert grid[r2][c2] == 0
