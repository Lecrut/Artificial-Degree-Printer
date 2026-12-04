"""Implements the octile distance heuristic for the grid and its weighted variant."""

SQRT_TWO: float = 2.0 ** 0.5

def octile_distance(node: tuple[int, int], goal: tuple[int, int]) -> float:
    """Returns the octile distance between node and goal, which is the minimum cost path length ignoring obstacles. The coordinates (x, y) correspond to (column, row). The distance is computed as sqrt(2) * min(dx, dy) + abs(dx - dy), where dx and dy are the absolute differences in coordinates."""
    dx: float = abs(node[0] - goal[0])
    dy: float = abs(node[1] - goal[1])
    return SQRT_TWO * min(dx, dy) + abs(dx - dy)

def weighted_heuristic(node: tuple[int, int], goal: tuple[int, int], weight: float) -> float:
    """Returns the weighted octile distance between node and goal, calculated as weight * octile_distance(node, goal). The weight parameter scales the heuristic value."""
    return weight * octile_distance(node, goal)
