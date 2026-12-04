import math
import pytest
from heuristics import octile_distance, weighted_heuristic

class TestOctileDistance:
    def test_same_node(self) -> None:
        """The distance between a node and itself must be 0."""
        assert octile_distance((0, 0), (0, 0)) == 0.0

    def test_horizontal_move(self) -> None:
        """Horizontal moves cost 1 per step.
        (1, 0) to (3, 0) -> dx=2, dy=0 -> sqrt(2)*0 + abs(2) = 2.0
        """
        assert octile_distance((1, 0), (3, 0)) == 2.0

    def test_vertical_move(self) -> None:
        """Vertical moves cost 1 per step.
        (0, 1) to (0, 4) -> dx=0, dy=3 -> sqrt(2)*0 + abs(3) = 3.0
        """
        assert octile_distance((0, 1), (0, 4)) == 3.0

    def test_diagonal_move(self) -> None:
        """Diagonal moves cost sqrt(2) per step.
        (0, 0) to (2, 2) -> dx=2, dy=2 -> sqrt(2)*2 + 0 = 2*sqrt(2)
        """
        expected = 2.0 * math.sqrt(2)
        assert math.isclose(octile_distance((0, 0), (2, 2)), expected, rel_tol=1e-9)

    def test_mixed_move(self) -> None:
        """Mixed moves: 3 diagonal + 1 horizontal.
        (0, 0) to (4, 3) -> dx=4, dy=3 -> sqrt(2)*3 + 1 = 3*sqrt(2) + 1
        """
        expected = 3.0 * math.sqrt(2) + 1.0
        assert math.isclose(octile_distance((0, 0), (4, 3)), expected, rel_tol=1e-9)

    def test_negative_coordinates(self) -> None:
        """Distances should be symmetric and work with negative coordinates.
        (-1, -1) to (1, 1) -> dx=2, dy=2 -> 2*sqrt(2)
        """
        expected = 2.0 * math.sqrt(2)
        assert math.isclose(octile_distance((-1, -1), (1, 1)), expected, rel_tol=1e-9)

    def test_symmetry(self) -> None:
        """Distance must be symmetric: dist(a, b) == dist(b, a)."""
        a = (3, 5)
        b = (-1, 2)
        assert math.isclose(octile_distance(a, b), octile_distance(b, a), rel_tol=1e-9)

class TestWeightedHeuristic:
    def test_weight_one_equals_octile(self) -> None:
        """With weight=1, the heuristic must equal the octile distance."""
        node = (5, 10)
        goal = (0, 0)
        assert math.isclose(weighted_heuristic(node, goal, 1.0), octile_distance(node, goal), rel_tol=1e-9)

    def test_weight_zero(self) -> None:
        """With weight=0, the heuristic must be 0."""
        assert weighted_heuristic((10, 10), (0, 0), 0.0) == 0.0

    def test_weight_scaling(self) -> None:
        """Heuristic must scale linearly with weight."""
        node = (0, 0)
        goal = (3, 4)
        base_dist = octile_distance(node, goal)
        for w in [0.5, 1.0, 2.0, 5.0]:
            assert math.isclose(weighted_heuristic(node, goal, w), w * base_dist, rel_tol=1e-9)

    def test_non_unit_weight_known_value(self) -> None:
        """Check a specific weighted value.
        (0, 0) to (1, 0) -> dist=1.0, weight=1.5 -> 1.5
        """
        assert math.isclose(weighted_heuristic((0, 0), (1, 0), 1.5), 1.5, rel_tol=1e-9)
