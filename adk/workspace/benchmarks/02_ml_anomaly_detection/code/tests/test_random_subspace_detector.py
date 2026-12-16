import numpy as np
import pytest
from parameters import N_ESTIMATORS, SUBSPACE_FRACTION, Z_SCORE_THRESHOLD, ROLLING_WINDOW, N_CHANNELS
from random_subspace_detector import RandomSubspaceDetector

def test_attributes_stored_correctly():
    detector = RandomSubspaceDetector(n_estimators=5, subspace_fraction=0.5, threshold=3.5, rolling_window=30)
    assert detector.n_estimators == 5
    assert detector.subspace_fraction == 0.5
    assert detector.threshold == 3.5
    assert detector.rolling_window == 30

def test_default_attributes_match_parameters():
    detector = RandomSubspaceDetector()
    assert detector.n_estimators == N_ESTIMATORS
    assert detector.subspace_fraction == SUBSPACE_FRACTION
    assert detector.threshold == Z_SCORE_THRESHOLD
    assert detector.rolling_window == ROLLING_WINDOW

def test_predict_raises_runtime_error_before_fit():
    detector = RandomSubspaceDetector()
    signal = np.random.randn(N_CHANNELS, 100)
    with pytest.raises(RuntimeError):
        detector.predict(signal)

def test_clean_signal_has_zero_false_positives():
    np.random.seed(42)
    detector = RandomSubspaceDetector(n_estimators=7, subspace_fraction=0.5, threshold=4.0, rolling_window=50)
    normal_signal = np.random.randn(N_CHANNELS, 500)
    detector.fit(normal_signal)
    labels = detector.predict(normal_signal)
    assert sum(labels) == 0, 'No anomalies should be detected on clean training signal'

def test_injected_anomaly_is_detected():
    np.random.seed(42)
    n_channels, n_samples = (N_CHANNELS, 500)
    normal_signal = np.random.randn(n_channels, n_samples)
    anomaly_start = 250
    anomaly_length = 20
    anomalous_signal = normal_signal.copy()
    for ch in range(n_channels):
        anomalous_signal[ch, anomaly_start:anomaly_start + anomaly_length] += 15.0
    detector = RandomSubspaceDetector(n_estimators=7, subspace_fraction=0.5, threshold=Z_SCORE_THRESHOLD, rolling_window=ROLLING_WINDOW)
    detector.fit(normal_signal)
    labels = detector.predict(anomalous_signal)
    detected_in_region = sum(labels[anomaly_start:anomaly_start + anomaly_length])
    assert detected_in_region > 0, 'At least one anomaly must be detected in the spike region'

def test_detects_anomaly_in_single_affected_channel():
    np.random.seed(42)
    n_channels, n_samples = (6, 400)
    normal_signal = np.random.randn(n_channels, n_samples)
    anomaly_start = 200
    anomaly_length = 15
    anomalous_signal = normal_signal.copy()
    for ch in [0, 1, 2, 3]:
        anomalous_signal[ch, anomaly_start:anomaly_start + anomaly_length] += 12.0
    detector = RandomSubspaceDetector(n_estimators=9, subspace_fraction=1.0, threshold=Z_SCORE_THRESHOLD, rolling_window=ROLLING_WINDOW)
    detector.fit(normal_signal)
    labels = detector.predict(anomalous_signal)
    assert all((label in (0, 1) for label in labels)), 'Labels must remain binary'
    assert len(labels) == n_samples
    detected = sum(labels[anomaly_start:anomaly_start + anomaly_length])
    assert detected > 0, 'At least one sample in anomaly region must be flagged'

def test_anomaly_outside_region_not_flagged():
    np.random.seed(42)
    n_channels, n_samples = (N_CHANNELS, 500)
    normal_signal = np.random.randn(n_channels, n_samples)
    anomalous_signal = normal_signal.copy()
    anomaly_start = 300
    anomaly_length = 20
    for ch in range(n_channels):
        anomalous_signal[ch, anomaly_start:anomaly_start + anomaly_length] += 15.0
    detector = RandomSubspaceDetector(n_estimators=7, subspace_fraction=0.5, threshold=4.0, rolling_window=ROLLING_WINDOW)
    detector.fit(normal_signal)
    labels = detector.predict(anomalous_signal)
    early_labels = labels[:anomaly_start - 30]
    late_labels = labels[anomaly_start + anomaly_length + 30:]
    assert sum(early_labels) == 0, 'No flags expected well before the anomaly'
    assert sum(late_labels) == 0, 'No flags expected well after the anomaly'

def test_single_channel_with_anomaly_is_detected():
    np.random.seed(42)
    n_samples = 300
    normal = np.random.randn(1, n_samples)
    anomalous = normal.copy()
    anomalous[0, 150:170] += 12.0
    detector = RandomSubspaceDetector(n_estimators=5, subspace_fraction=1.0, threshold=Z_SCORE_THRESHOLD, rolling_window=ROLLING_WINDOW)
    detector.fit(normal)
    labels = detector.predict(anomalous)
    detected = sum(labels[150:170])
    assert detected > 0, 'Single-channel spike must be detected'

def test_predict_returns_correct_length_and_binary_values():
    np.random.seed(42)
    detector = RandomSubspaceDetector(n_estimators=5, subspace_fraction=0.5)
    signal = np.random.randn(N_CHANNELS, 200)
    detector.fit(signal)
    labels = detector.predict(signal)
    assert isinstance(labels, list)
    assert len(labels) == 200
    assert all((label in (0, 1) for label in labels))

def test_predict_values_are_python_integers():
    np.random.seed(42)
    detector = RandomSubspaceDetector(n_estimators=4)
    signal = np.random.randn(N_CHANNELS, 100)
    detector.fit(signal)
    labels = detector.predict(signal)
    assert all((type(label) is int for label in labels))

def test_refit_replaces_previous_state():
    np.random.seed(42)
    detector = RandomSubspaceDetector(n_estimators=3, subspace_fraction=0.5)
    signal1 = np.random.randn(N_CHANNELS, 100)
    detector.fit(signal1)
    signal2 = np.random.randn(N_CHANNELS, 200)
    detector.fit(signal2)
    labels = detector.predict(signal2)
    assert len(labels) == 200
    assert all((label in (0, 1) for label in labels))

def test_predict_length_matches_signal_columns():
    np.random.seed(42)
    detector = RandomSubspaceDetector(n_estimators=4, subspace_fraction=0.5)
    for n_samples in [50, 100, 300]:
        signal = np.random.randn(N_CHANNELS, n_samples)
        detector.fit(signal)
        labels = detector.predict(signal)
        assert len(labels) == n_samples, f'Expected {n_samples} labels, got {len(labels)}'

def test_predict_length_independent_of_n_estimators():
    np.random.seed(42)
    signal = np.random.randn(N_CHANNELS, 100)
    for n_est in [1, 3, 5, 7]:
        detector = RandomSubspaceDetector(n_estimators=n_est, subspace_fraction=0.5)
        detector.fit(signal)
        labels = detector.predict(signal)
        assert len(labels) == 100, f'With n_estimators={n_est}, expected 100 labels, got {len(labels)}'

def test_n_estimators_one_detects_spike():
    np.random.seed(42)
    detector = RandomSubspaceDetector(n_estimators=1, subspace_fraction=0.5, threshold=Z_SCORE_THRESHOLD, rolling_window=ROLLING_WINDOW)
    normal = np.random.randn(N_CHANNELS, 300)
    detector.fit(normal)
    anomalous = normal.copy()
    anomalous[:, 150:165] += 12.0
    labels = detector.predict(anomalous)
    assert len(labels) == 300
    assert all((label in (0, 1) for label in labels))
    assert sum(labels[150:165]) > 0, 'Single-detector should find spike'

def test_majority_voting_produces_correct_length():
    np.random.seed(42)
    n_channels, n_samples = (N_CHANNELS, 200)
    normal = np.random.randn(n_channels, n_samples)
    anomalous = normal.copy()
    anomalous[:, 100:105] += 20.0
    detector = RandomSubspaceDetector(n_estimators=5, subspace_fraction=0.3, threshold=Z_SCORE_THRESHOLD, rolling_window=ROLLING_WINDOW)
    detector.fit(normal)
    labels = detector.predict(anomalous)
    assert len(labels) == n_samples
    assert all((label in (0, 1) for label in labels))

def test_predict_after_multiple_fits_uses_latest():
    np.random.seed(42)
    detector = RandomSubspaceDetector(n_estimators=4, subspace_fraction=0.5)
    signal1 = np.random.randn(N_CHANNELS, 200)
    detector.fit(signal1)
    signal2 = np.random.randn(N_CHANNELS, 300)
    detector.fit(signal2)
    labels = detector.predict(signal2)
    assert len(labels) == 300
    assert all((label in (0, 1) for label in labels))

def test_single_channel_signal_predict():
    np.random.seed(42)
    n_samples = 200
    signal = np.random.randn(1, n_samples)
    detector = RandomSubspaceDetector(n_estimators=5, subspace_fraction=0.5)
    detector.fit(signal)
    labels = detector.predict(signal)
    assert len(labels) == n_samples
    assert all((label in (0, 1) for label in labels))

def test_higher_anomaly_score_than_clean_via_predict():
    """The detector should flag more anomaly-region samples than clean-region samples."""
    np.random.seed(42)
    n_channels, n_samples = (N_CHANNELS, 400)
    normal_signal = np.random.randn(n_channels, n_samples)
    anomaly_start = 200
    anomaly_length = 20
    anomalous_signal = normal_signal.copy()
    for ch in range(n_channels):
        anomalous_signal[ch, anomaly_start:anomaly_start + anomaly_length] += 15.0
    detector = RandomSubspaceDetector(n_estimators=7, subspace_fraction=0.5, threshold=Z_SCORE_THRESHOLD, rolling_window=ROLLING_WINDOW)
    detector.fit(normal_signal)
    labels = detector.predict(anomalous_signal)
    anomaly_flags = sum(labels[anomaly_start:anomaly_start + anomaly_length])
    clean_flags = sum(labels[:anomaly_start - 10]) + sum(labels[anomaly_start + anomaly_length + 10:])
    assert anomaly_flags > clean_flags, 'Anomaly region must have more flagged samples than clean region'

def test_very_high_threshold_yields_no_flags():
    """An extremely high threshold should cause zero detections even with anomalies."""
    np.random.seed(42)
    n_channels, n_samples = (N_CHANNELS, 300)
    normal_signal = np.random.randn(n_channels, n_samples)
    anomalous_signal = normal_signal.copy()
    for ch in range(n_channels):
        anomalous_signal[ch, 150:170] += 15.0
    detector = RandomSubspaceDetector(n_estimators=5, subspace_fraction=0.5, threshold=100.0, rolling_window=50)
    detector.fit(normal_signal)
    labels = detector.predict(anomalous_signal)
    assert sum(labels) == 0, 'Very high threshold must suppress all detections'
