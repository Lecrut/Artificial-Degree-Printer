import numpy as np
import pytest
from data import generate_synthetic_data, sample_stragglers

class TestGenerateSyntheticData:
    """Tests for generate_synthetic_data function."""

    def test_returns_tuple_of_four_lists(self) -> None:
        """Test that the function returns a tuple of 4 lists."""
        result = generate_synthetic_data(5, 3, 4, 100, 0.5, seed=42)
        assert isinstance(result, tuple)
        assert len(result) == 4
        train_X, train_y, test_X, test_y = result
        assert isinstance(train_X, list)
        assert isinstance(train_y, list)
        assert isinstance(test_X, list)
        assert isinstance(test_y, list)

    def test_list_lengths_match_n_clients(self) -> None:
        """Test that each list has length n_clients."""
        n_clients = 10
        result = generate_synthetic_data(n_clients, 5, 6, 50, 0.5, seed=123)
        train_X, train_y, test_X, test_y = result
        assert len(train_X) == n_clients
        assert len(train_y) == n_clients
        assert len(test_X) == n_clients
        assert len(test_y) == n_clients

    def test_train_shapes_and_dtypes(self) -> None:
        """Test shapes and dtypes of train arrays per client."""
        n_clients = 4
        n_features = 5
        n_samples = 80
        train_X, train_y, test_X, test_y = generate_synthetic_data(n_clients, 3, n_features, n_samples, 0.5, seed=7)
        for i in range(n_clients):
            assert train_X[i].shape == (n_samples, n_features)
            assert train_X[i].dtype == np.float64
            assert train_y[i].shape == (n_samples,)
            assert np.issubdtype(train_y[i].dtype, np.integer)

    def test_test_shapes_and_dtypes(self) -> None:
        """Test shapes and dtypes of test arrays per client."""
        n_clients = 4
        n_features = 5
        n_samples = 80
        expected_test_samples = max(n_samples // 5, 1)
        train_X, train_y, test_X, test_y = generate_synthetic_data(n_clients, 3, n_features, n_samples, 0.5, seed=7)
        for i in range(n_clients):
            assert test_X[i].shape == (expected_test_samples, n_features)
            assert test_X[i].dtype == np.float64
            assert test_y[i].shape == (expected_test_samples,)
            assert np.issubdtype(test_y[i].dtype, np.integer)

    def test_labels_within_valid_range(self) -> None:
        """Test that all labels are in [0, n_classes)."""
        n_classes = 7
        n_clients = 6
        _, train_y, _, test_y = generate_synthetic_data(n_clients, n_classes, n_classes, 100, 0.5, seed=99)
        for i in range(n_clients):
            assert train_y[i].min() >= 0
            assert train_y[i].max() < n_classes
            assert test_y[i].min() >= 0
            assert test_y[i].max() < n_classes

    def test_deterministic_same_seed(self) -> None:
        """Test that same arguments and seed produce identical arrays."""
        tX1, ty1, teX1, tey1 = generate_synthetic_data(3, 4, 5, 60, 0.5, seed=42)
        tX2, ty2, teX2, tey2 = generate_synthetic_data(3, 4, 5, 60, 0.5, seed=42)
        for i in range(3):
            assert np.array_equal(tX1[i], tX2[i])
            assert np.array_equal(ty1[i], ty2[i])
            assert np.array_equal(teX1[i], teX2[i])
            assert np.array_equal(tey1[i], tey2[i])

    def test_different_seeds_produce_different_data(self) -> None:
        """Test that different seeds produce different arrays (non-vacuous)."""
        tX1, _, _, _ = generate_synthetic_data(3, 4, 5, 60, 0.5, seed=42)
        tX2, _, _, _ = generate_synthetic_data(3, 4, 5, 60, 0.5, seed=43)
        any_different = any((not np.array_equal(tX1[i], tX2[i]) for i in range(3)))
        assert any_different, 'Different seeds must produce different data'

    def test_small_alpha_nonuniformity(self) -> None:
        """Test that very small alpha produces skewed (non-IID) label distributions."""
        n_clients = 8
        n_classes = 5
        n_samples = 200
        _, train_y, _, _ = generate_synthetic_data(n_clients, n_classes, n_classes, n_samples, 0.01, seed=55)
        max_fractions = []
        for i in range(n_clients):
            labels = train_y[i]
            counts = np.bincount(labels, minlength=n_classes)
            max_fraction = counts.max() / counts.sum()
            max_fractions.append(max_fraction)
        assert max(max_fractions) > 0.7, 'With very small alpha, at least one client should have highly dominant class labels'

    def test_large_alpha_near_uniformity(self) -> None:
        """Test that large alpha produces near-uniform label distributions (non-vacuous)."""
        n_clients = 5
        n_classes = 3
        n_samples = 500
        _, train_y, _, _ = generate_synthetic_data(n_clients, n_classes, n_classes, n_samples, 100.0, seed=77)
        all_labels = np.concatenate(train_y)
        counts = np.bincount(all_labels, minlength=n_classes)
        proportions = counts / counts.sum()
        uniform_prop = 1.0 / n_classes
        max_deviation = float(np.max(np.abs(proportions - uniform_prop)))
        assert max_deviation < 0.15, f'With large alpha, label distribution should be near-uniform, but max deviation is {max_deviation}'

    def test_minimal_test_set_size(self) -> None:
        """Test that test set size is at least 1 even for very small n_samples."""
        train_X, train_y, test_X, test_y = generate_synthetic_data(2, 2, 2, 3, 0.5, seed=11)
        expected_test_samples = max(3 // 5, 1)
        for i in range(2):
            assert test_X[i].shape[0] == expected_test_samples
            assert test_y[i].shape[0] == expected_test_samples

class TestSampleStragglers:
    """Tests for sample_stragglers function."""

    def test_returns_list_of_integers(self) -> None:
        """Test that the function returns a list of integers."""
        result = sample_stragglers(10, 0.8, 0.2, seed=42)
        assert isinstance(result, list)
        assert all((isinstance(idx, int) for idx in result))

    def test_sorted_output(self) -> None:
        """Test that returned indices are sorted."""
        result = sample_stragglers(20, 0.7, 0.3, seed=100)
        assert result == sorted(result)

    def test_indices_within_valid_range(self) -> None:
        """Test that returned indices are in [0, n_clients)."""
        n_clients = 15
        result = sample_stragglers(n_clients, 0.8, 0.3, seed=50)
        for idx in result:
            assert 0 <= idx < n_clients

    def test_max_participants_bounded_by_fraction(self) -> None:
        """Test that number of participants is at most floor(fraction * n_clients)."""
        n_clients = 20
        fraction = 0.7
        max_candidates = int(np.floor(fraction * n_clients))
        result = sample_stragglers(n_clients, fraction, 0.0, seed=42)
        assert len(result) <= max_candidates

    def test_zero_straggler_rate_all_candidates_participate(self) -> None:
        """Test that with straggler_rate=0, all candidates participate (non-vacuous)."""
        n_clients = 10
        fraction = 0.8
        expected_candidates = int(np.floor(fraction * n_clients))
        result = sample_stragglers(n_clients, fraction, 0.0, seed=42)
        assert len(result) == expected_candidates

    def test_straggler_rate_one_yields_empty(self) -> None:
        """Test that with straggler_rate=1.0, no clients participate."""
        result = sample_stragglers(10, 1.0, 1.0, seed=42)
        assert result == []

    def test_deterministic_same_seed(self) -> None:
        """Test that same arguments and seed produce the same list."""
        result1 = sample_stragglers(10, 0.8, 0.3, seed=42)
        result2 = sample_stragglers(10, 0.8, 0.3, seed=42)
        assert result1 == result2

    def test_different_seeds_can_differ(self) -> None:
        """Test that different seeds can produce different participant sets (non-vacuous)."""
        results = set()
        for seed in range(20):
            results.add(tuple(sample_stragglers(10, 1.0, 0.3, seed=seed)))
        assert len(results) > 1, 'Different seeds should produce different participant sets'

    def test_straggler_rate_reduces_participants(self) -> None:
        """Test that higher straggler_rate yields fewer participants (non-vacuous)."""
        n_clients = 50
        fraction = 1.0
        result_no_straggle = sample_stragglers(n_clients, fraction, 0.0, seed=1)
        result_high_straggle = sample_stragglers(n_clients, fraction, 0.8, seed=1)
        assert len(result_high_straggle) < len(result_no_straggle), 'Higher straggler rate should produce fewer participants'

    def test_invalid_fraction_raises_value_error(self) -> None:
        """Test that invalid fraction raises ValueError."""
        with pytest.raises(ValueError):
            sample_stragglers(10, 0.0, 0.2, seed=42)
        with pytest.raises(ValueError):
            sample_stragglers(10, 1.5, 0.2, seed=42)
        with pytest.raises(ValueError):
            sample_stragglers(10, -0.1, 0.2, seed=42)

    def test_invalid_straggler_rate_raises_value_error(self) -> None:
        """Test that invalid straggler_rate raises ValueError."""
        with pytest.raises(ValueError):
            sample_stragglers(10, 0.8, -0.1, seed=42)
        with pytest.raises(ValueError):
            sample_stragglers(10, 0.8, 1.5, seed=42)

    def test_fraction_one_all_clients_candidates(self) -> None:
        """Test that fraction=1.0 includes all clients as candidates."""
        n_clients = 8
        result = sample_stragglers(n_clients, 1.0, 0.0, seed=42)
        assert sorted(result) == list(range(n_clients))
