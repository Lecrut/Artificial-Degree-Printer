"""Implementacja algorytmu Dijkstry na siatce 8-skierunkowej (koszt prosty=1, skos=sqrt2) zwracajaca koszt sciezki i liczbe rozwinietych wezlow."""
from grid import FREE, SQRT2
import heapq
import math

def dijkstra_search(grid: list, start: tuple, goal: tuple) -> tuple:
    """Runs Dijkstra's uniform-cost shortest-path algorithm on an 8-directional grid."""
    rows = len(grid)
    cols = len(grid[0])
    sr, sc = start
    gr, gc = goal
    if not (0 <= sr < rows and 0 <= sc < cols):
        return (math.inf, 0, [])
    if not (0 <= gr < rows and 0 <= gc < cols):
        return (math.inf, 0, [])
    if grid[sr][sc] == 1 or grid[gr][gc] == 1:
        return (math.inf, 0, [])
    if start == goal:
        return (0.0, 1, [start])
    directions = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0), (-1, -1, SQRT2), (-1, 1, SQRT2), (1, -1, SQRT2), (1, 1, SQRT2)]
    dist: list[list[float]] = [[math.inf] * cols for _ in range(rows)]
    prev: list[list[tuple | None]] = [[None] * cols for _ in range(rows)]
    dist[sr][sc] = 0.0
    heap: list[tuple[float, int, int]] = [(0.0, sr, sc)]
    expanded_count = 0
    while heap:
        cost, r, c = heapq.heappop(heap)
        if cost > dist[r][c]:
            continue
        expanded_count += 1
        if r == gr and c == gc:
            path: list[tuple] = []
            node: tuple | None = goal
            while node is not None:
                path.append(node)
                node = prev[node[0]][node[1]]
            path.reverse()
            return (dist[gr][gc], expanded_count, path)
        for dr, dc, move_cost in directions:
            nr, nc = (r + dr, c + dc)
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if grid[nr][nc] == 1:
                continue
            if dr != 0 and dc != 0:
                if grid[r][nc] == 1 or grid[nr][c] == 1:
                    continue
            new_cost = cost + move_cost
            if new_cost < dist[nr][nc]:
                dist[nr][nc] = new_cost
                prev[nr][nc] = (r, c)
                heapq.heappush(heap, (new_cost, nr, nc))
    return (math.inf, expanded_count, [])
