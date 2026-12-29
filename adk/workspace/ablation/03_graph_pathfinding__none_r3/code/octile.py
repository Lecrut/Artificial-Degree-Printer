"""Provide the octile-distance heuristic function used as the admissible estimate by the Weighted A* algorithm."""
import math

def octile_distance(r1: int, c1: int, r2: int, c2: int) -> float:
    """Return the octile distance between two grid coordinates (r1, c1) and (r2, c2) as a float in [0, inf). Octile distance is the optimal cost on an 8-connected grid where a cardinal step costs 1 and a diagonal step costs sqrt(2). It is computed as (dx + dy) + (sqrt(2) - 2) * min(dx, dy), where dx = abs(r1 - r2) and dy = abs(c1 - c2). When one coordinate is identical (dx == 0 or dy == 0) the result is the Manhattan distance. When the two points are the same the result is 0.0. The function is symmetric: octile_distance(r1, c1, r2, c2) == octile_distance(r2, c2, r1, c1). Coordinates are integer row/column indices; no validation is performed on bounds. The function is deterministic: two calls with the same arguments always return the same float. This heuristic is admissible and consistent on grids with cardinal cost 1 and diagonal cost sqrt(2), making it suitable for A* and Weighted A*."""
    dx: int = abs(r1 - r2)
    dy: int = abs(c1 - c2)
    return float(dx + dy + (math.sqrt(2.0) - 2.0) * min(dx, dy))
