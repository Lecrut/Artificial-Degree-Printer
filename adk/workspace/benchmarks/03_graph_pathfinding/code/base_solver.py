"""Provides the baseline Dijkstra implementation for pathfinding on spatial grids with obstacles."""

import heapq
import math
from typing import Tuple, List

# Step costs for 8-directional movement
_COST_ORTHOGONAL: float = 1.0
_COST_DIAGONAL: float = math.sqrt(2)


def dijkstra_search(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> tuple[float, int]:
    """Finds the shortest path on a grid using Dijkstra's algorithm.

    Operates on an 8-directional movement model (horizontal, vertical, and diagonal) with costs of 1.0 for orthogonal moves and sqrt(2) for diagonal moves. The grid is represented as a 2D list where 0 indicates free space and non-zero values indicate obstacles.

    Returns:
    - A tuple containing:
      - cost (float): The total cost of the shortest path found. Returns float('inf') if no path exists or if start/goal are invalid.
      - nodes_expanded (int): The number of nodes popped from the priority queue during the search. This serves as the metric for computational effort.

    Edge cases:
    - If `start` equals `goal`, returns cost 0.0 and nodes_expanded 1.
    - If `start` or `goal` is outside grid boundaries, returns (float('inf'), 0).
    - If `start` or `goal` corresponds to an obstacle (non-zero value), returns (float('inf'), 0).
    - If no path exists between valid `start` and `goal` nodes, returns (float('inf'), nodes_expanded).
    """
    rows = len(grid)
    if rows == 0:
        return float('inf'), 0
    
    cols = len(grid[0])

    # Check boundaries for start and goal
    if not (0 <= start[0] < rows and 0 <= start[1] < cols):
        return float('inf'), 0
    
    if not (0 <= goal[0] < rows and 0 <= goal[1] < cols):
        return float('inf'), 0

    # Check for obstacles at start or goal immediately
    if grid[start[0]][start[1]] != 0 or grid[goal[0]][goal[1]] != 0:
        return float('inf'), 0

    # If start is the goal
    if start == goal:
        return 0.0, 1

    # Priority queue: (cost, row, col)
    pq: list[tuple[float, int, int]] = [(0.0, start[0], start[1])] 
    
    # Visited dictionary: (row, col) -> min_cost_to_reach
    visited: dict[tuple[int, int], float] = {start: 0.0}
    
    nodes_expanded: int = 0
    
    # 8 directions: ortho and diagonal
    # (d_row, d_col, cost)
    directions: list[tuple[int, int, float]] = [
        (-1, -1, _COST_DIAGONAL), (-1, 0, _COST_ORTHOGONAL), (-1, 1, _COST_DIAGONAL),
        (0, -1, _COST_ORTHOGONAL),           (0, 1, _COST_ORTHOGONAL),
        (1, -1, _COST_DIAGONAL),  (1, 0, _COST_ORTHOGONAL),  (1, 1, _COST_DIAGONAL)
    ]

    while pq:
        current_cost, r, c = heapq.heappop(pq)
        
        nodes_expanded += 1
        
        # If we reached the goal, since it's Dijkstra, this is the optimal cost
        if (r, c) == goal:
            return current_cost, nodes_expanded
        
        # Explore neighbors
        for dr, dc, step_cost in directions:
            nr = r + dr
            nc = c + dc
            
            # Bounds check
            if 0 <= nr < rows and 0 <= nc < cols:
                # Obstacle check
                if grid[nr][nc] == 0:
                    new_cost = current_cost + step_cost
                    
                    # Only push if we found a shorter path to this node
                    if (nr, nc) not in visited or new_cost < visited[(nr, nc)]:
                        visited[(nr, nc)] = new_cost
                        heapq.heappush(pq, (new_cost, nr, nc))
    
    # Goal unreachable
    return float('inf'), nodes_expanded