"""Unit tests for method_rssl.RSSLDetector."""
import numpy as np
import pytest
from method_rssl import RSSLDetector, DEFAULT_N_SUBSPACES, DEFAULT_SUBSPACE_DIM, DEFAULT_BOOTSTRAP_FRACTION, DEFAULT_CUTOFF_QUANTILE

def _make_training_data(n_samples=300, n_features=6, seed=42):
    """Create synthetic normal training data from a multivariate Gaussian."""
    rng = np.random.RandomState(seed)
    cov = np.eye(n_features)
    for i in range(1, n_features):
        cov[i, :i] = 0.3
        cov[:i, i] = 0.3
    return rng.multivariate_normal(mean=np.zeros(n_features), cov=cov, size=n_samples).tolist()

def test_default_constants_are_defined():
    assert isinstance(DEFAULT_N_SUBSPACES, int) and DEFAULT_N_SUBSPACES > 0
    assert isinstance(DEFAULT_SUBSPACE_DIM, int) and DEFAULT_SUBSPACE_DIM > 0
    assert isinstance(DEFAULT_BOOTSTRAP_FRACTION, float) and 0 < DEFAULT_BOOTSTRAP_FRACTION <= 1
    assert isinstance(DEFAULT_CUTOFF_QUANTILE, float) and 0 < DEFAULT_CUTOFF_QUANTILE < 1

class TestInit:

    def test_stores_custom_attributes(self):
        det = RSSLDetector(n_subspaces=10, subspace_dim=3, bootstrap_fraction=0.7, cutoff_quantile=0.98)
        assert det.n_subspaces == 10
        assert det.subspace_dim == 3
        assert det.bootstrap_fraction == 0.7
        assert det.cutoff_quantile == 0.98

    def test_not_fitted_after_init(self):
        det = RSSLDetector()
        assert det.is_fitted is False

    def test_raises_on_n_subspaces_less_than_one(self):
        with pytest.raises(ValueError):
            RSSLDetector(n_subspaces=0)

    def test_raises_on_subspace_dim_less_than_one(self):
        with pytest.raises(ValueError):
            RSSLDetector(subspace_dim=0)

    def test_raises_on_invalid_bootstrap_fraction_zero(self):
        with pytest.raises(ValueError):
            RSSLDetector(bootstrap_fraction=0)

    def test_raises_on_invalid_bootstrap_fraction_negative(self):
        with pytest.raises(ValueError):
            RSSLDetector(bootstrap_fraction=-0.5)

    def test_raises_on_invalid_cutoff_quantile_zero(self):
        with pytest.raises(ValueError):
            RSSLDetector(cutoff_quantile=0)

    def test_raises_on_invalid_cutoff_quantile_one(self):
        with pytest.raises(ValueError):
            RSSLDetector(cutoff_quantile=1.0)

    def test_raises_on_invalid_cutoff_quantile_negative(self):
        with pytest.raises(ValueError):
            RSSLDetector(cutoff_quantile=-0.01)

class TestFit:

    def test_fit_sets_is_fitted_true(self):
        det = RSSLDetector(n_subspaces=5, subspace_dim=3)
        X = _make_training_data(n_samples=100, n_features=5)
        det.fit(X)
        assert det.is_fitted is True

class TestScore:

    def test_raises_runtime_error_if_not_fitted(self):
        det = RSSLDetector(n_subspaces=5, subspace_dim=3)
        X = _make_training_data(n_samples=50, n_features=5)
        with pytest.raises(RuntimeError):
            det.score(X)

    def test_returns_empty_list_for_empty_input(self):
        det = RSSLDetector(n_subspaces=5, subspace_dim=3)
        X = _make_training_data(n_samples=100, n_features=5)
        det.fit(X)
        result = det.score([])
        assert result == []

    def test_output_length_matches_input(self):
        det = RSSLDetector(n_subspaces=10, subspace_dim=3)
        X_train = _make_training_data(n_samples=200, n_features=6)
        X_test = _make_training_data(n_samples=40, n_features=6, seed=99)
        det.fit(X_train)
        scores = det.score(X_test)
        assert len(scores) == 40

    def test_all_scores_are_non_negative_floats(self):
        det = RSSLDetector(n_subspaces=8, subspace_dim=3)
        X_train = _make_training_data(n_samples=200, n_features=6)
        det.fit(X_train)
        X_test = _make_training_data(n_samples=30, n_features=6, seed=7)
        scores = det.score(X_test)
        for s in scores:
            assert isinstance(s, float)
            assert s >= 0.0

    def test_anomalous_points_get_higher_scores(self):
        """Scores for extreme outliers must be strictly greater than for normal points."""
        n_features = 5
        det = RSSLDetector(n_subspaces=15, subspace_dim=3)
        X_train = _make_training_data(n_samples=300, n_features=n_features, seed=1)
        det.fit(X_train)
        rng = np.random.RandomState(55)
        cov = np.eye(n_features)
        for i in range(1, n_features):
            cov[i, :i] = 0.3
            cov[:i, i] = 0.3
        X_normal = rng.multivariate_normal(np.zeros(n_features), cov, size=50).tolist()
        X_anomaly = (np.ones((10, n_features)) * 15).tolist()
        scores_normal = det.score(X_normal)
        scores_anomaly = det.score(X_anomaly)
        assert max(scores_anomaly) > max(scores_normal), 'Maximum anomaly score should exceed maximum normal score'

class TestPredict:

    def test_raises_runtime_error_if_not_fitted(self):
        det = RSSLDetector(n_subspaces=5, subspace_dim=3)
        X = _make_training_data(n_samples=50, n_features=5)
        with pytest.raises(RuntimeError):
            det.predict(X)

    def test_returns_empty_list_for_empty_input(self):
        det = RSSLDetector(n_subspaces=5, subspace_dim=3)
        X = _make_training_data(n_samples=100, n_features=5)
        det.fit(X)
        result = det.predict([])
        assert result == []

    def test_output_length_and_types(self):
        det = RSSLDetector(n_subspaces=10, subspace_dim=3)
        X_train = _make_training_data(n_samples=200, n_features=6)
        det.fit(X_train)
        X_test = _make_training_data(n_samples=25, n_features=6, seed=33)
        preds = det.predict(X_test)
        assert len(preds) == 25
        for p in preds:
            assert isinstance(p, bool)

    def test_normal_training_data_mostly_not_flagged(self):
        """Most of the training data should be predicted as normal (False)."""
        n_features = 5
        det = RSSLDetector(n_subspaces=20, subspace_dim=3, cutoff_quantile=0.99)
        X_train = _make_training_data(n_samples=300, n_features=n_features, seed=10)
        det.fit(X_train)
        preds = det.predict(X_train)
        n_anomalous = sum(preds)
        assert n_anomalous < 0.15 * len(preds), f'Too many training points flagged: {n_anomalous}/{len(preds)}'

    def test_clear_anomaly_detected_as_flagged(self):
        """An extreme outlier far from training data must be flagged as anomalous."""
        n_features = 5
        det = RSSLDetector(n_subspaces=20, subspace_dim=3)
        X_train = _make_training_data(n_samples=300, n_features=n_features, seed=10)
        det.fit(X_train)
        X_anomaly = (np.ones((5, n_features)) * 20).tolist()
        preds = det.predict(X_anomaly)
        assert all(preds), f'Extreme anomaly not detected; predictions: {preds}'

    def test_detects_anomaly_with_single_channel_spike(self):
        """An anomaly in one channel (shift of many std) should be detected."""
        n_features = 6
        det = RSSLDetector(n_subspaces=25, subspace_dim=3)
        X_train = _make_training_data(n_samples=400, n_features=n_features, seed=20)
        det.fit(X_train)
        rng = np.random.RandomState(30)
        cov = np.eye(n_features)
        for i in range(1, n_features):
            cov[i, :i] = 0.3
            cov[:i, i] = 0.3
        X_normal = rng.multivariate_normal(np.zeros(n_features), cov, size=1).tolist()
        X_normal[0][2] = 12.0
        preds = det.predict(X_normal)
        assert preds[0] is True, 'Single-channel spike should be detected'
