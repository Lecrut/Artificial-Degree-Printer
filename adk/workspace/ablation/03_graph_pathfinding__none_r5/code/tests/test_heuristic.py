import pytest
import math
from heuristic import octile_distance
from parameters import DIAGONAL_COST

class TestOctileDistance:
    """Tests for the octile_distance function from heuristic.py."""

    def test_identical_positions_returns_zero(self) -> None:
        """When pos1 equals pos2, the octile distance must be 0.0."""
        result = octile_distance((5, 5), (5, 5))
        assert result == 0.0
        assert isinstance(result, float)

    def test_pure_horizontal_movement(self) -> None:
        """For purely horizontal displacement, distance equals dx * 1 (cardinal cost)."""
        pos1 = (7, 0)
        pos2 = (0, 0)
        result = octile_distance(pos1, pos2)
        expected = 7.0
        assert math.isclose(result, expected, rel_tol=1e-09)

    def test_pure_vertical_movement(self) -> None:
        """For purely vertical displacement, distance equals dy * 1 (cardinal cost)."""
        pos1 = (0, 0)
        pos2 = (9, 0)
        result = octile_distance(pos1, pos2)
        expected = 9.0
        assert math.isclose(result, expected, rel_tol=1e-09)

    def test_pure_diagonal_movement(self) -> None:
        """When dx == dy, distance is dx * DIAGONAL_COST (all diagonal steps)."""
        pos1 = (0, 0)
        pos2 = (5, 5)
        result = octile_distance(pos1, pos2)
        expected = 5.0 * DIAGONAL_COST
        assert math.isclose(result, expected, rel_tol=1e-09)

    def test_mixed_movement_formula(self) -> None:
        """For general positions, distance = min(dx,dy)*DIAGONAL_COST + abs(dx-dy)*1."""
        pos1 = (2, 3)
        pos2 = (8, 10)
        dx = abs(pos1[0] - pos2[0])
        dy = abs(pos1[1] - pos2[1])
        result = octile_distance(pos1, pos2)
        expected = min(dx, dy) * DIAGONAL_COST + abs(dx - dy)
        assert math.isclose(result, expected, rel_tol=1e-09)

    def test_symmetry(self) -> None:
        """octile_distance(a, b) must equal octile_distance(b, a)."""
        pos1 = (3, 7)
        pos2 = (15, 2)
        assert math.isclose(octile_distance(pos1, pos2), octile_distance(pos2, pos1), rel_tol=1e-09)

    def test_return_type_is_float(self) -> None:
        """The function must return a float, not an int or other type."""
        result = octile_distance((0, 0), (3, 4))
        assert isinstance(result, float)

    def test_non_negative(self) -> None:
        """Octile distance is always non-negative for any positions."""
        positions = [((0, 0), (10, 20)), ((5, 5), (0, 0)), ((100, 200), (50, 150)), ((0, 0), (0, 0))]
        for p1, p2 in positions:
            result = octile_distance(p1, p2)
            assert result >= 0.0

    def test_obeys_triangle_inequality(self) -> None:
        """Octile distance satisfies the triangle inequality: d(a,c) <= d(a,b) + d(b,c)."""
        a = (0, 0)
        b = (3, 4)
        c = (7, 2)
        d_ac = octile_distance(a, c)
        d_ab_plus_bc = octile_distance(a, b) + octile_distance(b, c)
        assert d_ac <= d_ab_plus_bc + 1e-09

    def test_larger_diagonal_distance(self) -> None:
        """Verify a concrete diagonal case: (0,0) to (10,10) is 10*sqrt(2)."""
        result = octile_distance((0, 0), (10, 10))
        expected = 10.0 * DIAGONAL_COST
        assert math.isclose(result, expected, rel_tol=1e-09)

    def test_negative_coordinates(self) -> None:
        """Function works correctly with negative coordinate values."""
        pos1 = (-5, -3)
        pos2 = (-1, -8)
        dx = abs(pos1[0] - pos2[0])
        dy = abs(pos1[1] - pos2[1])
        result = octile_distance(pos1, pos2)
        expected = min(dx, dy) * DIAGONAL_COST + abs(dx - dy)
        assert math.isclose(result, expected, rel_tol=1e-09)

    def test_manhattan_overestimate_distinguishes_octile(self) -> None:
        """Octile distance must be strictly less than Manhattan distance for diagonal paths.

        For pos1=(0,0) and pos2=(3,3), Manhattan distance = 3+3 = 6, while
        octile distance = 3*sqrt(2) ~ 4.243. An implementation that returns
        Manhattan distance (or zero) would fail this assertion.
        """
        pos1 = (0, 0)
        pos2 = (3, 3)
        manhattan = 3 + 3
        result = octile_distance(pos1, pos2)
        expected_octile = 3.0 * DIAGONAL_COST
        assert math.isclose(result, expected_octile, rel_tol=1e-09)
        assert result < manhattan

    def test_single_step_cardinal(self) -> None:
        """A single cardinal step yields exactly 1.0."""
        result = octile_distance((4, 4), (4, 5))
        assert math.isclose(result, 1.0, rel_tol=1e-09)

    def test_single_step_diagonal(self) -> None:
        """A single diagonal step yields exactly DIAGONAL_COST."""
        result = octile_distance((4, 4), (5, 5))
        assert math.isclose(result, DIAGONAL_COST, rel_tol=1e-09)

    def test_dominant_axis_mixed(self) -> None:
        """When dx >> dy, result is dy*sqrt(2) + (dx-dy), verifying mixed formula."""
        pos1 = (0, 0)
        pos2 = (10, 3)
        dx, dy = (10, 3)
        result = octile_distance(pos1, pos2)
        expected = dy * DIAGONAL_COST + (dx - dy) * 1.0
        assert math.isclose(result, expected, rel_tol=1e-09)
        assert result > dx * 1.0
        assert result < dx + dy

    def test_is_admissible_lower_bound(self) -> None:
        """Octile distance is a lower bound: for any two points the octile distance
        must not exceed the actual optimal path cost (Euclidean-ish). This ensures
        the heuristic is admissible for A*."""
        n = 7
        result = octile_distance((0, 0), (n, n))
        true_cost = n * DIAGONAL_COST
        assert math.isclose(result, true_cost, rel_tol=1e-09)

    def test_known_value_with_explicit_numbers(self) -> None:
        """Concrete known case: (1,1) to (4,5) gives dx=3, dy=4.
        octile = min(3,4)*sqrt(2) + |3-4|*1 = 3*sqrt(2) + 1."""
        pos1 = (1, 1)
        pos2 = (4, 5)
        result = octile_distance(pos1, pos2)
        expected = 3.0 * DIAGONAL_COST + 1.0
        assert math.isclose(result, expected, rel_tol=1e-09)
