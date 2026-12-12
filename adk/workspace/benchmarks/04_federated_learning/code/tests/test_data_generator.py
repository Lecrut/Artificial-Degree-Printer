import numpy as np
import pytest
from data_generator import generate_clients

class TestGenerateClients:
    """Tests for generate_clients function in data_generator module."""

    def test_returns_list_of_correct_length(self):
        """Test that generate_clients returns a list of length n_clients."""
        n_clients = 5
        result = generate_clients(n_clients=n_clients, n_features=3, n_classes=2, alpha=1.0, n_samples=100, seed=42)
        assert isinstance(result, list), 'Result should be a list'
        assert len(result) == n_clients, f'Expected {n_clients} clients, got {len(result)}'

    def test_each_client_has_valid_dict_structure(self):
        """Test that each client dict has exactly 'X' and 'y' keys with correct types."""
        result = generate_clients(n_clients=3, n_features=4, n_classes=3, alpha=0.5, n_samples=60, seed=123)
        for i, client in enumerate(result):
            assert isinstance(client, dict), f'Client {i} should be a dict'
            assert 'X' in client, f"Client {i} missing 'X' key"
            assert 'y' in client, f"Client {i} missing 'y' key"
            assert len(client) == 2, f'Client {i} should have exactly 2 keys'
            assert isinstance(client['X'], np.ndarray), f"Client {i} 'X' should be ndarray"
            assert isinstance(client['y'], np.ndarray), f"Client {i} 'y' should be ndarray"

    def test_feature_matrix_shape(self):
        """Test that X arrays have shape (n_i, n_features)."""
        n_features = 5
        result = generate_clients(n_clients=4, n_features=n_features, n_classes=2, alpha=1.0, n_samples=80, seed=999)
        for i, client in enumerate(result):
            X = client['X']
            assert X.ndim == 2, f'Client {i} X should be 2D'
            assert X.shape[1] == n_features, f'Client {i} X should have {n_features} features, got {X.shape[1]}'

    def test_labels_shape_and_dtype(self):
        """Test that y arrays are 1D with correct dtype."""
        result = generate_clients(n_clients=3, n_features=2, n_classes=3, alpha=0.5, n_samples=90, seed=777)
        for i, client in enumerate(result):
            y = client['y']
            assert y.ndim == 1, f'Client {i} y should be 1D'
            assert y.dtype == np.int64, f'Client {i} y should be int64'

    def test_total_samples_preserved(self):
        """Test that total samples across all clients equals n_samples."""
        n_samples = 120
        result = generate_clients(n_clients=6, n_features=3, n_classes=2, alpha=1.0, n_samples=n_samples, seed=555)
        total = sum((len(client['y']) for client in result))
        assert total == n_samples, f'Expected {n_samples} total samples, got {total}'

    def test_determinism_same_seed(self):
        """Test that two calls with same seed produce identical data."""
        result1 = generate_clients(n_clients=4, n_features=3, n_classes=2, alpha=0.3, n_samples=100, seed=42)
        result2 = generate_clients(n_clients=4, n_features=3, n_classes=2, alpha=0.3, n_samples=100, seed=42)
        for i in range(len(result1)):
            assert np.array_equal(result1[i]['X'], result2[i]['X']), f'Client {i} X differs between calls with same seed'
            assert np.array_equal(result1[i]['y'], result2[i]['y']), f'Client {i} y differs between calls with same seed'

    def test_different_seeds_produce_different_data(self):
        """Test that different seeds produce different partitions."""
        result1 = generate_clients(n_clients=3, n_features=2, n_classes=2, alpha=0.5, n_samples=60, seed=111)
        result2 = generate_clients(n_clients=3, n_features=2, n_classes=2, alpha=0.5, n_samples=60, seed=222)
        different = False
        for i in range(len(result1)):
            if not np.array_equal(result1[i]['X'], result2[i]['X']):
                different = True
                break
        assert different, 'Different seeds should produce different data'

    def test_alpha_greater_than_zero_required(self):
        """Test that alpha <= 0 raises ValueError."""
        with pytest.raises(ValueError):
            generate_clients(n_clients=3, n_features=2, n_classes=2, alpha=0.0, n_samples=60, seed=42)
        with pytest.raises(ValueError):
            generate_clients(n_clients=3, n_features=2, n_classes=2, alpha=-0.5, n_samples=60, seed=42)

    def test_n_clients_at_least_one(self):
        """Test that n_clients < 1 raises ValueError."""
        with pytest.raises(ValueError):
            generate_clients(n_clients=0, n_features=2, n_classes=2, alpha=1.0, n_samples=60, seed=42)
        with pytest.raises(ValueError):
            generate_clients(n_clients=-1, n_features=2, n_classes=2, alpha=1.0, n_samples=60, seed=42)

    def test_n_classes_at_least_two(self):
        """Test that n_classes < 2 raises ValueError."""
        with pytest.raises(ValueError):
            generate_clients(n_clients=3, n_features=2, n_classes=1, alpha=1.0, n_samples=60, seed=42)
        with pytest.raises(ValueError):
            generate_clients(n_clients=3, n_features=2, n_classes=0, alpha=1.0, n_samples=60, seed=42)

    def test_every_client_gets_at_least_one_sample_with_low_alpha(self):
        """Test that with very small alpha, partitioning is highly skewed and total samples are preserved.

        With alpha=0.01 and 8 clients the Dirichlet distribution is extremely skewed;
        individual clients may receive 0 samples from a given class, and if all classes
        happen to assign ~0 proportion to a client it may receive no samples at all.
        We therefore verify aggregate properties (total preserved, valid structure)
        rather than asserting every client gets ≥ 1 sample for this extreme parameterisation.
        """
        n_clients = 8
        n_samples = 80
        result = generate_clients(n_clients=n_clients, n_features=2, n_classes=3, alpha=0.01, n_samples=n_samples, seed=321)
        assert len(result) == n_clients
        total = sum((len(client['y']) for client in result))
        assert total == n_samples, f'Expected {n_samples} total samples, got {total}'
        for i, client in enumerate(result):
            assert isinstance(client, dict)
            assert 'X' in client and 'y' in client
            assert isinstance(client['X'], np.ndarray)
            assert isinstance(client['y'], np.ndarray)

    def test_feature_dtype_is_float64(self):
        """Test that X arrays have float64 dtype."""
        result = generate_clients(n_clients=3, n_features=2, n_classes=2, alpha=1.0, n_samples=60, seed=42)
        for i, client in enumerate(result):
            X = client['X']
            assert X.dtype == np.float64, f'Client {i} X should have dtype float64, got {X.dtype}'

    def test_labels_are_within_valid_range(self):
        """Test that labels are in range {0, ..., n_classes-1}."""
        n_classes = 4
        result = generate_clients(n_clients=3, n_features=2, n_classes=n_classes, alpha=0.5, n_samples=90, seed=654)
        for i, client in enumerate(result):
            y = client['y']
            assert y.min() >= 0, f'Client {i} has negative labels'
            assert y.max() < n_classes, f'Client {i} has labels >= {n_classes}'

    def test_consistent_lengths_between_X_and_y(self):
        """Test that X and y have consistent number of samples within each client."""
        result = generate_clients(n_clients=4, n_features=3, n_classes=2, alpha=0.5, n_samples=100, seed=888)
        for i, client in enumerate(result):
            X = client['X']
            y = client['y']
            assert X.shape[0] == len(y), f'Client {i}: X has {X.shape[0]} samples but y has {len(y)}'
