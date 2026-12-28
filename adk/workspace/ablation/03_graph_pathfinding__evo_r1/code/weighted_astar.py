"""Implement Weighted A* search on an 8-connected obstacle grid using the octile distance heuristic and a configurable weight, returning the path, its cost, and the number of expanded nodes."""
import heapq
from heuristic import octile_distance
from typing import Optional

STRAIGHT_COST: float = 1.0
DIAGONAL_COST: float = 1.4142135623730951
NEIGHBORS: list[tuple[int, int]] = [
    (-1, 0), (1, 0), (0, -1), (0, 1),
    (-1, -1), (-1, 1), (1, -1), (1, 1),
]


class WeightedAStar:
    """Weighted A* pathfinder on a 2-D grid with 8-connected movement, using the octile distance heuristic and a configurable weight w >= 1.0."""

    grid: list[list[int]]
    weight: float
    heuristic: object = octile_distance

    def __init__(self, grid: list[list[int]], weight: float) -> None:
        """Initialise the solver with a 2-D integer grid and a weight for the weighted A* priority function."""
        if weight < 1.0:
            raise ValueError(f'weight must be >= 1.0, got {weight}')
        if not grid:
            raise ValueError('grid must not be empty')
        expected_length = len(grid[0])
        for row_idx, row in enumerate(grid):
            if len(row) != expected_length:
                raise ValueError(
                    f'Inconsistent row lengths: row 0 has length {expected_length}, '
                    f'but row {row_idx} has length {len(row)}'
                )
        self.grid = grid
        self.weight = weight

    def search(
        self, start: tuple[int, int], goal: tuple[int, int]
    ) -> tuple[Optional[list[tuple[int, int]]], float, int]:
        """Run Weighted A* from start to goal on the stored grid.

        Returns a 3-tuple (path, path_cost, expanded_count) where path is
        None if the goal is unreachable, path_cost is -1.0 on failure, and
        expanded_count is the number of nodes settled from the open set.
        """
        rows = len(self.grid)
        cols = len(self.grid[0])

        if not (0 <= start[0] < rows and 0 <= start[1] < cols):
            return (None, -1.0, 0)
        if not (0 <= goal[0] < rows and 0 <= goal[1] < cols):
            return (None, -1.0, 0)
        if self.grid[start[0]][start[1]] != 0:
            return (None, -1.0, 0)
        if self.grid[goal[0]][goal[1]] != 0:
            return (None, -1.0, 0)
        if start == goal:
            return ([start], 0.0, 0)

        g_score: dict[tuple[int, int], float] = {start: 0.0}
        parent: dict[tuple[int, int], tuple[int, int]] = {}
        h_start = octile_distance(
            abs(goal[0] - start[0]), abs(goal[1] - start[1])
        )
        open_set: list[tuple[float, float, tuple[int, int]]] = [
            (self.weight * h_start, 0.0, start)
        ]
        closed_set: set[tuple[int, int]] = set()
        expanded_count = 0

        while open_set:
            f, g, current = heapq.heappop(open_set)

            if current in closed_set:
                continue

            # Stale-entry guard: if the g stored with this entry is worse
            # than the best known g for this node, skip it.
            if g > g_score.get(current, float('inf')):
                continue

            closed_set.add(current)
            expanded_count += 1

            if current == goal:
                # Reconstruct path
                path: list[tuple[int, int]] = []
                node: tuple[int, int] = current
                while node != start:
                    path.append(node)
                    node = parent[node]
                path.append(start)
                path.reverse()
                # Recompute cost from path to guarantee correctness
                actual_cost = self._compute_path_cost(path)
                return (path, actual_cost, expanded_count)

            current_g = g_score[current]

            for dr, dc in NEIGHBORS:
                nr, nc = current[0] + dr, current[1] + dc
                neighbor = (nr, nc)

                if not (0 <= nr < rows and 0 <= nc < cols):
                    continue
                if self.grid[nr][nc] != 0:
                    continue
                if neighbor in closed_set:
                    continue

                move_cost = (
                    DIAGONAL_COST if (dr != 0 and dc != 0) else STRAIGHT_COST
                )
                tentative_g = current_g + move_cost

                if tentative_g < g_score.get(neighbor, float('inf')):
                    g_score[neighbor] = tentative_g
                    parent[neighbor] = current
                    h = octile_distance(
                        abs(goal[0] - nr), abs(goal[1] - nc)
                    )
                    f_score = tentative_g + self.weight * h
                    heapq.heappush(
                        open_set, (f_score, tentative_g, neighbor)
                    )

        return (None, -1.0, expanded_count)

    def _compute_path_cost(
        self, path: list[tuple[int, int]]
    ) -> float:
        """Recompute the cost of a path by summing step costs."""
        if len(path) < 2:
            return 0.0
        cost = 0.0
        for i in range(len(path) - 1):
            dr = abs(path[i + 1][0] - path[i][0])
            dc = abs(path[i + 1][1] - path[i][1])
            cost += DIAGONAL_COST if (dr == 1 and dc == 1) else STRAIGHT_COST
        return cost
