"""Computes the octile distance heuristic for an 8-connected grid between a node and the goal."""
import math

_DIAGONAL_COST: float = math.sqrt(2.0)
_ORTHOGONAL_COST: float = 1.0


def octile_distance(pos: tuple[int, int], goal: tuple[int, int]) -> float:
    """Returns the octile distance (the admissible heuristic for 8-connected movement) between the position pos and the goal. The input is a tuple of two integers (row, column) for the grid coordinates. The distance accounts for orthogonal moves costing 1.0 and diagonal moves costing sqrt(2). The result is a float, always non-negative; it is 0.0 when pos equals goal."""
    dx: int = abs(pos[0] - goal[0])
    dy: int = abs(pos[1] - goal[1])
    min_dist: int = min(dx, dy)
    max_dist: int = max(dx, dy)
    return _DIAGONAL_COST * float(min_dist) + _ORTHOGONAL_COST * float(max_dist - min_dist)
