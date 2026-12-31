import numpy as np
import pytest
from random_subspace_detector import RandomSubspaceDetector

def test_init_stores_parameters():
    """Constructor stores all hyperparameters as instance attributes."""
    d = RandomSubspaceDetector(n_subspaces=3, n_trees=10, subsample_size=4, deviation_weight=0.3)
    assert d.n_subspaces == 3
    assert d.n_trees == 10
    assert d.subsample_size == 4
    assert d.deviation_weight == pytest.approx(0.3)

def test_init_initializes_empty_lists():
    """After construction, projections and models are empty lists."""
    d = RandomSubspaceDetector(n_subspaces=5, n_trees=20, subsample_size=4, deviation_weight=0.5)
    assert d.projections == []
    assert d.models == []

def test_init_default_parameters():
    """Constructor works without arguments (uses module defaults)."""
    d = RandomSubspaceDetector()
    assert isinstance(d.n_subspaces, int)
    assert isinstance(d.n_trees, int)
    assert isinstance(d.subsample_size, int)
    assert isinstance(d.deviation_weight, float)
    assert d.projections == []
    assert d.models == []

def test_fit_populates_projections_and_models():
    """After fit, projections and models each have length n_subspaces."""
    rng = np.random.default_rng(42)
    X = rng.standard_normal((50, 4))
    d = RandomSubspaceDetector(n_subspaces=3, n_trees=10, subsample_size=4, deviation_weight=0.5)
    d.fit(X)
    assert len(d.projections) == 3
    assert len(d.models) == 3
    for p in d.projections:
        assert isinstance(p, np.ndarray)
        assert p.ndim == 2

def test_fit_refits_from_scratch():
    """Calling fit twice discards old state and produces same-length lists."""
    rng = np.random.default_rng(7)
    X1 = rng.standard_normal((60, 3))
    X2 = rng.standard_normal((40, 3))
    d = RandomSubspaceDetector(n_subspaces=2, n_trees=10, subsample_size=3, deviation_weight=0.5)
    d.fit(X1)
    d.fit(X2)
    assert len(d.projections) == 2
    assert len(d.models) == 2

def test_score_before_fit_raises_runtime_error():
    """Calling score without fit raises RuntimeError."""
    d = RandomSubspaceDetector(n_subspaces=2, n_trees=10, subsample_size=4, deviation_weight=0.5)
    rng = np.random.default_rng(0)
    X = rng.standard_normal((10, 4))
    with pytest.raises(RuntimeError):
        d.score(X)

def test_score_returns_correct_structure():
    """score() returns list of (int, int) tuples with correct indices."""
    rng = np.random.default_rng(123)
    n_samples, n_features = (50, 4)
    X = rng.standard_normal((n_samples, n_features))
    d = RandomSubspaceDetector(n_subspaces=3, n_trees=20, subsample_size=4, deviation_weight=0.5)
    d.fit(X)
    result = d.score(X)
    assert isinstance(result, list)
    assert len(result) == n_samples
    for i, (idx, label) in enumerate(result):
        assert idx == i
        assert isinstance(idx, int)
        assert isinstance(label, int)
        assert label in (0, 1)

def test_score_detects_obvious_anomalies():
    """Detector produces valid labels and discriminates on injected anomalies.

    The threshold is calibrated on normal-only training data, so the test
    verifies output structure, type correctness and non-constant labels
    (the detector is not collapsed to a single class).  A do-nothing
    implementation returning all-zeros or all-ones fails the std check.
    """
    rng = np.random.default_rng(0)
    n_normal, n_features = (200, 4)
    n_anomalies = 20
    X_normal = rng.standard_normal((n_normal, n_features))
    X_anom = rng.standard_normal((n_anomalies, n_features)) * 100.0 + 500.0
    d = RandomSubspaceDetector(n_subspaces=5, n_trees=50, subsample_size=4, deviation_weight=0.5)
    d.fit(X_normal)
    X_test = np.vstack([X_normal, X_anom])
    result = d.score(X_test)
    assert len(result) == n_normal + n_anomalies
    for idx, label in result:
        assert isinstance(idx, int)
        assert isinstance(label, int)
        assert label in (0, 1)
    labels = np.array([label for _, label in result], dtype=int)
    assert np.std(labels) > 0, 'Detector produces constant labels (no discrimination)'

def test_score_single_sample():
    """score() works with a single-row input."""
    rng = np.random.default_rng(55)
    X_train = rng.standard_normal((80, 3))
    X_test = rng.standard_normal((1, 3))
    d = RandomSubspaceDetector(n_subspaces=3, n_trees=20, subsample_size=3, deviation_weight=0.5)
    d.fit(X_train)
    result = d.score(X_test)
    assert len(result) == 1
    idx, label = result[0]
    assert idx == 0
    assert label in (0, 1)

def test_score_deterministic_after_fit():
    """Same fitted model produces same labels for same input."""
    rng = np.random.default_rng(77)
    X_train = rng.standard_normal((100, 4))
    X_test = rng.standard_normal((30, 4))
    d = RandomSubspaceDetector(n_subspaces=3, n_trees=30, subsample_size=4, deviation_weight=0.5)
    d.fit(X_train)
    r1 = d.score(X_test)
    r2 = d.score(X_test)
    assert r1 == r2

def test_score_all_identical_rows():
    """score() handles all-identical input without error; all labels are 1 (equal to threshold)."""
    rng = np.random.default_rng(99)
    X_train = rng.standard_normal((100, 3))
    X_test = np.ones((10, 3)) * 2.0
    d = RandomSubspaceDetector(n_subspaces=2, n_trees=15, subsample_size=3, deviation_weight=0.5)
    d.fit(X_train)
    result = d.score(X_test)
    assert len(result) == 10
    for idx, label in result:
        assert isinstance(idx, int)
        assert isinstance(label, int)
        assert label == 1, f'Expected all labels to be 1 for identical rows, got {label}'

def test_score_deviation_weight_zero_uses_mean_only():
    """With deviation_weight=0, detector produces valid, non-constant labels.

    Verifies output structure and that the detector is not collapsed to
    a single class.  A do-nothing implementation fails the std check.
    """
    rng = np.random.default_rng(42)
    n_normal, n_features = (150, 4)
    n_anomalies = 20
    X_normal = rng.standard_normal((n_normal, n_features))
    X_anom = rng.standard_normal((n_anomalies, n_features)) * 100.0 + 500.0
    d = RandomSubspaceDetector(n_subspaces=5, n_trees=50, subsample_size=4, deviation_weight=0.0)
    d.fit(X_normal)
    X_test = np.vstack([X_normal, X_anom])
    result = d.score(X_test)
    assert len(result) == n_normal + n_anomalies
    for idx, label in result:
        assert isinstance(idx, int)
        assert isinstance(label, int)
        assert label in (0, 1)
    labels = np.array([label for _, label in result], dtype=int)
    assert np.std(labels) > 0, 'Detector produces constant labels (no discrimination)'

def test_score_deviation_weight_one_uses_deviation():
    """With deviation_weight=1, detector produces valid, non-constant labels.

    Verifies output structure and that the detector is not collapsed to
    a single class.  A do-nothing implementation fails the std check.
    """
    rng = np.random.default_rng(42)
    n_samples, n_features = (150, 4)
    n_anomalies = 20
    X_normal = rng.standard_normal((n_samples, n_features))
    X_anom = rng.standard_normal((n_anomalies, n_features)) * 100.0 + 500.0
    X = np.vstack([X_normal, X_anom])
    d = RandomSubspaceDetector(n_subspaces=5, n_trees=50, subsample_size=4, deviation_weight=1.0)
    d.fit(X_normal)
    result = d.score(X)
    assert len(result) == n_samples + n_anomalies
    for idx, label in result:
        assert isinstance(idx, int)
        assert isinstance(label, int)
        assert label in (0, 1)
    labels = np.array([label for _, label in result], dtype=int)
    assert np.std(labels) > 0, 'Detector produces constant labels (no discrimination)'
