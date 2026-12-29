"""Provide the octile distance heuristic h_oct(dx, dy) that estimates the minimum traversal cost from one grid cell to another on an 8-connected grid, where straight moves cost 1.0 and diagonal moves cost sqrt(2)."""
SQRT2: float = 1.4142135623730951

def octile_distance(dx: int, dy: int) -> float:
    """Compute the octile distance between two cells on an 8-connected grid.

    Takes absolute coordinate differences and returns the minimum traversal cost
    assuming no obstacles: max(dx, dy) diagonal steps plus abs(dx - dy) straight steps.
    Negative inputs are converted to their absolute values first.
    """
    dx = abs(dx)
    dy = abs(dy)
    if dx == 0 and dy == 0:
        return 0.0
    diagonal = min(dx, dy)
    straight = abs(dx - dy)
    return diagonal * SQRT2 + straight * 1.0
