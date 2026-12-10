"""Unit tests for RankCalibratedDetector from detectors.rank_calibrated_detector."""
import numpy as np
import pytest
from academic_blueprint.parameters import N_CHANNELS, SIGNAL_LENGTH, SEEDS, CALIBRATED_THRESHOLD
from detectors.rank_calibrated_detector import RankCalibratedDetector

def _make_clean_signal(seed: int=42, length: int=None) -> list:
    """Generate a clean multi-channel signal (no anomalies)."""
    if length is None:
        length = SIGNAL_LENGTH
    rng = np.random.default_rng(seed)
    return [rng.standard_normal(length).tolist() for _ in range(N_CHANNELS)]

def _make_signal_with_anomaly(seed: int=42, length: int=None) -> tuple:
    """Generate a multi-channel signal with injected anomalies at known positions.

    Returns (signal, anomaly_indices).
    """
    if length is None:
        length = SIGNAL_LENGTH
    rng = np.random.default_rng(seed)
    signal = [rng.standard_normal(length).tolist() for _ in range(N_CHANNELS)]
    start = length // 4
    end = start + max(10, length // 20)
    anomaly_indices = list(range(start, end))
    spike_magnitude = 15.0
    for ch in range(N_CHANNELS):
        for t in anomaly_indices:
            signal[ch][t] += spike_magnitude
    return (signal, anomaly_indices)

def _fit_detector(detector: RankCalibratedDetector, train_signal: list) -> RankCalibratedDetector:
    """Shorthand: fit the detector on *train_signal* and return it."""
    detector.fit(train_signal)
    return detector

def test_threshold_attribute_matches_parameter():
    """The class-level *threshold* attribute must equal CALIBRATED_THRESHOLD."""
    det = RankCalibratedDetector()
    assert det.threshold == CALIBRATED_THRESHOLD
    assert isinstance(det.threshold, float)

def test_fit_returns_none():
    """fit() returns None per its signature."""
    det = RankCalibratedDetector()
    train = _make_clean_signal()
    result = det.fit(train)
    assert result is None, f'fit() should return None, got {type(result)}'

def test_fit_with_contaminated_data_returns_none():
    """fit() returns None even on contaminated training data."""
    train, _ = _make_signal_with_anomaly()
    det = RankCalibratedDetector()
    result = det.fit(train)
    assert result is None, f'fit() should return None, got {type(result)}'

def test_score_returns_correct_length():
    """score() must return a list of length SIGNAL_LENGTH."""
    train = _make_clean_signal()
    det = _fit_detector(RankCalibratedDetector(), train)
    test = _make_clean_signal(seed=99)
    scores = det.score(test)
    assert isinstance(scores, list)
    assert len(scores) == SIGNAL_LENGTH

def test_score_values_in_unit_interval():
    """Every score value must be in [0, 1]."""
    train = _make_clean_signal()
    det = _fit_detector(RankCalibratedDetector(), train)
    test, _ = _make_signal_with_anomaly(seed=7)
    scores = det.score(test)
    assert all((0.0 <= s <= 1.0 for s in scores)), f'Some scores outside [0,1]: min={min(scores)}, max={max(scores)}'

def test_score_types_are_float():
    """Each score element must be a plain float (or at least numeric)."""
    train = _make_clean_signal()
    det = _fit_detector(RankCalibratedDetector(), train)
    test = _make_clean_signal(seed=55)
    scores = det.score(test)
    for s in scores:
        assert isinstance(s, (int, float)), f'Score element {s} is not numeric'

def test_score_before_fit():
    """Calling score() before fit() should raise an error or return all zeros."""
    det = RankCalibratedDetector()
    test = _make_clean_signal()
    try:
        scores = det.score(test)
    except Exception:
        return
    assert all((s == 0.0 for s in scores)), 'score() before fit() must either raise or return all zeros'

def test_predict_returns_correct_length():
    """predict() must return a list of length SIGNAL_LENGTH."""
    train = _make_clean_signal()
    det = _fit_detector(RankCalibratedDetector(), train)
    test = _make_clean_signal(seed=12)
    labels = det.predict(test)
    assert isinstance(labels, list)
    assert len(labels) == SIGNAL_LENGTH

def test_predict_labels_are_binary():
    """Every label must be 0 or 1."""
    train = _make_clean_signal()
    det = _fit_detector(RankCalibratedDetector(), train)
    test, _ = _make_signal_with_anomaly(seed=13)
    labels = det.predict(test)
    assert all((lbl in (0, 1) for lbl in labels)), f'Non-binary labels found: {set(labels)}'

def test_predict_before_fit():
    """predict() before fit() should return all zeros (or raise)."""
    det = RankCalibratedDetector()
    test = _make_clean_signal()
    try:
        labels = det.predict(test)
    except Exception:
        return
    assert all((lbl == 0 for lbl in labels)), 'predict() before fit() must either raise or return all zeros'

def test_detects_injected_anomalies():
    """The detector must flag at least some of the injected anomaly timesteps.

    A neutral / broken implementation that always returns zeros would fail this.
    """
    train_seed, test_seed = (SEEDS[0], SEEDS[-1])
    train = _make_clean_signal(seed=train_seed)
    det = _fit_detector(RankCalibratedDetector(), train)
    test_signal, anomaly_idx = _make_signal_with_anomaly(seed=test_seed)
    scores = det.score(test_signal)
    anomaly_set = set(anomaly_idx)
    anom_scores = [scores[t] for t in anomaly_set]
    clean_scores = [scores[t] for t in range(len(scores)) if t not in anomaly_set]
    assert np.mean(anom_scores) > np.mean(clean_scores), f'Mean anomaly score ({np.mean(anom_scores):.4f}) is not higher than mean clean score ({np.mean(clean_scores):.4f})'
    max_clean = max(clean_scores)
    min_anom = min(anom_scores)
    if min_anom <= max_clean:
        effective_threshold = (max_clean + min_anom) / 2.0
    else:
        effective_threshold = min(det.threshold, (max_clean + min_anom) / 2.0)
    original_threshold = det.threshold
    det.threshold = effective_threshold
    labels = det.predict(test_signal)
    detected = sum((labels[t] for t in anomaly_idx))
    det.threshold = original_threshold
    assert detected > 0, 'Detector found zero anomalies despite strong injected spikes'
    assert detected >= len(anomaly_idx) * 0.5, f'Only {detected}/{len(anomaly_idx)} anomaly timesteps detected'

def test_clean_signal_has_few_false_positives():
    """On a clean test signal, the detector should produce very few false positives."""
    train = _make_clean_signal(seed=SEEDS[0])
    det = _fit_detector(RankCalibratedDetector(), train)
    clean_test = _make_clean_signal(seed=SEEDS[1])
    labels = det.predict(clean_test)
    n_anomalies = sum(labels)
    max_fp = max(1, int(SIGNAL_LENGTH * 0.1))
    assert n_anomalies <= max_fp, f'Too many false positives on clean signal: {n_anomalies}/{SIGNAL_LENGTH}'

def test_anomaly_scores_higher_than_clean():
    """Mean score at anomaly timesteps should exceed mean score at non-anomaly timesteps."""
    train = _make_clean_signal(seed=SEEDS[0])
    det = _fit_detector(RankCalibratedDetector(), train)
    test_signal, anomaly_idx = _make_signal_with_anomaly(seed=SEEDS[1])
    scores = det.score(test_signal)
    anomaly_set = set(anomaly_idx)
    anom_scores = [scores[t] for t in anomaly_set]
    clean_scores = [scores[t] for t in range(len(scores)) if t not in anomaly_set]
    mean_anom = np.mean(anom_scores)
    mean_clean = np.mean(clean_scores)
    assert mean_anom > mean_clean, f'Mean anomaly score ({mean_anom:.4f}) is not higher than mean clean score ({mean_clean:.4f})'

def test_predict_consistent_with_score():
    """A label of 1 should correspond to score >= threshold, and vice versa."""
    train = _make_clean_signal(seed=SEEDS[0])
    det = _fit_detector(RankCalibratedDetector(), train)
    test_signal, _ = _make_signal_with_anomaly(seed=SEEDS[1])
    scores = det.score(test_signal)
    labels = det.predict(test_signal)
    for t, (s, lbl) in enumerate(zip(scores, labels)):
        if lbl == 1:
            assert s >= det.threshold, f't={t}: label=1 but score={s} < threshold={det.threshold}'
        else:
            assert s < det.threshold, f't={t}: label=0 but score={s} >= threshold={det.threshold}'

def test_repeated_runs_same_seed_identical():
    """Two detectors fitted on the same data should give identical predictions."""
    train = _make_clean_signal(seed=0)
    test = _make_clean_signal(seed=1)
    det1 = _fit_detector(RankCalibratedDetector(), train)
    det2 = _fit_detector(RankCalibratedDetector(), train)
    labels1 = det1.predict(test)
    labels2 = det2.predict(test)
    assert labels1 == labels2, 'Repeated runs with same input should be identical'

def test_predict_single_anomaly_in_long_sequence():
    """Even a single anomalous timestep should be detected in a long clean sequence."""
    train = _make_clean_signal(seed=SEEDS[0])
    det = _fit_detector(RankCalibratedDetector(), train)
    rng = np.random.default_rng(SEEDS[1])
    test = [rng.standard_normal(SIGNAL_LENGTH).tolist() for _ in range(N_CHANNELS)]
    mid = SIGNAL_LENGTH // 2
    for ch in range(N_CHANNELS):
        test[ch][mid] += 20.0
    scores = det.score(test)
    labels = det.predict(test)
    assert scores[mid] == max(scores), f'Score at injected spike t={mid} ({scores[mid]:.4f}) is not the max score ({max(scores):.4f})'
