import numpy as np
import pytest
from method_random_subspace import RandomSubspaceEnsemble, SCORE_MIN, SCORE_MAX
from research_parameters import N_ESTIMATORS_PER_TREE, SUBSPACE_RATIO, DECISION_THRESHOLD


def test_initial_state():
    """Test that the initial state of the ensemble is correct."""
    ensemble = RandomSubspaceEnsemble()
    assert ensemble.n_estimators_per_tree == N_ESTIMATORS_PER_TREE
    assert ensemble.subspace_ratio == SUBSPACE_RATIO
    assert ensemble.is_fitted is False


def test_fit_with_invalid_shape():
    """Test that fit raises ValueError for non-2D input."""
    ensemble = RandomSubspaceEnsemble()
    invalid_X = np.random.randn(10)
    with pytest.raises(ValueError):
        ensemble.fit(invalid_X)


def test_fit_sets_fitted():
    """Test that fit sets is_fitted to True."""
    ensemble = RandomSubspaceEnsemble()
    X = np.random.randn(100, 10)
    ensemble.fit(X)
    assert ensemble.is_fitted is True


def test_predict_proba_requires_fit():
    """Test that predict_proba raises RuntimeError if not fitted."""
    ensemble = RandomSubspaceEnsemble()
    X = np.random.randn(10, 10)
    with pytest.raises(RuntimeError):
        ensemble.predict_proba(X)


def test_predict_proba_shape_and_range():
    """Test that predict_proba returns a list of correct length and within range."""
    ensemble = RandomSubspaceEnsemble()
    n_samples = 100
    n_features = 10
    X = np.random.randn(n_samples, n_features)
    ensemble.fit(X)
    scores = ensemble.predict_proba(X)

    assert isinstance(scores, list)
    assert len(scores) == n_samples

    for score in scores:
        assert isinstance(score, float)
        assert SCORE_MIN <= score <= SCORE_MAX


def test_predict_proba_detects_anomaly():
    """Test that the ensemble can detect a clear anomaly (positive test)."""
    rng = np.random.RandomState(42)
    n_samples = 1000
    n_features = 10

    # Generate normal data
    X = rng.normal(0, 1, (n_samples, n_features))

    # Inject a clear anomaly (far from the distribution)
    X[0] = 10.0

    ensemble = RandomSubspaceEnsemble()
    ensemble.random_state = 42
    ensemble.fit(X)

    scores = ensemble.predict_proba(X)

    anomaly_score = scores[0]
    normal_scores = np.array(scores[1:])
    avg_normal_score = np.mean(normal_scores)

    # The anomaly should be significantly more anomalous.
    assert anomaly_score > avg_normal_score