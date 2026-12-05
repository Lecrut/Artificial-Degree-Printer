import math
import config
from core import generate_obstacle_grid, search_grid, DIAGONAL_COST


def test_generate_obstacle_grid_dimensions():
    size = 5
    grid = generate_obstacle_grid(size=size, density=0.5, seed=42)
    assert len(grid) == size
    for row in grid:
        assert len(row) == size


def test_generate_obstacle_grid_values():
    size = 5
    grid = generate_obstacle_grid(size=size, density=0.5, seed=42)
    for row in grid:
        for cell in row:
            assert cell in [0, 1]


def test_generate_obstacle_grid_determinism():
    size = 5
    seed = 123
    grid1 = generate_obstacle_grid(size=size, density=0.3, seed=seed)
    grid2 = generate_obstacle_grid(size=size, density=0.3, seed=seed)
    assert grid1 == grid2


def test_generate_obstacle_grid_free_start_and_goal():
    # Start is at (0,0) which is in row 0
    # Goal is at (size-1, size-1) which is in the last column
    size = 10
    grid = generate_obstacle_grid(size=size, density=0.9, seed=99)
    
    # Row 0 must be all free
    assert all(cell == 0 for cell in grid[0])
    
    # Last column must be all free
    for r in range(size):
        assert grid[r][size - 1] == 0


def test_search_grid_no_obstacles_cost():
    size = 5
    # Empty grid
    grid = [[0] * size for _ in range(size)]
    start = (0, 0)
    goal = (4, 4)
    
    path_cost, expanded_nodes = search_grid(grid, start, goal)
    
    # On a 5x5 grid, shortest path from (0,0) to (4,4) is 4 diagonal steps.
    # Cost = 4 * sqrt(2)
    expected_cost = 4 * math.sqrt(2)
    assert math.isclose(path_cost, expected_cost, rel_tol=1e-9)
    
    # Dijkstra should expand at least start and goal. 
    # Actually, for a clear grid, it might expand more or less, but it must be > 0.
    assert expanded_nodes > 0


def test_search_grid_no_obstacles_manhattan_path():
    # If diagonal movement is not the shortest (e.g. obstacles), it takes orthogonal steps
    # Here we test a simple case: (0,0) to (0,1) -> cost 1
    grid = [[0, 0, 0],
            [0, 0, 0],
            [0, 0, 0]]
    start = (0, 0)
    goal = (0, 1)
    
    path_cost, _ = search_grid(grid, start, goal)
    assert math.isclose(path_cost, 1.0, rel_tol=1e-9)


def test_search_grid_unreachable():
    # Grid with a wall separating start and goal
    # Start (0,0), Goal (0,2)
    # Wall at column 1 (row 0) and (1,1) to block diagonal? 
    # Let's block (0,1) and (1,1) to force a detour or blockage.
    # If we block (0,1), path must go down.
    # If we block (1,1), path must go down-right? 
    # Let's create a completely enclosed start.
    size = 3
    grid = [
        [0, 1, 0], # (0,1) is blocked
        [1, 0, 1], # (1,0) and (1,2) are blocked. (1,1) is free.
        [0, 1, 0]  # (2,1) is blocked
    ]
    # Start (0,0) is blocked by neighbors: (0,1), (1,0). Diagonal (1,1) is free.
    # But (1,1) is blocked by (0,1), (1,0), (1,2), (2,1). All neighbors are blocked.
    # So (1,1) is unreachable from start? No, start (0,0) can go to (1,1).
    # From (1,1), can it reach goal (0,2)? Neighbors of (1,1): (0,0)[blocked? no, visited], (0,1)[blocked], (1,0)[blocked], (1,2)[blocked], (2,0)[blocked? no, let's check grid].
    # Grid:
    # 0 1 0
    # 1 0 1
    # 0 1 0
    # Start (0,0). Neighbors: (0,1) is 1, (1,0) is 1, (1,1) is 0.
    # Move to (1,1). Cost sqrt(2).
    # From (1,1), neighbors: (0,0) visited, (0,1) 1, (1,0) 1, (1,2) 1, (2,0) 0, (2,1) 1, (2,2) 0, (0,2) 0 (diagonal).
    # Wait, (0,2) is a diagonal from (1,1). Is it blocked? No, grid[0][2] is 0.
    # So (1,1) -> (0,2) is possible. Cost = sqrt(2) + sqrt(2) = 2*sqrt(2).
    # So this grid is NOT unreachable. 
    
    # Let's make a truly unreachable case. 
    # Size 3. Start (0,0). Goal (0,2).
    # Block (0,1). 
    # Block (1,0), (1,1), (1,2). 
    # Grid:
    # 0 1 0
    # 1 1 1
    # 0 0 0
    # From (0,0), neighbors: (0,1)=1, (1,0)=1, (1,1)=1. No moves possible.
    grid = [
        [0, 1, 0],
        [1, 1, 1],
        [0, 0, 0]
    ]
    path_cost, expanded_nodes = search_grid(grid, (0, 0), (0, 2))
    assert path_cost == math.inf
    # Expanded nodes: Start (0,0) is popped. Neighbors are blocked. 
    # So only 1 node expanded.
    assert expanded_nodes == 1


def test_search_grid_diagonal_cost_preference():
    # Test that the algorithm correctly calculates cost for a path involving diagonals
    # Grid 3x3
    # 0 0 0
    # 0 0 0
    # 0 0 0
    # Start (0,0), Goal (2,2)
    # Shortest path: (0,0) -> (1,1) -> (2,2). Cost = 2 * sqrt(2)
    # Alternative: (0,0) -> (0,1) -> (1,1) -> (2,2) or similar. 
    # Orthogonal steps are 1. Diagonal is 1.414.
    # 2 diagonal steps: 2.828
    # 4 orthogonal steps: 4.0
    # So 2 diagonal is cheaper.
    
    grid = [[0]*3 for _ in range(3)]
    start = (0, 0)
    goal = (2, 2)
    path_cost, _ = search_grid(grid, start, goal)
    expected_cost = 2 * math.sqrt(2)
    assert math.isclose(path_cost, expected_cost, rel_tol=1e-9)


def test_search_grid_out_of_bounds():
    grid = [[0]*3 for _ in range(3)]
    start = (0, 0)
    goal = (5, 5) # Out of bounds
    path_cost, expanded_nodes = search_grid(grid, start, goal)
    assert path_cost == math.inf
