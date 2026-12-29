"""Unit tests for octile_heuristic module.

Tests cover the constants SQRT2, OCTILE_COEFFICIENT, and the functions
octile_distance and is_admissible, verifying correctness, symmetry,
zero-distance identity, and admissibility properties.
"""

import math
import pytest
import numpy as np

from octile_heuristic import (
    SQRT2,
    OCTILE_COEFFICIENT,
    octile_distance,
    is_admissible,
)


class TestConstants:
    """Tests for module-level constants."""

    def test_sqrt2_value(self):
        assert isinstance(SQRT2, float)
        assert math.isclose(SQRT2, math.sqrt(2), rel_tol=1e-12)

    def test_octile_coefficient_value(self):
        assert isinstance(OCTILE_COEFFICIENT, float)
        assert math.isclose(OCTILE_COEFFICIENT, math.sqrt(2) - 1, rel_tol=1e-12)


class TestOctileDistance:
    """Tests for the octile_distance function."""

    def test_same_point_returns_zero(self):
        """When a == b the octile distance must be exactly 0.0."""
        for pos in [(0, 0), (5, 5), (-3, 7), (100, 200)]:
            result = octile_distance(pos, pos)
            assert result == 0.0

    def test_return_type_is_float(self):
        """octile_distance must return a float."""
        result = octile_distance((0, 0), (3, 4))
        assert isinstance(result, float)

    def test_non_negative(self):
        """Octile distance must be non-negative for any pair of positions."""
        pairs = [
            ((0, 0), (1, 2)),
            ((5, 5), (3, 8)),
            ((-2, -3), (4, 1)),
            ((10, 10), (10, 10)),
        ]
        for a, b in pairs:
            assert octile_distance(a, b) >= 0.0

    def test_horizontal_move(self):
        """Pure horizontal movement: distance equals dx * 1."""
        dx = 5
        result = octile_distance((0, 0), (0, dx))
        assert math.isclose(result, float(dx), rel_tol=1e-12)

    def test_vertical_move(self):
        """Pure vertical movement: distance equals dy * 1."""
        dy = 7
        result = octile_distance((0, 0), (dy, 0))
        assert math.isclose(result, float(dy), rel_tol=1e-12)

    def test_diagonal_move(self):
        """Equal horizontal and vertical displacement: distance equals dx * sqrt(2)."""
        n = 4
        expected = n * math.sqrt(2)
        result = octile_distance((0, 0), (n, n))
        assert math.isclose(result, expected, rel_tol=1e-12)

    def test_formula_verification(self):
        """Verify the formula max(dx,dy) + (sqrt(2)-1)*min(dx,dy) for a known case."""
        a = (1, 2)
        b = (5, 8)
        dx = abs(a[0] - b[0])  # 4
        dy = abs(a[1] - b[1])  # 6
        expected = max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)
        result = octile_distance(a, b)
        assert math.isclose(result, expected, rel_tol=1e-12)

    def test_symmetry(self):
        """octile_distance(a, b) must equal octile_distance(b, a)."""
        pairs = [
            ((0, 0), (3, 4)),
            ((5, 5), (2, 9)),
            ((-1, -2), (3, -5)),
            ((10, 0), (0, 10)),
        ]
        for a, b in pairs:
            assert math.isclose(
                octile_distance(a, b),
                octile_distance(b, a),
                rel_tol=1e-12,
            )

    def test_deterministic(self):
        """Two calls with identical arguments return the same value."""
        a = (3, 7)
        b = (11, 2)
        first = octile_distance(a, b)
        second = octile_distance(a, b)
        assert first == second

    def test_known_value_admissible_lower_bound(self):
        """For adjacent diagonal, octile distance equals sqrt(2).
        This is the true shortest-path cost on an 8-connected grid."""
        result = octile_distance((0, 0), (1, 1))
        assert math.isclose(result, math.sqrt(2), rel_tol=1e-12)

    def test_known_value_mixed_move(self):
        """For a move with dx=2, dy=3: 2 diagonal steps + 1 straight step."""
        # max(2,3) + (sqrt(2)-1)*min(2,3) = 3 + (sqrt(2)-1)*2 = 3 + 2*sqrt(2) - 2 = 1 + 2*sqrt(2)
        expected = 3 + (math.sqrt(2) - 1) * 2
        result = octile_distance((0, 0), (2, 3))
        assert math.isclose(result, expected, rel_tol=1e-12)

    def test_large_distance(self):
        """Large grid coordinates produce a reasonable finite distance."""
        a = (0, 0)
        b = (1000, 500)
        result = octile_distance(a, b)
        assert result > 0.0
        assert math.isfinite(result)
        # Should be approximately sqrt(2)*500 + 500 = 500*(sqrt(2)+1)
        dx, dy = 1000, 500
        expected = max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)
        assert math.isclose(result, expected, rel_tol=1e-12)

    def test_negative_coordinates(self):
        """Works correctly with negative coordinate values."""
        a = (-5, -3)
        b = (-2, -7)
        dx = abs(a[0] - b[0])  # 3
        dy = abs(a[1] - b[1])  # 4
        expected = max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)
        result = octile_distance(a, b)
        assert math.isclose(result, expected, rel_tol=1e-12)

    def test_is_never_greater_than_manhattan(self):
        """Octile distance must be less than or equal to Manhattan distance.
        This confirms it is a tighter lower bound than Manhattan for 8-connected grids."""
        pairs = [
            ((0, 0), (3, 5)),
            ((1, 2), (7, 10)),
            ((0, 0), (1, 10)),
        ]
        for a, b in pairs:
            manhattan = abs(a[0] - b[0]) + abs(a[1] - b[1])
            octile = octile_distance(a, b)
            assert octile <= manhattan + 1e-12

    def test_is_never_less_than_max_of_deltas(self):
        """Octile distance must be at least max(dx, dy) since each step
        covers at most 1 unit in either axis."""
        pairs = [
            ((0, 0), (5, 3)),
            ((0, 0), (1, 8)),
            ((2, 3), (10, 7)),
        ]
        for a, b in pairs:
            dx = abs(a[0] - b[0])
            dy = abs(a[1] - b[1])
            octile = octile_distance(a, b)
            assert octile >= max(dx, dy) - 1e-12


class TestIsAdmissible:
    """Tests for the is_admissible function."""

    def test_returns_true(self):
        """is_admissible must return True (the heuristic is admissible)."""
        result = is_admissible()
        assert result is True

    def test_return_type_is_bool(self):
        """is_admissible must return a boolean."""
        result = is_admissible()
        assert isinstance(result, bool)

    def test_deterministic(self):
        """Two calls always return the same value."""
        first = is_admissible()
        second = is_admissible()
        assert first == second
