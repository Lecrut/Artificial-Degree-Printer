"""Implements the weighted Octile A* algorithm and octile distance heuristic for 8-connected spatial grids."""
import heapq
import math

# Movement costs for the 8-connected grid.
_COST_STRAIGHT: float = 1.0
_COST_DIAGONAL: float = math.sqrt(2.0)
_HEURISTIC_CORRECTION: float = _COST_DIAGONAL - _COST_STRAIGHT


def octile_distance(start: tuple[int, int], goal: tuple[int, int]) -> float:
    """Computes the octile heuristic distance between two points on an 8-connected grid.
    
    Args:
        start: The starting coordinate (row, col).
        goal: The target coordinate (row, col).
        
    Returns:
        A float in [0, infinity) representing the minimal movement cost to reach the goal using 8-directional movement.
    """
    dx = abs(start[0] - goal[0])
    dy = abs(start[1] - goal[1])
    return max(dx, dy) + _HEURISTIC_CORRECTION * min(dx, dy)


def weighted_a_star(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int], weight: float) -> tuple[float, int]:
    """Performs weighted A* search on an 8-connected grid.
    
    Args:
        grid: A 2D list representing the grid, where 0 is open and 1 is an obstacle.
        start: The starting coordinate (row, col).
        goal: The target coordinate (row, col).
        weight: The weight applied to the heuristic.
        
    Returns:
        A tuple containing the total path cost (float) and the number of expanded nodes (int).
        If no valid path exists, returns (infinity, expanded_nodes).
    """
    rows = len(grid)
    if rows == 0:
        return (float('inf'), 0)
    
    cols = len(grid[0])
    
    # Check bounds for start and goal
    if not (0 <= start[0] < rows and 0 <= start[1] < cols):
        return (float('inf'), 0)
    if not (0 <= goal[0] < rows and 0 <= goal[1] < cols):
        return (float('inf'), 0)

    # Check if start or goal are obstacles
    if grid[start[0]][start[1]] == 1:
        return (float('inf'), 0)
    if grid[goal[0]][goal[1]] == 1:
        return (float('inf'), 0)

    # 8 possible moves: (dx, dy, cost)
    # Straight moves cost 1, diagonal moves cost sqrt(2)
    _NEIGHBORS = [
        (1, 0, _COST_STRAIGHT), (-1, 0, _COST_STRAIGHT),
        (0, 1, _COST_STRAIGHT), (0, -1, _COST_STRAIGHT),
        (1, 1, _COST_DIAGONAL), (1, -1, _COST_DIAGONAL),
        (-1, 1, _COST_DIAGONAL), (-1, -1, _COST_DIAGONAL),
    ]

    # g_score: dictionary mapping coordinate to cost of best path found so far
    g_score: dict[tuple[int, int], float] = {start: 0.0}
    
    # closed set: coordinates that have been expanded
    closed: set[tuple[int, int]] = set()
    
    # priority queue: (f_score, tie_breaker, coordinate)
    # tie_breaker ensures stable order for equal f_scores (FIFO)
    counter: int = 0
    open_set: list[tuple[float, int, tuple[int, int]]] = []
    
    # Initial heuristic: distance * weight
    h_start = octile_distance(start, goal) * weight
    heapq.heappush(open_set, (h_start, counter, start))
    counter += 1
    
    expanded_nodes: int = 0

    while open_set:
        f, _, current = heapq.heappop(open_set)
        
        # Skip if already expanded
        if current in closed:
            continue
        
        closed.add(current)
        expanded_nodes += 1
        
        # Goal reached
        if current == goal:
            return (g_score[current], expanded_nodes)
        
        cx, cy = current
        
        for dx, dy, cost in _NEIGHBORS:
            nx, ny = cx + dx, cy + dy
            
            # Boundary check
            if nx < 0 or nx >= rows or ny < 0 or ny >= cols:
                continue
            
            # Obstacle check
            if grid[nx][ny] == 1:
                continue
            
            # Skip if already expanded
            if (nx, ny) in closed:
                continue
            
            # Calculate new cost
            tentative_g = g_score[current] + cost
            
            # Update if this path is better
            if (nx, ny) not in g_score or tentative_g < g_score[(nx, ny)]:
                g_score[(nx, ny)] = tentative_g
                
                # Calculate f-score: g + weight * h
                h = octile_distance((nx, ny), goal) * weight
                f_score = tentative_g + h
                
                heapq.heappush(open_set, (f_score, counter, (nx, ny)))
                counter += 1

    # No path found
    return (float('inf'), expanded_nodes)
