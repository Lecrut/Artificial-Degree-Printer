import numpy as np
import pytest
from random_subspace_if import RandomSubspaceIF


def test_init_stores_attributes():
    """Constructor stores all hyperparameters as public attributes."""
    det = RandomSubspaceIF(n_subspaces=5, subspace_fraction=0.5, n_estimators=50, contamination=0.1, random_state=42)
    assert det.n_subspaces == 5
    assert det.subspace_fraction == 0.5
    assert det.n_estimators == 50
    assert det.contamination == 0.1
    assert det.random_state == 42


def test_fit_rejects_1d():
    """fit raises ValueError when train_data is 1D."""
    det = RandomSubspaceIF(n_subspaces=3, subspace_fraction=0.5, n_estimators=10, contamination=0.1, random_state=0)
    with pytest.raises(ValueError):
        det.fit(np.random.randn(100))


def test_fit_rejects_insufficient_samples():
    """fit raises ValueError when n_samples < n_estimators."""
    det = RandomSubspaceIF(n_subspaces=3, subspace_fraction=0.5, n_estimators=200, contamination=0.1, random_state=0)
    with pytest.raises(ValueError):
        det.fit(np.random.randn(50, 4))


def test_score_raises_before_fit():
    """score raises RuntimeError when fit has not been called."""
    det = RandomSubspaceIF(n_subspaces=3, subspace_fraction=0.5, n_estimators=50, contamination=0.1, random_state=0)
    with pytest.raises(RuntimeError):
        det.score(np.random.randn(20, 5))


def test_predict_raises_before_fit():
    """predict raises RuntimeError when fit has not been called."""
    det = RandomSubspaceIF(n_subspaces=3, subspace_fraction=0.5, n_estimators=50, contamination=0.1, random_state=0)
    with pytest.raises(RuntimeError):
        det.predict(np.random.randn(20, 5), threshold=-0.1)


def test_score_empty_input():
    """score returns empty list for zero-row input after fit."""
    rng = np.random.RandomState(0)
    train = rng.randn(100, 5)
    det = RandomSubspaceIF(n_subspaces=3, subspace_fraction=0.5, n_estimators=50, contamination=0.1, random_state=42)
    det.fit(train)
    result = det.score(np.empty((0, 5)))
    assert result == []


def test_predict_empty_input():
    """predict returns empty list for zero-row input after fit."""
    rng = np.random.RandomState(0)
    train = rng.randn(100, 5)
    det = RandomSubspaceIF(n_subspaces=3, subspace_fraction=0.5, n_estimators=50, contamination=0.1, random_state=42)
    det.fit(train)
    result = det.predict(np.empty((0, 5)), threshold=-0.1)
    assert result == []


def test_score_returns_correct_length():
    """score returns a list of length n_samples after fit."""
    rng = np.random.RandomState(1)
    train = rng.randn(100, 6)
    test = rng.randn(30, 6)
    det = RandomSubspaceIF(n_subspaces=4, subspace_fraction=0.5, n_estimators=50, contamination=0.1, random_state=7)
    det.fit(train)
    scores = det.score(test)
    assert len(scores) == 30
    assert isinstance(scores, list)


def test_score_values_are_floats():
    """score returns floats; higher values indicate stronger anomaly evidence."""
    rng = np.random.RandomState(2)
    train = rng.randn(100, 5)
    test = rng.randn(20, 5)
    det = RandomSubspaceIF(n_subspaces=3, subspace_fraction=0.5, n_estimators=50, contamination=0.1, random_state=3)
    det.fit(train)
    scores = det.score(test)
    for s in scores:
        assert isinstance(s, float)


def test_predict_returns_binary_labels():
    """predict returns only 1 (anomalous) or 0 (normal)."""
    rng = np.random.RandomState(3)
    train = rng.randn(100, 5)
    test = rng.randn(25, 5)
    det = RandomSubspaceIF(n_subspaces=3, subspace_fraction=0.5, n_estimators=50, contamination=0.1, random_state=5)
    det.fit(train)
    scores = np.array(det.score(test))
    threshold = float(np.median(scores))
    labels = det.predict(test, threshold=threshold)
    assert len(labels) == 25
    for lab in labels:
        assert lab in (0, 1)
        assert isinstance(lab, int)


def test_detects_injected_anomalies():
    """Clear anomalies injected into normal data receive higher anomaly-evidence scores.
    This is the key positive test: a detector that ignores data would fail it."""
    rng = np.random.RandomState(42)
    n_samples, n_channels = (200, 5)
    train = rng.randn(n_samples, n_channels)
    test_normal = rng.randn(80, n_channels)
    anomalies = np.full((20, n_channels), 10.0)
    test = np.vstack([test_normal, anomalies])
    det = RandomSubspaceIF(n_subspaces=10, subspace_fraction=0.5, n_estimators=100, contamination=0.1, random_state=123)
    det.fit(train)
    scores = np.array(det.score(test))
    mean_normal = scores[:80].mean()
    mean_anom = scores[80:].mean()
    assert mean_anom > mean_normal, (
        f"Anomaly mean score ({mean_anom:.4f}) should be higher "
        f"than normal mean ({mean_normal:.4f}) since higher = more anomalous"
    )


def test_predict_threshold_separates_anomalies():
    """With a reasonable threshold, injected anomalies get label 1
    and normal samples get label 0 (positive behaviour test)."""
    rng = np.random.RandomState(7)
    n_samples, n_channels = (200, 5)
    train = rng.randn(n_samples, n_channels)
    test_normal = rng.randn(50, n_channels)
    anomalies = np.full((20, n_channels), 10.0)
    test = np.vstack([test_normal, anomalies])
    det = RandomSubspaceIF(n_subspaces=10, subspace_fraction=0.5, n_estimators=100, contamination=0.1, random_state=123)
    det.fit(train)
    scores = np.array(det.score(test))
    threshold = (scores[:50].mean() + scores[50:].mean()) / 2.0
    labels = det.predict(test, threshold=threshold)
    normal_correct = sum(1 for lab in labels[:50] if lab == 0)
    anomaly_correct = sum(1 for lab in labels[50:] if lab == 1)
    assert normal_correct >= 30, f"Expected >=30 normal labeled 0, got {normal_correct}"
    assert anomaly_correct >= 15, f"Expected >=15 anomalies labeled 1, got {anomaly_correct}"


def test_deterministic_with_same_seed():
    """Two detectors with same random_state produce identical scores."""
    rng = np.random.RandomState(10)
    train = rng.randn(100, 5)
    test = rng.randn(30, 5)
    det1 = RandomSubspaceIF(n_subspaces=3, subspace_fraction=0.6, n_estimators=50, contamination=0.1, random_state=99)
    det1.fit(train)
    scores1 = det1.score(test)
    det2 = RandomSubspaceIF(n_subspaces=3, subspace_fraction=0.6, n_estimators=50, contamination=0.1, random_state=99)
    det2.fit(train)
    scores2 = det2.score(test)
    assert len(scores1) == len(scores2)
    assert np.allclose(scores1, scores2)


def test_score_different_seeds_produce_different_results():
    """Two detectors with different random_state should produce different scores,
    proving that randomness in subspace selection is active."""
    rng = np.random.RandomState(11)
    train = rng.randn(100, 5)
    test = rng.randn(30, 5)
    det1 = RandomSubspaceIF(n_subspaces=5, subspace_fraction=0.4, n_estimators=50, contamination=0.1, random_state=111)
    det1.fit(train)
    scores1 = det1.score(test)
    det2 = RandomSubspaceIF(n_subspaces=5, subspace_fraction=0.4, n_estimators=50, contamination=0.1, random_state=222)
    det2.fit(train)
    scores2 = det2.score(test)
    assert len(scores1) == len(scores2)
    assert not np.allclose(scores1, scores2), (
        "Two detectors with different random_state produced identical scores; "
        "random subspace selection may not be working."
    )
