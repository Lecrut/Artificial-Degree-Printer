import math

import pytest

from octile import octile_distance


def test_identical_point_returns_zero():
    """When two coordinates are the same, octile distance is 0.0."""
    result = octile_distance(5, 7, 5, 7)
    assert isinstance(result, float)
    assert result == 0.0


def test_zero_identical_point_returns_zero():
    """Origin to origin gives 0.0."""
    assert octile_distance(0, 0, 0, 0) == 0.0


def test_pure_horizontal_distance():
    """Moving only in columns: octile distance equals column difference."""
    result = octile_distance(3, 1, 3, 7)
    assert math.isclose(result, 6.0, rel_tol=1e-12)


def test_pure_vertical_distance():
    """Moving only in rows: octile distance equals row difference."""
    result = octile_distance(1, 3, 7, 3)
    assert math.isclose(result, 6.0, rel_tol=1e-12)


def test_pure_diagonal_distance():
    """Pure diagonal move (dx == dy): each step costs sqrt(2), so result = dx * sqrt(2)."""
    dx = 5
    result = octile_distance(0, 0, dx, dx)
    expected = dx * math.sqrt(2)
    assert math.isclose(result, expected, rel_tol=1e-12)


def test_general_octile_formula():
    """For arbitrary dx, dy the formula (dx + dy) + (sqrt(2) - 2) * min(dx, dy) holds."""
    dx, dy = 4, 7
    result = octile_distance(10, 20, 10 + dx, 20 + dy)
    expected = (dx + dy) + (math.sqrt(2) - 2) * min(dx, dy)
    assert math.isclose(result, expected, rel_tol=1e-12)


def test_symmetry():
    """octile_distance(r1, c1, r2, c2) == octile_distance(r2, c2, r1, c1)."""
    forward = octile_distance(2, 3, 8, 11)
    backward = octile_distance(8, 11, 2, 3)
    assert math.isclose(forward, backward, rel_tol=1e-12)


def test_symmetry_with_negative_coordinates():
    """Symmetry holds even when coordinates are negative."""
    forward = octile_distance(-3, -7, 4, 2)
    backward = octile_distance(4, 2, -3, -7)
    assert math.isclose(forward, backward, rel_tol=1e-12)


def test_octile_le_manhattan():
    """Octile distance is always <= Manhattan distance (since sqrt(2) < 2)."""
    dx, dy = 5, 9
    result = octile_distance(0, 0, dx, dy)
    manhattan = dx + dy
    assert result <= manhattan + 1e-12


def test_octile_ge_max_axis_distance():
    """Octile distance >= max(dx, dy) because the longer axis must be traversed."""
    dx, dy = 3, 8
    result = octile_distance(1, 1, 1 + dx, 1 + dy)
    assert result >= max(dx, dy) - 1e-12


def test_deterministic():
    """Two calls with the same arguments return exactly the same float."""
    a = octile_distance(5, 10, 15, 20)
    b = octile_distance(5, 10, 15, 20)
    assert a == b


def test_returns_float_type():
    """Return type is float, not int."""
    result = octile_distance(0, 0, 3, 4)
    assert type(result) is float


def test_admissible_underestimate_for_straight_path():
    """On an empty grid a straight horizontal path of length 10 has cost 10;
    octile distance from (0,0) to (0,10) is exactly 10, matching the optimal cost.
    This makes the heuristic admissible (h <= h*)."""
    result = octile_distance(0, 0, 0, 10)
    assert math.isclose(result, 10.0, rel_tol=1e-12)


def test_large_grid_values():
    """Works correctly for larger coordinate values without overflow."""
    dx, dy = 100, 50
    result = octile_distance(0, 0, dx, dy)
    expected = (dx + dy) + (math.sqrt(2) - 2) * min(dx, dy)
    assert math.isclose(result, expected, rel_tol=1e-12)
