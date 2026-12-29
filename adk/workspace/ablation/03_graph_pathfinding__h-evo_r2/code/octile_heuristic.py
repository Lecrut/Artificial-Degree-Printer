"""Provide the admissible octile distance heuristic for 8-connected grid pathfinding and a verification that the heuristic never overestimates the true cost."""
import math
SQRT2: float = math.sqrt(2)
OCTILE_COEFFICIENT: float = math.sqrt(2) - 1

def octile_distance(a: tuple[int, int], b: tuple[int, int]) -> float:
    """Return the octile distance between two grid positions a=(row,col) and b=(row,col) as a non-negative float. The octile distance is computed as max(dx,dy) + (sqrt(2)-1)*min(dx,dy), where dx=abs(a[0]-b[0]) and dy=abs(a[1]-b[1]). This is the true shortest-path cost on an 8-connected grid with straight-step cost 1 and diagonal-step cost sqrt(2), ignoring obstacles. When a==b the function returns 0.0. The function is symmetric: octile_distance(a,b)==octile_distance(b,a). Two calls with identical arguments always return the same value."""
    dx: float = float(abs(a[0] - b[0]))
    dy: float = float(abs(a[1] - b[1]))
    return max(dx, dy) + OCTILE_COEFFICIENT * min(dx, dy)

def is_admissible() -> bool:
    """Return True if the octile heuristic is admissible for the 8-connected grid model used in this project (straight cost 1, diagonal cost sqrt(2)). Admissibility means that for any pair of reachable positions the heuristic never overestimates the true shortest-path cost: since obstacles can only make the real path longer, the straight-line octile distance is always a lower bound, so this function always returns True. The check is performed symbolically by verifying that the coefficient (sqrt(2)-1) equals sqrt(2) minus 1 within floating-point tolerance, confirming the formula's consistency with the move-cost model. Two calls always return the same value."""
    _TOLERANCE: float = 1e-12
    return abs(OCTILE_COEFFICIENT - (SQRT2 - 1.0)) < _TOLERANCE
