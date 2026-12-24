import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression
from strategies.random_sampling import query_samples


class TestQuerySamples:
    """Tests for query_samples from strategies/random_sampling.py."""

    @pytest.fixture
    def model(self):
        """A simple logistic regression model (not used by the function, but required by interface)."""
        return LogisticRegression()

    @pytest.fixture
    def rng(self):
        """A seeded random generator for deterministic tests."""
        return np.random.default_rng(42)

    def test_returns_list(self, model, rng):
        """query_samples should return a list."""
        X = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        indices = [0, 1, 2, 3]
        result = query_samples(model, X, indices, n_query=2, rng=rng)
        assert isinstance(result, list)

    def test_correct_length(self, model, rng):
        """query_samples should return exactly n_query indices when n_query < len(indices)."""
        X = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        indices = [0, 1, 2, 3]
        for n in [1, 2, 3]:
            rng_copy = np.random.default_rng(42)
            result = query_samples(model, X, indices, n_query=n, rng=rng_copy)
            assert len(result) == n

    def test_all_indices_from_pool(self, model, rng):
        """All returned indices must come from y_unlabeled_indices."""
        X = np.array([[1, 2], [3, 4], [5, 6], [7, 8], [9, 10]])
        indices = [1, 3, 4]
        result = query_samples(model, X, indices, n_query=3, rng=rng)
        for idx in result:
            assert idx in indices

    def test_no_replacement(self, model, rng):
        """Indices should be drawn without replacement (all unique)."""
        X = np.array([[float(i)] for i in range(10)])
        indices = list(range(10))
        result = query_samples(model, X, indices, n_query=5, rng=rng)
        assert len(result) == len(set(result))

    def test_indices_are_valid_row_references(self, model, rng):
        """Returned indices should be valid row indices for X_unlabeled."""
        X = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
        indices = [0, 1, 2, 3]
        result = query_samples(model, X, indices, n_query=3, rng=rng)
        for idx in result:
            assert 0 <= idx < len(X)

    def test_deterministic_with_same_rng_state(self, model):
        """Given the same rng state and inputs, the call should be deterministic."""
        X = np.array([[float(i)] for i in range(10)])
        indices = list(range(10))
        rng1 = np.random.default_rng(123)
        rng2 = np.random.default_rng(123)
        result1 = query_samples(model, X, indices, n_query=4, rng=rng1)
        result2 = query_samples(model, X, indices, n_query=4, rng=rng2)
        assert result1 == result2

    def test_n_query_zero_returns_empty_list(self, model, rng):
        """If n_query is 0, should return an empty list."""
        X = np.array([[1, 2], [3, 4]])
        indices = [0, 1]
        result = query_samples(model, X, indices, n_query=0, rng=rng)
        assert result == []

    def test_n_query_exceeds_pool_returns_all_shuffled(self, model, rng):
        """If n_query >= len(y_unlabeled_indices), return all indices shuffled."""
        X = np.array([[float(i)] for i in range(5)])
        indices = [0, 1, 2, 3, 4]
        result = query_samples(model, X, indices, n_query=10, rng=rng)
        assert sorted(result) == indices
        assert len(result) == len(indices)

    def test_n_query_equals_pool_size(self, model, rng):
        """If n_query equals len(y_unlabeled_indices), return all indices shuffled."""
        X = np.array([[float(i)] for i in range(4)])
        indices = [0, 1, 2, 3]
        result = query_samples(model, X, indices, n_query=4, rng=rng)
        assert sorted(result) == indices
        assert len(result) == len(indices)

    def test_empty_pool_returns_empty_list(self, model, rng):
        """If y_unlabeled_indices is empty, return an empty list."""
        X = np.array([[1, 2], [3, 4]])
        result = query_samples(model, X, [], n_query=3, rng=rng)
        assert result == []

    def test_ignores_model(self, model, rng):
        """The model parameter is not used; same indices from same rng regardless of model."""
        X = np.array([[float(i)] for i in range(8)])
        indices = list(range(8))
        # Use a different model (e.g., untrained vs a fresh one)
        model2 = LogisticRegression(C=0.1)
        rng1 = np.random.default_rng(99)
        rng2 = np.random.default_rng(99)
        r1 = query_samples(model, X, indices, n_query=3, rng=rng1)
        r2 = query_samples(model2, X, indices, n_query=3, rng=rng2)
        assert r1 == r2

    def test_single_index_pool(self, model, rng):
        """Edge case: pool with a single index."""
        X = np.array([[1, 2, 3]])
        result = query_samples(model, X, [0], n_query=1, rng=rng)
        assert result == [0]

    def test_result_elements_are_ints(self, model, rng):
        """Returned indices should be integers (usable for indexing)."""
        X = np.array([[1, 2], [3, 4], [5, 6], [7, 8], [9, 10]])
        indices = [0, 1, 2, 3, 4]
        result = query_samples(model, X, indices, n_query=3, rng=rng)
        for idx in result:
            assert isinstance(idx, (int, np.integer))

    def test_single_query_from_large_pool(self, model, rng):
        """Selecting 1 sample from a large pool."""
        X = np.random.default_rng(0).random((100, 5))
        indices = list(range(100))
        result = query_samples(model, X, indices, n_query=1, rng=rng)
        assert len(result) == 1
        assert result[0] in indices

    def test_non_contiguous_indices(self, model, rng):
        """Works with non-contiguous index lists."""
        X = np.array([[float(i)] for i in range(20)])
        indices = [2, 5, 8, 11, 14, 17]
        result = query_samples(model, X, indices, n_query=3, rng=rng)
        assert len(result) == 3
        for idx in result:
            assert idx in indices
