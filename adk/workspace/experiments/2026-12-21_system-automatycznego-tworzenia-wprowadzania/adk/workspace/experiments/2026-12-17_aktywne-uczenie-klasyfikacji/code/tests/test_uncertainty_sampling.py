import numpy as np
import pytest
from numpy.random import Generator
from sklearn.linear_model import LogisticRegression
from strategies.uncertainty_sampling import query_samples


def _make_rng(seed: int = 42) -> Generator:
    return np.random.default_rng(seed)


def _fit_model(n_samples: int = 100, n_features: int = 5, seed: int = 0) -> LogisticRegression:
    """Helper: create and fit a LogisticRegression on random binary data."""
    rng = np.random.default_rng(seed)
    X = rng.standard_normal((n_samples, n_features))
    y = (X[:, 0] > 0).astype(int)
    model = LogisticRegression(max_iter=1000)
    model.fit(X, y)
    return model


class TestQuerySamples:
    """Tests for query_samples (margin-based uncertainty sampling)."""

    def test_returns_empty_list_when_pool_is_empty(self):
        """query_samples returns [] when X_unlabeled has zero rows."""
        model = _fit_model(n_samples=50)
        X_unlabeled = np.empty((0, 5))
        indices = np.array([], dtype=int)
        rng = _make_rng()
        result = query_samples(model, X_unlabeled, indices, 5, rng)
        assert result == []
        assert isinstance(result, list)

    def test_returns_correct_number_of_indices(self):
        """query_samples returns exactly n_query elements when pool is large enough."""
        model = _fit_model(n_samples=100)
        rng_data = np.random.default_rng(1)
        X_unlabeled = rng_data.standard_normal((50, 5))
        indices = np.arange(100, 150)
        n_query = 10
        result = query_samples(model, X_unlabeled, indices, n_query, _make_rng())
        assert isinstance(result, list)
        assert len(result) == n_query

    def test_indices_drawn_from_provided_pool(self):
        """Every returned index must belong to y_unlabeled_indices."""
        model = _fit_model(n_samples=100)
        rng_data = np.random.default_rng(2)
        X_unlabeled = rng_data.standard_normal((40, 5))
        indices = np.array([200, 205, 210, 315, 320, 400, 450, 500,
                            510, 600, 610, 700])
        # Use matching number of rows
        X_unlabeled = rng_data.standard_normal((len(indices), 5))
        result = query_samples(model, X_unlabeled, indices, 5, _make_rng())
        for idx in result:
            assert idx in indices

    def test_returns_all_when_n_query_exceeds_pool(self):
        """When n_query > pool size, all samples are returned."""
        model = _fit_model(n_samples=100)
        rng_data = np.random.default_rng(3)
        X_unlabeled = rng_data.standard_normal((5, 5))
        indices = np.array([10, 20, 30, 40, 50])
        result = query_samples(model, X_unlabeled, indices, 100, _make_rng())
        assert len(result) == 5
        assert set(result) == set(indices.tolist())

    def test_selects_most_uncertain_samples(self):
        """Positive/behavioural test: selected samples should have smaller margins
        than the unselected samples in the pool."""
        model = _fit_model(n_samples=200, seed=10)
        rng_data = np.random.default_rng(20)
        X_unlabeled = rng_data.standard_normal((60, 5))
        indices = np.arange(1000, 1060)
        n_query = 10

        result = query_samples(model, X_unlabeled, indices, n_query, _make_rng())

        # Compute margins for all samples
        proba = model.predict_proba(X_unlabeled)
        sorted_proba = np.sort(proba, axis=1)
        margins = sorted_proba[:, -1] - sorted_proba[:, -2]

        # The indices of the most uncertain (smallest margin) samples
        # Ties broken by positional order (lower index first)
        margin_order = np.lexsort((np.arange(len(margins)), margins))
        expected_indices_set = set(indices[margin_order[:n_query]].tolist())

        assert set(result) == expected_indices_set

    def test_deterministic_regardless_of_rng(self):
        """The rng parameter should not affect selection (fully deterministic)."""
        model = _fit_model(n_samples=100)
        rng_data = np.random.default_rng(4)
        X_unlabeled = rng_data.standard_normal((30, 5))
        indices = np.arange(50, 80)

        result_a = query_samples(model, X_unlabeled, indices, 8, np.random.default_rng(111))
        result_b = query_samples(model, X_unlabeled, indices, 8, np.random.default_rng(999))

        assert result_a == result_b

    def test_single_sample_pool(self):
        """Edge case: pool has exactly one sample."""
        model = _fit_model(n_samples=50)
        X_unlabeled = np.array([[0.5, -0.3, 1.2, 0.0, -0.8]])
        indices = np.array([42])
        result = query_samples(model, X_unlabeled, indices, 1, _make_rng())
        assert result == [42]

    def test_n_query_equals_pool_size(self):
        """When n_query == pool size, all samples are returned."""
        model = _fit_model(n_samples=100)
        rng_data = np.random.default_rng(5)
        X_unlabeled = rng_data.standard_normal((7, 5))
        indices = np.array([101, 102, 103, 104, 105, 106, 107])
        result = query_samples(model, X_unlabeled, indices, 7, _make_rng())
        assert len(result) == 7
        assert set(result) == set(indices.tolist())

    def test_multiclass_model(self):
        """Works correctly with a multiclass model (margin = top1 - top2)."""
        rng = np.random.default_rng(42)
        X = rng.standard_normal((150, 4))
        y = np.repeat([0, 1, 2], 50)
        model = LogisticRegression(max_iter=2000)
        model.fit(X, y)

        X_unlabeled = rng.standard_normal((20, 4))
        indices = np.arange(500, 520)
        result = query_samples(model, X_unlabeled, indices, 5, _make_rng())

        assert len(result) == 5
        # Verify by manual computation
        proba = model.predict_proba(X_unlabeled)
        sorted_proba = np.sort(proba, axis=1)
        margins = sorted_proba[:, -1] - sorted_proba[:, -2]
        margin_order = np.lexsort((np.arange(len(margins)), margins))
        expected = set(indices[margin_order[:5]].tolist())
        assert set(result) == expected
