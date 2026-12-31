"""Computation of the standard octile distance heuristic for 8-connected grids with unit cardinal and √2 diagonal move costs."""
from parameters import DIAGONAL_COST

def octile_distance(pos1: tuple[int, int], pos2: tuple[int, int]) -> float:
    """Return the octile distance between two integer grid positions pos1 and pos2 as a float."""
    dx = abs(pos1[0] - pos2[0])
    dy = abs(pos1[1] - pos2[1])
    return max(dx, dy) + (DIAGONAL_COST - 1) * min(dx, dy)
