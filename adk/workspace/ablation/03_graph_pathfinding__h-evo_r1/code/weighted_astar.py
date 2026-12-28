"""Implements weighted A* pathfinding on an octile grid with configurable weight, straight cost 1 and diagonal cost sqrt(2), tracking nodes expanded and path cost."""
import heapq
import math
from typing import List, Tuple, Dict
STRAIGHT_COST: float = 1.0
DIAGONAL_COST: float = 1.4142135623730951
FREE_CELL: int = 0
BLOCKED_CELL: int = 1
OCTILE_K: float = 0.4142135623730951
WEIGHT_NEUTRAL: float = 1.0
_STRAIGHT_DIRS: List[Tuple[int, int]] = [(-1, 0), (1, 0), (0, -1), (0, 1)]
_DIAGONAL_DIRS: List[Tuple[int, int]] = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

def _octile_heuristic(r1: int, c1: int, r2: int, c2: int) -> float:
    """Compute the octile distance heuristic between two grid positions."""
    dx = abs(r1 - r2)
    dy = abs(c1 - c2)
    return STRAIGHT_COST * (dx + dy) + (DIAGONAL_COST - 2.0 * STRAIGHT_COST) * min(dx, dy)

class WeightedAStar:
    """Weighted A* solver on an octile grid where straight moves cost 1 and diagonal moves cost sqrt(2); the heuristic is the admissible octile distance scaled by a configurable weight factor >= 1.0."""

    def find_path(self, grid: List[List[int]], start: Tuple[int, int], goal: Tuple[int, int], weight: float) -> Tuple[List[Tuple[int, int]], float, int]:
        """Search for a path from start to goal on the given octile grid using weighted A*.

        Args:
            grid: 2-D list of ints; FREE_CELL (0) passable, BLOCKED_CELL (1) blocked.
            start: (row, col) of start cell.
            goal: (row, col) of goal cell.
            weight: Priority weight >= 1.0 for the heuristic.

        Returns:
            Tuple of (path, cost, nodes_expanded). path is list of (row, col)
            from start to goal inclusive, or [] if unreachable. cost is total
            movement cost (0.0 if no path). nodes_expanded is count of nodes
            popped from the priority queue.
        """
        rows = len(grid)
        cols = len(grid[0]) if rows > 0 else 0
        start_h = _octile_heuristic(start[0], start[1], goal[0], goal[1])
        open_set: List[Tuple[float, float, int, int]] = [(weight * start_h, 0.0, start[0], start[1])]
        g_scores: Dict[Tuple[int, int], float] = {start: 0.0}
        parents: Dict[Tuple[int, int], Tuple[int, int]] = {}
        closed: set = set()
        nodes_expanded = 0
        counter = 0
        while open_set:
            f_cost, g_cost, r, c = heapq.heappop(open_set)
            current = (r, c)
            if current in closed:
                continue
            if g_cost > g_scores.get(current, float('inf')):
                continue
            nodes_expanded += 1
            closed.add(current)
            if current == goal:
                path = self._reconstruct_path(parents, start, goal)
                return (path, g_scores[goal], nodes_expanded)
            for dr, dc in _STRAIGHT_DIRS:
                nr, nc = (r + dr, c + dc)
                if not (0 <= nr < rows and 0 <= nc < cols):
                    continue
                if grid[nr][nc] == BLOCKED_CELL:
                    continue
                neighbor = (nr, nc)
                if neighbor in closed:
                    continue
                tentative_g = g_cost + STRAIGHT_COST
                if tentative_g < g_scores.get(neighbor, float('inf')):
                    g_scores[neighbor] = tentative_g
                    parents[neighbor] = current
                    h = _octile_heuristic(nr, nc, goal[0], goal[1])
                    counter += 1
                    heapq.heappush(open_set, (tentative_g + weight * h, tentative_g, nr, nc))
            for dr, dc in _DIAGONAL_DIRS:
                nr, nc = (r + dr, c + dc)
                if not (0 <= nr < rows and 0 <= nc < cols):
                    continue
                if grid[nr][nc] == BLOCKED_CELL:
                    continue
                if grid[r + dr][c] == BLOCKED_CELL or grid[r][c + dc] == BLOCKED_CELL:
                    continue
                neighbor = (nr, nc)
                if neighbor in closed:
                    continue
                tentative_g = g_cost + DIAGONAL_COST
                if tentative_g < g_scores.get(neighbor, float('inf')):
                    g_scores[neighbor] = tentative_g
                    parents[neighbor] = current
                    h = _octile_heuristic(nr, nc, goal[0], goal[1])
                    counter += 1
                    heapq.heappush(open_set, (tentative_g + weight * h, tentative_g, nr, nc))
        return ([], 0.0, nodes_expanded)

    def _reconstruct_path(self, parents: Dict[Tuple[int, int], Tuple[int, int]], start: Tuple[int, int], goal: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Reconstruct path from start to goal using parent pointers."""
        path: List[Tuple[int, int]] = []
        current = goal
        while current != start:
            path.append(current)
            current = parents[current]
        path.append(start)
        path.reverse()
        return path
