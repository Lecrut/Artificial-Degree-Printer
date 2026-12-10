import numpy as np
import pytest
from academic_blueprint.parameters import N_CHANNELS, SEEDS
from detectors.random_subspace_ensemble import RandomSubspaceEnsemble

def _make_normal_signal(n_samples=200, seed=0):
    """Create a normal multi-channel signal without anomalies."""
    rng = np.random.default_rng(seed)
    return [rng.normal(0, 1, n_samples).tolist() for _ in range(N_CHANNELS)]

def _make_signal_with_anomaly(n_samples=400, anomaly_start=300, anomaly_end=350, amplitude=10.0, seed=7):
    """Create a multi-channel signal with a strong anomaly injected in all channels.

    The anomaly is a large amplitude shift applied uniformly across all channels,
    which guarantees cross-channel coherence detection by the ensemble.
    """
    rng = np.random.default_rng(seed)
    signal = [rng.normal(0, 1, n_samples).tolist() for _ in range(N_CHANNELS)]
    for ch in signal:
        for t in range(anomaly_start, anomaly_end):
            ch[t] += amplitude
    return signal

def test_init_stores_seed():
    """Constructor accepts a seed and returns an instance."""
    seed = SEEDS[0]
    ens = RandomSubspaceEnsemble(seed=seed)
    assert isinstance(ens, RandomSubspaceEnsemble)

def test_init_default_seed():
    """Constructor works without explicit seed (defaults to 0)."""
    ens = RandomSubspaceEnsemble()
    assert isinstance(ens, RandomSubspaceEnsemble)

def test_fit_returns_none():
    """fit() returns None per the interface signature."""
    ens = RandomSubspaceEnsemble(seed=SEEDS[0])
    signal = _make_normal_signal()
    result = ens.fit(signal)
    assert result is None

def test_predict_returns_correct_length():
    """predict() returns a list whose length equals the number of time samples."""
    n_samples = 200
    train_signal = _make_normal_signal(n_samples=n_samples, seed=1)
    test_signal = _make_normal_signal(n_samples=n_samples, seed=2)
    ens = RandomSubspaceEnsemble(seed=SEEDS[0])
    ens.fit(train_signal)
    labels = ens.predict(test_signal)
    assert isinstance(labels, list)
    assert len(labels) == n_samples

def test_predict_returns_binary_values():
    """Every element of predict() output is either 0 or 1."""
    n_samples = 200
    train_signal = _make_normal_signal(n_samples=n_samples, seed=1)
    test_signal = _make_signal_with_anomaly(n_samples=n_samples, anomaly_start=100, anomaly_end=150, amplitude=10.0)
    ens = RandomSubspaceEnsemble(seed=SEEDS[0])
    ens.fit(train_signal)
    labels = ens.predict(test_signal)
    assert len(labels) == n_samples
    assert all((label in (0, 1) for label in labels))

def test_predict_empty_signal():
    """predict() on an empty signal returns an empty list."""
    signal = [[] for _ in range(N_CHANNELS)]
    ens = RandomSubspaceEnsemble(seed=SEEDS[0])
    ens.fit(_make_normal_signal(n_samples=200))
    labels = ens.predict(signal)
    assert labels == []

def test_predict_detects_anomalies():
    """Positive behavioural test: ensemble detects anomaly time samples.

    Labels must have length n_samples (one per time sample). The anomaly
    region [anomaly_start:anomaly_end] should produce more label-1 values
    than the normal region [0:anomaly_start].
    """
    n_samples = 400
    anomaly_start, anomaly_end = (300, 350)
    signal = _make_signal_with_anomaly(n_samples=n_samples, anomaly_start=anomaly_start, anomaly_end=anomaly_end, amplitude=100.0, seed=7)
    normal_signal = [ch[:280] for ch in signal]
    ens = RandomSubspaceEnsemble(seed=SEEDS[0])
    ens.fit(normal_signal)
    labels = ens.predict(signal)
    assert isinstance(labels, list)
    assert len(labels) == n_samples
    anomaly_labels = labels[anomaly_start:anomaly_end]
    normal_labels = labels[0:anomaly_start]
    anomaly_detected = sum(anomaly_labels)
    normal_detected = sum(normal_labels)
    assert anomaly_detected > 0, 'No anomaly time samples detected'
    assert anomaly_detected > normal_detected, f'Anomaly region detections ({anomaly_detected}) not higher than normal region ({normal_detected})'

def test_score_returns_correct_length():
    """score() returns a list whose length equals the number of time samples."""
    n_samples = 200
    train_signal = _make_normal_signal(n_samples=n_samples, seed=1)
    test_signal = _make_normal_signal(n_samples=n_samples, seed=2)
    ens = RandomSubspaceEnsemble(seed=SEEDS[0])
    ens.fit(train_signal)
    scores = ens.score(test_signal)
    assert isinstance(scores, list)
    assert len(scores) == n_samples

def test_score_returns_non_negative_floats():
    """score() returns float values >= 0.0 per the interface contract."""
    n_samples = 200
    train_signal = _make_normal_signal(n_samples=n_samples, seed=1)
    test_signal = _make_signal_with_anomaly(n_samples=n_samples, anomaly_start=100, anomaly_end=150, amplitude=10.0)
    ens = RandomSubspaceEnsemble(seed=SEEDS[0])
    ens.fit(train_signal)
    scores = ens.score(test_signal)
    assert len(scores) == n_samples
    assert all((isinstance(s, float) for s in scores))
    assert all((s >= 0.0 for s in scores))

def test_score_empty_signal():
    """score() on an empty signal returns an empty list."""
    ens = RandomSubspaceEnsemble(seed=SEEDS[0])
    ens.fit(_make_normal_signal())
    scores = ens.score([])
    assert scores == []

def test_score_higher_at_anomalies():
    """Positive behavioural test: mean score on anomaly region > mean on normal region.

    Scores have length n_samples (one per time sample). We compare the mean
    score in the anomaly region [anomaly_start:anomaly_end] against the mean
    score in the normal region [0:anomaly_start] of the same signal.
    """
    n_samples = 400
    anomaly_start, anomaly_end = (300, 350)
    signal = _make_signal_with_anomaly(n_samples=n_samples, anomaly_start=anomaly_start, anomaly_end=anomaly_end, amplitude=100.0, seed=7)
    normal_signal = [ch[:280] for ch in signal]
    ens = RandomSubspaceEnsemble(seed=SEEDS[0])
    ens.fit(normal_signal)
    scores = ens.score(signal)
    assert isinstance(scores, list)
    assert len(scores) == n_samples
    anomaly_scores = scores[anomaly_start:anomaly_end]
    normal_scores = scores[0:anomaly_start]
    anomaly_mean = float(np.mean(anomaly_scores))
    normal_mean = float(np.mean(normal_scores))
    assert anomaly_mean > normal_mean, f'Mean anomaly-region score ({anomaly_mean:.4f}) not higher than mean normal-region score ({normal_mean:.4f})'

def test_same_seed_same_predictions():
    """Two ensembles with the same seed produce identical predictions and scores."""
    train_signal = _make_normal_signal(n_samples=200, seed=10)
    test_signal = _make_signal_with_anomaly(n_samples=200, anomaly_start=100, anomaly_end=150, seed=3)
    seed = SEEDS[0]
    ens1 = RandomSubspaceEnsemble(seed=seed)
    ens1.fit(train_signal)
    ens2 = RandomSubspaceEnsemble(seed=seed)
    ens2.fit(train_signal)
    labels1 = ens1.predict(test_signal)
    labels2 = ens2.predict(test_signal)
    assert labels1 == labels2
    scores1 = ens1.score(test_signal)
    scores2 = ens2.score(test_signal)
    assert scores1 == scores2

def test_refit_replaces_state():
    """Calling fit a second time rebuilds the ensemble from scratch.

    After a second fit on a different signal, predict still returns valid
    output of the correct length (n_samples).
    """
    n_samples = 200
    train_signal1 = _make_normal_signal(n_samples=n_samples, seed=10)
    train_signal2 = _make_signal_with_anomaly(n_samples=n_samples, anomaly_start=100, anomaly_end=150, seed=20)
    ens = RandomSubspaceEnsemble(seed=SEEDS[0])
    ens.fit(train_signal1)
    labels_first = ens.predict(train_signal1)
    assert len(labels_first) == n_samples
    ens.fit(train_signal2)
    labels_second = ens.predict(train_signal1)
    assert len(labels_second) == n_samples
    assert all((l in (0, 1) for l in labels_second))

def test_score_discriminates_with_extreme_anomaly() -> None:
    """A very large anomaly produces scores clearly higher in the anomaly region
    than in the normal region.

    Asserts the anomaly-region mean score exceeds 1.2x the normal-region
    mean score - a separation check that fails for a detector that
    returns constant scores.
    """
    n_samples = 400
    anomaly_start, anomaly_end = (300, 350)
    signal = _make_signal_with_anomaly(n_samples=n_samples, anomaly_start=anomaly_start, anomaly_end=anomaly_end, amplitude=50.0, seed=55)
    normal_signal = [ch[:280] for ch in signal]
    ens = RandomSubspaceEnsemble(seed=SEEDS[0])
    ens.fit(normal_signal)
    scores = ens.score(signal)
    assert isinstance(scores, list)
    assert len(scores) == n_samples
    anomaly_scores = scores[anomaly_start:anomaly_end]
    normal_scores = scores[0:anomaly_start]
    anomaly_mean = float(np.mean(anomaly_scores))
    normal_mean = float(np.mean(normal_scores))
    assert anomaly_mean > 1.2 * normal_mean, f'Anomaly-region mean ({anomaly_mean:.4f}) not sufficiently above 1.2x normal-region mean ({1.2 * normal_mean:.4f})'

def test_different_seeds_may_differ():
    """Two ensembles with different seeds can produce different channel subsets,
    though predictions on the same signal may still agree - we only verify both
    produce valid output without error.
    """
    n_samples = 200
    train_signal = _make_normal_signal(n_samples=n_samples, seed=1)
    test_signal = _make_signal_with_anomaly(n_samples=n_samples, anomaly_start=100, anomaly_end=150, seed=3)
    ens_a = RandomSubspaceEnsemble(seed=SEEDS[0])
    ens_a.fit(train_signal)
    ens_b = RandomSubspaceEnsemble(seed=SEEDS[1] if len(SEEDS) > 1 else SEEDS[0] + 1)
    ens_b.fit(train_signal)
    labels_a = ens_a.predict(test_signal)
    labels_b = ens_b.predict(test_signal)
    assert isinstance(labels_a, list)
    assert isinstance(labels_b, list)
    assert len(labels_a) == len(labels_b)
    assert len(labels_a) == n_samples
    assert all((l in (0, 1) for l in labels_a))
    assert all((l in (0, 1) for l in labels_b))
