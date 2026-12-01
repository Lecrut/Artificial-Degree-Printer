import math

from heuristics import octile_distance


def test_zero_distance():
    """Distance from a position to itself must be 0.0."""
    assert octile_distance((5, 5), (5, 5)) == 0.0


def test_orthogonal_distance():
    """Purely horizontal or vertical separation costs 1.0 per step."""
    assert octile_distance((0, 0), (0, 5)) == 5.0
    assert octile_distance((0, 0), (3, 0)) == 3.0


def test_diagonal_distance():
    """Purely diagonal separation costs sqrt(2) per step."""
    expected = 3 * math.sqrt(2)
    assert octile_distance((0, 0), (3, 3)) == expected
    assert octile_distance((0, 0), (1, 1)) == math.sqrt(2)


def test_mixed_distance():
    """Mixed orthogonal and diagonal separation: min(dx, dy) * sqrt(2) + max(dx, dy) - min(dx, dy)."""
    # dx=3, dy=5 -> min=3, max=5 -> 3*sqrt(2) + 2
    expected = 3 * math.sqrt(2) + 2
    assert octile_distance((0, 0), (5, 3)) == expected
    # dx=5, dy=2 -> min=2, max=5 -> 2*sqrt(2) + 3
    expected2 = 2 * math.sqrt(2) + 3
    assert octile_distance((0, 0), (2, 5)) == expected2


def test_symmetry():
    """The heuristic is symmetric: d(a, b) == d(b, a)."""
    assert octile_distance((1, 4), (8, 2)) == octile_distance((8, 2), (1, 4))


def test_negative_coordinates():
    """The heuristic works for negative coordinates as well."""
    assert octile_distance((-2, -2), (2, 2)) == 4 * math.sqrt(2)
    assert octile_distance((-3, 0), (3, 0)) == 6.0


def test_non_negative():
    """The result is always non-negative."""
    assert octile_distance((10, 10), (0, 0)) >= 0.0
    assert octile_distance((0, 0), (10, 10)) >= 0.0


def test_large_gap():
    """Larger separations scale correctly."""
    expected = 10 * math.sqrt(2) + 5
    assert octile_distance((0, 0), (15, 10)) == expected
