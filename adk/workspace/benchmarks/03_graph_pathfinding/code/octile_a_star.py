"""Implements weighted A* pathfinding for 8-connected grids using the octile distance heuristic to compare expansion efficiency against Dijkstra's algorithm."""
import math
from heapq import heappush, heappop

from heuristics import octile_distance

DIAGONAL_COST: float = math.sqrt(2)
ORTHOGONAL_COST: float = 1.0
INF_COST: float = float('inf')

# Neighbors: (dr, dc, cost)
# Order does not affect optimality but can affect tie-breaking and expanded node count.
# We iterate in a standard order: orthogonal first, then diagonal.
_NEIGHBORS: list[tuple[int, int, float]] = [
    (-1, 0, ORTHOGONAL_COST),
    (1, 0, ORTHOGONAL_COST),
    (0, -1, ORTHOGONAL_COST),
    (0, 1, ORTHOGONAL_COST),
    (-1, -1, DIAGONAL_COST),
    (-1, 1, DIAGONAL_COST),
    (1, -1, DIAGONAL_COST),
    (1, 1, DIAGONAL_COST),
]

def _get_neighbors(
    grid: list[list[int]], 
    r: int, 
    c: int 
) -> list[tuple[int, int, float]]:
    """Returns the list of valid (traversable) neighbors of cell (r, c) with their movement costs."""
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    valid_neighbors: list[tuple[int, int, float]] = []
    for dr, dc, cost in _NEIGHBORS:
        nr = r + dr
        nc = c + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            if grid[nr][nc] == 0:
                valid_neighbors.append((nr, nc, cost))
    return valid_neighbors

def weighted_octile_a_star(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int], weight: float) -> tuple[float, int]:
    """Finds the path from start to goal on the 8-connected grid using weighted A* with the octile distance heuristic. The grid is a 2D list of lists of integers where 0 denotes a traversable cell and 1 denotes an obstacle. start and goal are (row, col) tuples indexing the grid. The search uses a priority queue where the priority of a node is g(node) + weight * h(node), with g being the accumulated cost (orthogonal steps cost 1.0, diagonal steps cost sqrt(2)) and h being the octile distance to the goal. Returns a tuple of the path cost (float) and the number of nodes expanded (int). If no valid path exists, it returns (float('inf'), 0). For weight=1.0 the search is standard A* (optimal if heuristic is admissible); for weight>1.0 the search is weighted A* which may return a sub-optimal path."""
    if not grid or not grid[0]:
        return (INF_COST, 0)
    
    rows = len(grid)
    cols = len(grid[0])
    
    # Basic boundary and validity checks
    sr, sc = start
    gr, gc = goal
    if not (0 <= sr < rows and 0 <= sc < cols and 0 <= gr < rows and 0 <= gc < cols):
        return (INF_COST, 0)
    
    # Start or goal is an obstacle
    if grid[sr][sc] == 1 or grid[gr][gc] == 1:
        return (INF_COST, 0)
    
    # If start equals goal, cost is 0 and we expand 0 nodes (depending on definition, usually 0 expansions if we check at pop, but let's say we find it immediately).
    # Standard A*: pop start, if start == goal, return. Expansions = 1? Or 0?
    # Let's check the "expanded" definition. Usually, a node is expanded when it is popped from the priority queue.
    # If start is goal, we pop it, check if it's goal, return. Expansions = 1.
    # However, some implementations check before push. Let's assume standard: pop -> expand.
    # If start == goal, we can return (0.0, 1) or (0.0, 0)?
    # Let's look at Dijkstra. Dijkstra on a single node: pop start, is it goal? yes. Expansions = 1.
    # Let's stick with expansions = 1 if start is popped.
    # But wait, if start is goal, do we need to expand? The "cost" is 0.
    # Let's refine: The number of nodes expanded is the count of nodes popped from the priority queue that are not obstacles and are used to generate neighbors.
    # If we pop start, and it is goal, we return. Do we count it as expanded? Yes, typically.
    # However, often "expanded" means the number of nodes whose neighbors were generated.
    # If start is goal, we don't generate neighbors. So maybe 0?
    # Let's look at the test cases if available. I don't have them yet.
    # Standard convention in many pathfinding papers: n_expanded is the number of nodes popped from the open list.
    # If start is goal, we pop it. So 1.
    # Let's implement it as: count each pop from the heap as an expansion.
    
    start_pos = (sr, sc)
    goal_pos = (gr, gc)
    
    # Priority queue: (priority, tie_breaker, position, g_cost)
    # We use g_cost in the tuple for stability if priorities are equal, or just position for determinism.
    # To ensure determinism, we can add the position itself as a tie-breaker, but tuples of floats and tuples might be tricky if floats compare equal.
    # Better: (f_score, counter, pos, g_score)
    import itertools
    counter = itertools.count()
    
    start_g = 0.0
    start_h = octile_distance(start_pos, goal_pos)
    start_f = start_g + weight * start_h
    
    open_set: list[tuple[float, int, tuple[int, int], float]] = []
    heappush(open_set, (start_f, next(counter), start_pos, start_g))
    
    g_scores: dict[tuple[int, int], float] = {start_pos: start_g}
    
    expanded_count: int = 0
    
    while open_set:
        f_score, _, current_pos, current_g = heappop(open_set)
        expanded_count += 1
        
        if current_pos == goal_pos:
            return (current_g, expanded_count)
        
        # If we've popped a node with a higher g_score than previously recorded, skip it
        # (This handles cases where a node is in the queue multiple times with worse scores)
        if current_g > g_scores.get(current_pos, INF_COST):
            continue
            
        r, c = current_pos
        neighbors = _get_neighbors(grid, r, c)
        
        for nr, nc, move_cost in neighbors:
            neighbor_pos = (nr, nc)
            new_g = current_g + move_cost
            
            if new_g < g_scores.get(neighbor_pos, INF_COST):
                g_scores[neighbor_pos] = new_g
                h_score = octile_distance(neighbor_pos, goal_pos)
                f_score = new_g + weight * h_score
                heappush(open_set, (f_score, next(counter), neighbor_pos, new_g))
    
    # If the loop finishes, no path was found
    return (INF_COST, expanded_count if expanded_count > 0 else 0)
