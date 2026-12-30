import numpy as np
import pytest
from adaptive_mu import compute_deviation, update_mu


class TestComputeDeviation:
    """Tests for compute_deviation."""

    def test_identical_weights_return_zero(self):
        """When all clients have the same weights as global, deviation is 0.0."""
        global_weights = np.array([1.0, 2.0, 3.0, 4.0])
        client_weights_list = [np.array([1.0, 2.0, 3.0, 4.0]), np.array([1.0, 2.0, 3.0, 4.0])]
        client_samples = [10, 20]
        result = compute_deviation(global_weights, client_weights_list, client_samples)
        assert result == pytest.approx(0.0)

    def test_empty_clients_return_zero(self):
        """When client_weights_list and client_samples are empty, returns 0.0."""
        global_weights = np.array([1.0, 2.0, 3.0])
        result = compute_deviation(global_weights, [], [])
        assert result == pytest.approx(0.0)

    def test_zero_total_samples_return_zero(self):
        """When total sample count is zero, returns 0.0."""
        global_weights = np.array([1.0, 2.0, 3.0])
        client_weights_list = [np.array([2.0, 3.0, 4.0])]
        client_samples = [0]
        result = compute_deviation(global_weights, client_weights_list, client_samples)
        assert result == pytest.approx(0.0)

    def test_single_client_correct_deviation(self):
        """Single client: deviation equals L2 norm of difference (weight is 1.0)."""
        global_weights = np.array([0.0, 0.0, 0.0])
        client_weights_list = [np.array([3.0, 4.0, 0.0])]
        client_samples = [5]
        result = compute_deviation(global_weights, client_weights_list, client_samples)
        # L2 norm of [3, 4, 0] = 5
        assert result == pytest.approx(5.0)

    def test_multiple_clients_weighted_average(self):
        """Multiple clients: result is sample-weighted average of individual L2 deviations."""
        global_weights = np.array([0.0, 0.0, 0.0])
        # Client 1: deviation = L2([1,0,0]) = 1
        # Client 2: deviation = L2([0,1,0]) = 1
        client_weights_list = [np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])]
        client_samples = [3, 7]
        result = compute_deviation(global_weights, client_weights_list, client_samples)
        # Weighted: (3/10)*1 + (7/10)*1 = 1.0
        assert result == pytest.approx(1.0)

    def test_weighting_matters(self):
        """Clients with more samples contribute more to the weighted deviation."""
        global_weights = np.array([0.0, 0.0])
        # Client 1: small deviation of 1, Client 2: large deviation of 10
        client_weights_list = [np.array([1.0, 0.0]), np.array([10.0, 0.0])]
        client_samples = [90, 10]
        result = compute_deviation(global_weights, client_weights_list, client_samples)
        # (90/100)*1 + (10/100)*10 = 0.9 + 1.0 = 1.9
        assert result == pytest.approx(1.9)

    def test_result_is_non_negative(self):
        """Deviation is always non-negative."""
        global_weights = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        client_weights_list = [np.array([-1.0, 5.0, 0.0, 3.0, 2.0])]
        client_samples = [100]
        result = compute_deviation(global_weights, client_weights_list, client_samples)
        assert result >= 0.0

    def test_returns_float(self):
        """Return type is float."""
        global_weights = np.array([1.0, 2.0])
        client_weights_list = [np.array([2.0, 3.0])]
        client_samples = [10]
        result = compute_deviation(global_weights, client_weights_list, client_samples)
        assert isinstance(result, float)


class TestUpdateMu:
    """Tests for update_mu."""

    def test_deviation_above_threshold_increases_mu(self):
        """When deviation > threshold, mu is multiplied by gamma (> 1)."""
        current_mu = 0.1
        deviation = 0.8
        threshold = 0.5
        gamma = 2.0
        decay = 0.5
        mu_min = 0.01
        mu_max = 10.0
        result = update_mu(current_mu, deviation, threshold, gamma, decay, mu_min, mu_max)
        # 0.1 * 2.0 = 0.2
        assert result == pytest.approx(0.2)

    def test_deviation_below_threshold_decreases_mu(self):
        """When deviation <= threshold, mu is multiplied by decay (< 1)."""
        current_mu = 0.5
        deviation = 0.2
        threshold = 0.5
        gamma = 2.0
        decay = 0.5
        mu_min = 0.01
        mu_max = 10.0
        result = update_mu(current_mu, deviation, threshold, gamma, decay, mu_min, mu_max)
        # 0.5 * 0.5 = 0.25
        assert result == pytest.approx(0.25)

    def test_deviation_equal_to_threshold_decreases_mu(self):
        """When deviation == threshold, decay is used (deviation <= threshold)."""
        current_mu = 1.0
        deviation = 0.5
        threshold = 0.5
        gamma = 2.0
        decay = 0.8
        mu_min = 0.01
        mu_max = 10.0
        result = update_mu(current_mu, deviation, threshold, gamma, decay, mu_min, mu_max)
        # 1.0 * 0.8 = 0.8
        assert result == pytest.approx(0.8)

    def test_clamped_to_mu_max(self):
        """Result does not exceed mu_max."""
        current_mu = 8.0
        deviation = 0.9
        threshold = 0.5
        gamma = 2.0
        decay = 0.5
        mu_min = 0.01
        mu_max = 10.0
        result = update_mu(current_mu, deviation, threshold, gamma, decay, mu_min, mu_max)
        # 8.0 * 2.0 = 16.0, clamped to 10.0
        assert result == pytest.approx(10.0)

    def test_clamped_to_mu_min(self):
        """Result does not go below mu_min."""
        current_mu = 0.02
        deviation = 0.1
        threshold = 0.5
        gamma = 2.0
        decay = 0.1
        mu_min = 0.01
        mu_max = 10.0
        result = update_mu(current_mu, deviation, threshold, gamma, decay, mu_min, mu_max)
        # 0.02 * 0.1 = 0.002, clamped to 0.01
        assert result == pytest.approx(0.01)

    def test_deterministic(self):
        """Same inputs always produce the same output."""
        args = (0.3, 0.7, 0.5, 1.5, 0.9, 0.01, 5.0)
        results = [update_mu(*args) for _ in range(10)]
        assert all(r == results[0] for r in results)

    def test_returns_float(self):
        """Return type is float."""
        result = update_mu(0.1, 0.5, 0.3, 2.0, 0.5, 0.01, 10.0)
        assert isinstance(result, float)

    def test_result_within_bounds(self):
        """Result is always within [mu_min, mu_max]."""
        mu_min = 0.05
        mu_max = 3.0
        # Very large multiplication
        result = update_mu(2.0, 1.0, 0.1, 10.0, 0.5, mu_min, mu_max)
        assert mu_min <= result <= mu_max
        # Very small multiplication
        result2 = update_mu(0.06, 0.0, 0.5, 2.0, 0.01, mu_min, mu_max)
        assert mu_min <= result2 <= mu_max
