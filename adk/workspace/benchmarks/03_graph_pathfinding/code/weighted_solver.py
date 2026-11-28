"""Implements the proposed Weighted Octile A* algorithm using the octile distance heuristic."""
import heapq
import math
from typing import Tuple
from config import A_STAR_WEIGHT, OCTILE_DIST_SCALE
CELL_FREE: int = 0
ZERO: int = 0
ONE: int = 1
TWO: int = 2

def _octile_distance(r1: int, c1: int, r2: int, c2: int) -> float:
    """Calculates the octile distance between two grid coordinates.

    Returns max(dr, dc) + (sqrt(2) - 1) * min(dr, dc).
    """
    dr: int = abs(r1 - r2)
    dc: int = abs(c1 - c2)
    return float(max(dr, dc) + (math.sqrt(TWO) - ONE) * min(dr, dc))

def weighted_a_star(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int], weight: float) -> tuple[float, int]:
    """Finds the path from `start` to `goal` on `grid` using Weighted Octile A*.

    Uses the octile distance heuristic scaled by `weight` and the module-level constant `OCTILE_DIST_SCALE` to prioritize search towards the goal. The f-cost is calculated as g_cost + weight * octile_distance * OCTILE_DIST_SCALE. Returns a tuple `(cost, nodes_expanded)` where `cost` is the actual path cost (sum of edge weights: 1 for orthogonal steps, sqrt(2) for diagonal steps) and `nodes_expanded` is the number of nodes popped from the priority queue during expansion. If no path exists between start and goal, returns `(float('inf'), nodes_expanded)` to be consistent with the baseline solver's return convention for unreachable pairs.
    """
    if not grid or not grid[ZERO]:
        return (float('inf'), ZERO)
    rows: int = len(grid)
    cols: int = len(grid[ZERO])
    open_set: list[tuple[float, int, tuple[int, int]]] = []
    initial_h: float = OCTILE_DIST_SCALE * _octile_distance(start[ZERO], start[ONE], goal[ZERO], goal[ONE])
    counter: int = ZERO
    heapq.heappush(open_set, (initial_h * weight, counter, start))
    g_score: dict[tuple[int, int], float] = {start: 0.0}
    nodes_expanded: int = ZERO
    directions: list[tuple[int, int]] = [(ONE, ZERO), (-ONE, ZERO), (ZERO, ONE), (ZERO, -ONE), (ONE, ONE), (ONE, -ONE), (-ONE, ONE), (-ONE, -ONE)]
    while open_set:
        _, _, current = heapq.heappop(open_set)
        nodes_expanded += ONE
        if current == goal:
            return (g_score[current], nodes_expanded)
        if g_score.get(current, float('inf')) < g_score[current]:
            continue
        current_row: int = current[ZERO]
        current_col: int = current[ONE]
        for dr, dc in directions:
            neighbor_row: int = current_row + dr
            neighbor_col: int = current_col + dc
            if not (ZERO <= neighbor_row < rows and ZERO <= neighbor_col < cols):
                continue
            if grid[neighbor_row][neighbor_col] != CELL_FREE:
                continue
            dx_step: int = abs(neighbor_row - current_row)
            dy_step: int = abs(neighbor_col - current_col)
            if dx_step == ONE and dy_step == ONE:
                step_cost: float = math.sqrt(TWO)
            else:
                step_cost = 1.0
            tentative_g: float = g_score[current] + step_cost
            neighbor: tuple[int, int] = (neighbor_row, neighbor_col)
            if tentative_g < g_score.get(neighbor, float('inf')):
                g_score[neighbor] = tentative_g
                h_value: float = OCTILE_DIST_SCALE * _octile_distance(neighbor_row, neighbor_col, goal[ZERO], goal[ONE])
                f_score: float = tentative_g + weight * h_value
                counter += ONE
                heapq.heappush(open_set, (f_score, counter, neighbor))
    return (float('inf'), nodes_expanded)
