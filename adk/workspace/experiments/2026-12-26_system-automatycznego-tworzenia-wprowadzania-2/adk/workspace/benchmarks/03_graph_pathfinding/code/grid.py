"""Deterministic 8-directional grid generator with obstacle placement and octile distance heuristic for spatial pathfinding."""
from parameters import MAX_PATH_RETRIES
import numpy as np
from collections import deque
FREE: int = 0
OBSTACLE: int = 1
SQRT2: float = 1.4142135623730951

def generate_grid(size: int, density: float, seed: int) -> list:
    """Generates a deterministic 2D grid of given size with obstacles placed randomly at the specified density.

    Returns a list of lists of length size x size where each cell is FREE (0) or OBSTACLE (1).
    Cells (0,0) and (size-1, size-1) are always guaranteed FREE (start and goal).
    The same (size, density, seed) triple always produces the identical grid.
    If no free path exists between (0,0) and (size-1, size-1), obstacles on a discovered
    connecting path are cleared using BFS with randomized neighbor order (seed-derived rng).
    Retries up to MAX_PATH_RETRIES (imported from parameters); raises RuntimeError if
    connectivity cannot be established within that budget. Uses numpy.random.default_rng(seed)
    internally for reproducibility. Obstacles are placed only in cells other than start and goal.
    Density is a float in [0, 1] representing the fraction of interior free cells replaced
    by obstacles. Returns single-row list containing one empty list if size <= 0."""
    if size <= 0:
        return [[]]
    grid: list[list[int]] = [[FREE] * size for _ in range(size)]
    start = (0, 0)
    goal = (size - 1, size - 1)
    interior: list[tuple[int, int]] = [(r, c) for r in range(size) for c in range(size) if (r, c) != start and (r, c) != goal]
    num_obstacles: int = int(len(interior) * density)
    for attempt in range(MAX_PATH_RETRIES):
        rng = np.random.default_rng(seed + attempt)
        for r in range(size):
            for c in range(size):
                grid[r][c] = FREE
        grid[start[0]][start[1]] = FREE
        grid[goal[0]][goal[1]] = FREE
        indices = rng.permutation(len(interior))[:num_obstacles]
        for idx in indices:
            r, c = interior[idx]
            grid[r][c] = OBSTACLE
        if _has_path(grid, size, np.random.default_rng(seed + attempt + 1000)):
            return grid
        path = _find_connecting_path(grid, size, np.random.default_rng(seed + attempt + 2000))
        if not path:
            continue
        for r, c in path:
            grid[r][c] = FREE
        if _has_path(grid, size, np.random.default_rng(seed + attempt + 3000)):
            return grid
    raise RuntimeError(f'Could not establish a free path between start (0,0) and goal ({size - 1},{size - 1}) within {MAX_PATH_RETRIES} retries.')

def octile_distance(r1: int, c1: int, r2: int, c2: int) -> float:
    """Computes the octile distance between grid positions (r1, c1) and (r2, c2).

    Octile distance is the exact shortest-path length on an 8-directional grid
    with no obstacles: max(|dr|, |dc|) + (SQRT2 - 1) * min(|dr|, |dc|),
    where dr = |r2 - r1| and dc = |c2 - c1|.
    Returns a non-negative float. Admissible heuristic for uniform-cost search
    on 8-connected grids. When the two positions are identical, returns 0.0."""
    dr: int = abs(r2 - r1)
    dc: int = abs(c2 - c1)
    return float(max(dr, dc) + (SQRT2 - 1.0) * min(dr, dc))

def _bfs_connected(grid: list[list[int]], size: int) -> bool:
    """Checks 8-connected reachability from (0,0) to (size-1, size-1) using iterative BFS.

    Returns True if a path exists, False otherwise."""
    if grid[0][0] != FREE or grid[size - 1][size - 1] != FREE:
        return False
    visited: set[tuple[int, int]] = {(0, 0)}
    queue: deque[tuple[int, int]] = deque()
    queue.append((0, 0))
    target = (size - 1, size - 1)
    neighbors: list[tuple[int, int]] = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    while queue:
        r, c = queue.popleft()
        if (r, c) == target:
            return True
        for dr, dc in neighbors:
            nr, nc = (r + dr, c + dc)
            if 0 <= nr < size and 0 <= nc < size and ((nr, nc) not in visited) and (grid[nr][nc] == FREE):
                visited.add((nr, nc))
                queue.append((nr, nc))
    return False

def _has_path(grid: list, size: int, rng: np.random.Generator) -> bool:
    """Checks 8-connected reachability from (0,0) to (size-1, size-1) using iterative BFS with deque. Neighbor expansion order is shuffled via rng to ensure deterministic but non-directional exploration. Returns True if a path exists, False otherwise."""
    if grid[0][0] != FREE or grid[size - 1][size - 1] != FREE:
        return False
    visited: set[tuple[int, int]] = {(0, 0)}
    queue: deque[tuple[int, int]] = deque()
    queue.append((0, 0))
    target = (size - 1, size - 1)
    neighbors: list[tuple[int, int]] = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    while queue:
        r, c = queue.popleft()
        if (r, c) == target:
            return True
        order = list(range(8))
        rng.shuffle(order)
        for i in order:
            dr, dc = neighbors[i]
            nr, nc = (r + dr, c + dc)
            if 0 <= nr < size and 0 <= nc < size and ((nr, nc) not in visited) and (grid[nr][nc] == FREE):
                visited.add((nr, nc))
                queue.append((nr, nc))
    return False

def _find_connecting_path(grid: list, size: int, rng: np.random.Generator) -> list:
    """Runs BFS with deque and returns the first shortest 8-connected path from (0,0) to (size-1, size-1) as a list of (row, col) tuples, or empty list if unreachable. Neighbor expansion order is shuffled via rng. Uses deque.popleft() for O(1) dequeue operations."""
    if grid[0][0] != FREE or grid[size - 1][size - 1] != FREE:
        return []
    target = (size - 1, size - 1)
    parent: dict[tuple[int, int], tuple[int, int]] = {}
    visited: set[tuple[int, int]] = {(0, 0)}
    queue: deque[tuple[int, int]] = deque()
    queue.append((0, 0))
    neighbors: list[tuple[int, int]] = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    found = False
    while queue:
        r, c = queue.popleft()
        if (r, c) == target:
            found = True
            break
        order = list(range(8))
        rng.shuffle(order)
        for i in order:
            dr, dc = neighbors[i]
            nr, nc = (r + dr, c + dc)
            if 0 <= nr < size and 0 <= nc < size and ((nr, nc) not in visited) and (grid[nr][nc] == FREE):
                visited.add((nr, nc))
                parent[nr, nc] = (r, c)
                queue.append((nr, nc))
    if not found:
        return []
    path: list[tuple[int, int]] = []
    current: tuple[int, int] = target
    while current != (0, 0):
        path.append(current)
        current = parent[current]
    path.append((0, 0))
    path.reverse()
    return path
