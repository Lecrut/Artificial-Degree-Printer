import math
import random
import numpy as np
import pytest
import config
from core import FREE, OBSTACLE, generate_obstacle_grid, search_grid

def test_constants_values():
    """FREE and OBSTACLE must have the documented integer values."""
    assert FREE == 0
    assert OBSTACLE == 1

def test_generate_obstacle_grid_shape():
    """Grid is a list of lists with correct dimensions."""
    grid = generate_obstacle_grid(size=15, density=0.2, seed=42)
    assert len(grid) == 15
    for row in grid:
        assert len(row) == 15
        for cell in row:
            assert cell in (FREE, OBSTACLE)

def test_generate_obstacle_grid_top_row_and_right_column_free():
    """Top row (index 0) and rightmost column (index size-1) are always FREE."""
    size = 20
    grid = generate_obstacle_grid(size=size, density=0.5, seed=7)
    for col in range(size):
        assert grid[0][col] == FREE
    for row in range(size):
        assert grid[row][size - 1] == FREE

def test_generate_obstacle_grid_deterministic():
    """Two calls with identical parameters produce identical grids."""
    g1 = generate_obstacle_grid(size=25, density=0.3, seed=99)
    g2 = generate_obstacle_grid(size=25, density=0.3, seed=99)
    assert g1 == g2

def test_generate_obstacle_grid_different_seeds_differ():
    """Different seeds produce different grids (with enough size and density)."""
    g1 = generate_obstacle_grid(size=50, density=0.3, seed=1)
    g2 = generate_obstacle_grid(size=50, density=0.3, seed=2)
    assert g1 != g2

def test_generate_obstacle_grid_density_approximation():
    """Obstacle fraction is approximately the requested density."""
    size = 200
    density = 0.3
    grid = generate_obstacle_grid(size=size, density=density, seed=config.SEED)
    total_cells = size * size
    free_forced = size + (size - 1)
    interior_cells = total_cells - free_forced
    obstacle_count = sum((1 for row in grid for cell in row if cell == OBSTACLE))
    observed_density = obstacle_count / interior_cells if interior_cells > 0 else 0
    assert abs(observed_density - density) < 0.1

def test_generate_obstacle_grid_empty_on_nonpositive():
    """Returns empty list for size <= 0."""
    assert generate_obstacle_grid(size=0, density=0.1, seed=1) == []
    assert generate_obstacle_grid(size=-5, density=0.1, seed=1) == []

def test_generate_obstacle_grid_zero_density_all_free():
    """Returns an all-FREE grid when density is 0.0."""
    grid = generate_obstacle_grid(size=10, density=0.0, seed=42)
    assert len(grid) == 10
    for row in grid:
        for cell in row:
            assert cell == FREE

def test_generate_obstacle_grid_full_density_mostly_obstacles():
    """Returns a mostly-OBSTACLE grid when density >= 1.0 (top row and right col still FREE)."""
    size = 10
    grid = generate_obstacle_grid(size=size, density=1.0, seed=42)
    assert len(grid) == size
    obstacle_count = sum((1 for row in grid for cell in row if cell == OBSTACLE))
    free_forced = size + (size - 1)
    assert obstacle_count == size * size - free_forced

def test_search_grid_same_start_goal():
    """When start == goal, returns (0.0, 1, [start])."""
    grid = [[FREE, FREE], [FREE, FREE]]
    cost, expanded, path = search_grid(grid, (0, 0), (0, 0))
    assert cost == 0.0
    assert expanded == 1
    assert path == [(0, 0)]

def test_search_grid_straight_path():
    """2x4 grid from (0,0) to (1,3): optimal path is one diagonal + two straight = sqrt(2)+2."""
    grid = [[FREE, FREE, FREE, FREE], [FREE, FREE, FREE, FREE]]
    cost, expanded, path = search_grid(grid, (0, 0), (1, 3))
    expected = 2.0 + math.sqrt(2)
    assert abs(cost - expected) < 1e-09
    assert expanded >= 2
    assert path[0] == (0, 0)
    assert path[-1] == (1, 3)

def test_search_grid_diagonal_path():
    """Diagonal move costs sqrt(2)."""
    grid = [[FREE, FREE], [FREE, FREE]]
    cost, expanded, path = search_grid(grid, (0, 0), (1, 1))
    assert abs(cost - math.sqrt(2)) < 1e-09
    assert path == [(0, 0), (1, 1)]

def test_search_grid_diagonal_is_cheaper_than_two_straight():
    """Diagonal path (cost sqrt(2)) is cheaper than 2 straight steps (cost 2)."""
    grid = [[FREE, FREE], [FREE, FREE]]
    cost_diag, _, path_diag = search_grid(grid, (0, 0), (1, 1))
    cost_straight = 2.0
    assert cost_diag < cost_straight
    assert abs(cost_diag - math.sqrt(2)) < 1e-09

def test_search_grid_navigates_around_obstacle():
    """Path goes around an obstacle wall and cost reflects detour."""
    grid = [[FREE, FREE, FREE], [FREE, OBSTACLE, FREE], [FREE, OBSTACLE, FREE]]
    cost, expanded, path = search_grid(grid, (0, 0), (2, 2))
    assert path is not None and len(path) >= 2
    assert path[0] == (0, 0)
    assert path[-1] == (2, 2)
    for r, c in path:
        assert grid[r][c] == FREE
    assert cost > math.sqrt(2)

def test_search_grid_unreachable_goal():
    """When goal is completely surrounded by obstacles, returns (inf, n, [])."""
    grid = [[FREE, OBSTACLE], [OBSTACLE, OBSTACLE]]
    cost, expanded, path = search_grid(grid, (0, 0), (1, 1))
    assert math.isinf(cost)
    assert path == []
    assert expanded >= 1

def test_search_grid_path_is_contiguous():
    """Every consecutive pair of cells in path is adjacent (8-connected)."""
    size = 30
    grid = generate_obstacle_grid(size=size, density=0.15, seed=55)
    start = (1, 0)
    goal = (size - 2, size - 2)
    if grid[start[0]][start[1]] == OBSTACLE or grid[goal[0]][goal[1]] == OBSTACLE:
        pytest.skip('start or goal is obstacle in generated grid')
    cost, expanded, path = search_grid(grid, start, goal)
    if math.isinf(cost):
        return
    for i in range(len(path) - 1):
        r1, c1 = path[i]
        r2, c2 = path[i + 1]
        dr, dc = (abs(r1 - r2), abs(c1 - c2))
        assert dr <= 1 and dc <= 1 and (dr + dc > 0), f'Non-adjacent step: {path[i]} -> {path[i + 1]}'

def test_search_grid_path_avoids_obstacles():
    """No cell in the returned path is an OBSTACLE."""
    size = 25
    grid = generate_obstacle_grid(size=size, density=0.2, seed=77)
    start = (0, 0)
    goal = (size - 2, size - 2)
    if grid[start[0]][start[1]] == OBSTACLE or grid[goal[0]][goal[1]] == OBSTACLE:
        pytest.skip('start or goal is obstacle in generated grid')
    cost, expanded, path = search_grid(grid, start, goal)
    if math.isinf(cost):
        return
    for r, c in path:
        assert grid[r][c] == FREE

def test_search_grid_expanded_count_positive():
    """nodes_expanded is at least 1 for any search."""
    grid = [[FREE, FREE], [FREE, FREE]]
    _, expanded, _ = search_grid(grid, (0, 0), (1, 1))
    assert expanded >= 1

def test_search_grid_cost_matches_path_sum():
    """path_cost equals the sum of step costs along the returned path."""
    size = 20
    grid = generate_obstacle_grid(size=size, density=0.15, seed=42)
    start = (0, 0)
    goal = (size - 2, size - 2)
    if grid[start[0]][start[1]] == OBSTACLE or grid[goal[0]][goal[1]] == OBSTACLE:
        pytest.skip('start or goal is obstacle in generated grid')
    cost, expanded, path = search_grid(grid, start, goal)
    if math.isinf(cost):
        return
    computed_cost = 0.0
    for i in range(len(path) - 1):
        r1, c1 = path[i]
        r2, c2 = path[i + 1]
        dr, dc = (abs(r1 - r2), abs(c1 - c2))
        if dr == 1 and dc == 1:
            computed_cost += math.sqrt(2)
        else:
            computed_cost += 1.0
    assert abs(cost - computed_cost) < 1e-09

def test_search_grid_optimal_on_empty_grid():
    """On an empty grid, cost from (0,0) to (n-1,n-1) equals (n-1)*sqrt(2)."""
    size = 10
    grid = [[FREE] * size for _ in range(size)]
    cost, _, path = search_grid(grid, (0, 0), (size - 1, size - 1))
    expected = (size - 1) * math.sqrt(2)
    assert abs(cost - expected) < 1e-09
    assert path[0] == (0, 0)
    assert path[-1] == (size - 1, size - 1)

def test_search_grid_expanded_count_reasonable():
    """Dijkstra expands more than 1 node on a non-trivial path."""
    size = 15
    grid = generate_obstacle_grid(size=size, density=0.1, seed=88)
    start = (0, 0)
    goal = (size - 2, size - 2)
    if grid[start[0]][start[1]] == OBSTACLE or grid[goal[0]][goal[1]] == OBSTACLE:
        pytest.skip('start or goal is obstacle in generated grid')
    cost, expanded, path = search_grid(grid, start, goal)
    if not math.isinf(cost):
        assert expanded >= 2

def test_search_grid_is_optimal_dijkstra():
    """On a grid with obstacles, search_grid finds the globally optimal path cost.
    
    We verify by running an independent BFS-like Dijkstra on a small grid and
    comparing costs. A broken implementation (wrong costs, missing neighbors)
    would produce a different cost.
    """
    size = 8
    grid = [[FREE, FREE, FREE, FREE, FREE, FREE, FREE, FREE], [FREE, FREE, OBSTACLE, FREE, FREE, FREE, FREE, FREE], [FREE, FREE, OBSTACLE, FREE, OBSTACLE, FREE, FREE, FREE], [FREE, FREE, FREE, FREE, OBSTACLE, FREE, FREE, FREE], [FREE, OBSTACLE, OBSTACLE, FREE, FREE, FREE, FREE, FREE], [FREE, FREE, FREE, FREE, FREE, OBSTACLE, FREE, FREE], [FREE, FREE, FREE, OBSTACLE, FREE, FREE, FREE, FREE], [FREE, FREE, FREE, FREE, FREE, FREE, FREE, FREE]]
    start = (0, 0)
    goal = (7, 7)
    import heapq
    dist = {}
    dist[start] = 0.0
    pq = [(0.0, start)]
    visited = set()
    offsets = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))
    while pq:
        d, (r, c) = heapq.heappop(pq)
        if (r, c) in visited:
            continue
        visited.add((r, c))
        if (r, c) == goal:
            break
        for dr, dc in offsets:
            nr, nc = (r + dr, c + dc)
            if 0 <= nr < size and 0 <= nc < size and (grid[nr][nc] == FREE) and ((nr, nc) not in visited):
                step_cost = math.sqrt(2) if dr != 0 and dc != 0 else 1.0
                new_dist = d + step_cost
                if (nr, nc) not in dist or new_dist < dist[nr, nc]:
                    dist[nr, nc] = new_dist
                    heapq.heappush(pq, (new_dist, (nr, nc)))
    ref_cost = dist.get(goal, math.inf)
    cost, expanded, path = search_grid(grid, start, goal)
    assert abs(cost - ref_cost) < 1e-09, f'Expected optimal cost {ref_cost}, got {cost}'
