import numpy as np
import pytest
from aggregation import aggregate_weights, apply_proximal_correction

class TestAggregateWeights:

    def test_few_clients_exact_mean(self):
        """Test basic weighted aggregation with distinct weights."""
        w1 = np.ones((2, 2)) * 2.0
        w2 = np.ones((2, 2)) * 4.0
        sizes = [1, 1]
        server = np.zeros((2, 2))
        aggregate_weights([w1, w2], sizes, server)
        expected = np.full((2, 2), 3.0)
        np.testing.assert_allclose(server, expected)

    def test_weighted_aggregation(self):
        """Test that aggregation respects sample sizes as weights."""
        w1 = np.ones((2, 2)) * 1.0
        w2 = np.ones((2, 2)) * 3.0
        sizes = [1, 3]
        server = np.zeros((2, 2))
        aggregate_weights([w1, w2], sizes, server)
        expected = np.full((2, 2), 2.5)
        np.testing.assert_allclose(server, expected)

    def test_empty_list(self):
        """Test that empty input does not modify server weight."""
        original = np.ones((2, 2)) * 5.0
        server = original.copy()
        aggregate_weights([], [], server)
        np.testing.assert_allclose(server, original)

    def test_zero_sum_sizes(self):
        """Test that zero total sample size does not modify server weight."""
        w1 = np.ones((2, 2)) * 2.0
        sizes = [0]
        original = np.ones((2, 2)) * 5.0
        server = original.copy()
        aggregate_weights([w1], sizes, server)
        np.testing.assert_allclose(server, original)

    def test_inplace_update(self):
        """Verify that the function updates the array in-place."""
        w1 = np.ones((2, 2)) * 10.0
        sizes = [1]
        server = np.zeros((2, 2))
        id_before = id(server)
        aggregate_weights([w1], sizes, server)
        assert id(server) == id_before
        np.testing.assert_allclose(server, np.full((2, 2), 10.0))

class TestApplyProximalCorrection:

    def test_zero_mu_no_change(self):
        """Test that mu=0 results in weights matching the server weights."""
        client = np.array([[1.0, 2.0], [3.0, 4.0]])
        server = np.array([[5.0, 6.0], [7.0, 8.0]])
        result = apply_proximal_correction(client, server, 0.0)
        np.testing.assert_allclose(result, server)

    def test_proximal_formula(self):
        """Test the specific update rule: w_new = w_local - (1 / (1 + mu)) * (w_local - w_global)."""
        client = np.array([[1.0, 1.0], [1.0, 1.0]])
        server = np.array([[2.0, 2.0], [2.0, 2.0]])
        mu = 1.0
        result = apply_proximal_correction(client, server, mu)
        expected = np.full((2, 2), 1.5)
        np.testing.assert_allclose(result, expected)

    def test_no_side_effects(self):
        """Ensure input arrays are not modified."""
        client = np.array([[1.0, 2.0], [3.0, 4.0]])
        server = np.array([[5.0, 6.0], [7.0, 8.0]])
        client_copy = client.copy()
        server_copy = server.copy()
        apply_proximal_correction(client, server, 0.5)
        np.testing.assert_allclose(client, client_copy)
        np.testing.assert_allclose(server, server_copy)

    def test_large_mu_approaches_client(self):
        """Test that as mu increases, the correction moves the weights towards the local model."""
        client = np.array([[1.0, 1.0], [1.0, 1.0]])
        server = np.array([[0.0, 0.0], [0.0, 0.0]])
        result_mu_1 = apply_proximal_correction(client, server, 1.0)
        result_mu_100 = apply_proximal_correction(client, server, 100.0)
        expected_mu_1 = client - 0.5 * (client - server)
        np.testing.assert_allclose(result_mu_1, expected_mu_1)
        expected_mu_100 = client - 1 / 101 * (client - server)
        np.testing.assert_allclose(result_mu_100, expected_mu_100)
        assert np.linalg.norm(result_mu_100 - client) < np.linalg.norm(result_mu_100 - server)
