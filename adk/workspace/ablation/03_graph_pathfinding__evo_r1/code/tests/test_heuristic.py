import pytest
from heuristic import octile_distance, SQRT2


class TestOctileDistanceBasic:
    def test_zero_distance_at_origin(self):
        assert octile_distance(0, 0) == 0.0

    def test_pure_horizontal_move(self):
        # dx=5, dy=0 => 5 straight steps, cost = 5.0
        result = octile_distance(5, 0)
        assert result == pytest.approx(5.0)

    def test_pure_vertical_move(self):
        # dx=0, dy=7 => 7 straight steps, cost = 7.0
        result = octile_distance(0, 7)
        assert result == pytest.approx(7.0)

    def test_single_diagonal_step(self):
        # dx=1, dy=1 => 1 diagonal step, cost = sqrt(2)
        result = octile_distance(1, 1)
        assert result == pytest.approx(SQRT2)

    def test_equal_diagonal_and_straight(self):
        # dx=3, dy=5 => 3 diagonal + 2 straight = 3*sqrt(2) + 2
        result = octile_distance(3, 5)
        expected = 3 * SQRT2 + 2
        assert result == pytest.approx(expected)

    def test_large_grid_distance(self):
        # dx=10, dy=3 => 3 diagonal + 7 straight = 3*sqrt(2) + 7
        result = octile_distance(10, 3)
        expected = 3 * SQRT2 + 7
        assert result == pytest.approx(expected)

    def test_symmetric_in_dx_dy(self):
        # octile_distance(dx, dy) == octile_distance(dy, dx)
        assert octile_distance(4, 7) == pytest.approx(octile_distance(7, 4))

    def test_negative_inputs_use_absolute_values(self):
        # Negative inputs should produce same result as their absolute values
        assert octile_distance(-3, -4) == pytest.approx(octile_distance(3, 4))

    def test_mixed_sign_inputs(self):
        assert octile_distance(-5, 3) == pytest.approx(octile_distance(5, 3))

    def test_returns_float(self):
        result = octile_distance(3, 4)
        assert isinstance(result, float)

    def test_determinism(self):
        # Same inputs always yield identical output
        r1 = octile_distance(7, 12)
        r2 = octile_distance(7, 12)
        assert r1 == r2

    def test_non_negative_result(self):
        # Result should always be non-negative for any integer inputs
        for dx in range(0, 20):
            for dy in range(0, 20):
                assert octile_distance(dx, dy) >= 0.0

    def test_known_small_values(self):
        # Manually verified: octile(2, 1) = 1*sqrt(2) + 1
        assert octile_distance(2, 1) == pytest.approx(SQRT2 + 1)
        # octile(4, 4) = 4*sqrt(2)
        assert octile_distance(4, 4) == pytest.approx(4 * SQRT2)
        # octile(6, 2) = 2*sqrt(2) + 4
        assert octile_distance(6, 2) == pytest.approx(2 * SQRT2 + 4)

    def test_positive_behaviour_against_zero(self):
        # A non-zero distance must be strictly positive
        assert octile_distance(1, 0) > 0.0
        assert octile_distance(0, 1) > 0.0
        assert octile_distance(3, 3) > 0.0
