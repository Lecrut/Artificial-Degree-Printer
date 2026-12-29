"""Implement Weighted A* with priority function f(n) = g(n) + W * octile(n, goal) on 8-connected grids with cardinal cost 1 and diagonal cost sqrt(2), returning a structured result comparable to the Dijkstra baseline."""
import math
import heapq
from octile import octile_distance
CARDINAL_COST: float = 1.0
DIAGONAL_COST: float = 1.4142135623730951
DEFAULT_WEIGHT: float = 1.0

def run(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int], weight: float) -> dict:
    """Run Weighted A* on an 8-connected grid from start to goal with the given weight factor W."""
    rows = len(grid)
    cols = len(grid[0])
    sr, sc = start
    gr, gc = goal
    if grid[sr][sc] == 1 or grid[gr][gc] == 1:
        return {'nodes_expanded': 0, 'path': None, 'path_cost': None, 'success': False}
    if start == goal:
        return {'nodes_expanded': 1, 'path': [start], 'path_cost': 0.0, 'success': True}
    dirs = [(-1, 0, CARDINAL_COST), (1, 0, CARDINAL_COST), (0, -1, CARDINAL_COST), (0, 1, CARDINAL_COST), (-1, -1, DIAGONAL_COST), (-1, 1, DIAGONAL_COST), (1, -1, DIAGONAL_COST), (1, 1, DIAGONAL_COST)]
    g_score: dict[tuple[int, int], float] = {start: 0.0}
    came_from: dict[tuple[int, int], tuple[int, int]] = {}
    closed: set[tuple[int, int]] = set()
    h0 = octile_distance(sr, sc, gr, gc)
    counter: int = 0
    open_heap: list[tuple[float, int, tuple[int, int]]] = [(h0, counter, start)]
    nodes_expanded: int = 0
    while open_heap:
        _, _, current = heapq.heappop(open_heap)
        if current in closed:
            continue
        closed.add(current)
        nodes_expanded += 1
        if current == goal:
            path: list[tuple[int, int]] = []
            node: tuple[int, int] = goal
            while node != start:
                path.append(node)
                node = came_from[node]
            path.append(start)
            path.reverse()
            return {'nodes_expanded': nodes_expanded, 'path': path, 'path_cost': g_score[goal], 'success': True}
        cr, cc = current
        for dr, dc, cost in dirs:
            nr, nc = (cr + dr, cc + dc)
            if nr < 0 or nr >= rows or nc < 0 or nc >= cols:
                continue
            if grid[nr][nc] == 1:
                continue
            if abs(dr) + abs(dc) == 2:
                if grid[cr + dr][cc] == 1 or grid[cr][cc + dc] == 1:
                    continue
            neighbor = (nr, nc)
            tentative_g = g_score[current] + cost
            if tentative_g < g_score.get(neighbor, math.inf):
                if neighbor in closed:
                    closed.remove(neighbor)
                g_score[neighbor] = tentative_g
                came_from[neighbor] = current
                h = octile_distance(nr, nc, gr, gc)
                f = tentative_g + weight * h
                counter += 1
                heapq.heappush(open_heap, (f, counter, neighbor))
    return {'nodes_expanded': nodes_expanded, 'path': None, 'path_cost': None, 'success': False}
