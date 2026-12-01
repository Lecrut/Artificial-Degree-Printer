import numpy as np
import pytest
from src.detectors import EnsembleDetector, ZScoreDetector
from src.parameters import N_CHANNELS, N_TIMESTEPS, N_SUBSPACES, Z_THRESHOLD, VOTE_RATIO

def _make_signals(n_channels: int, n_timesteps: int, seed: int, anomaly_time: int | None=None, amplitude: float=50.0) -> list[list[float]]:
    """
    Creates synthetic signals with a known anomaly at anomaly_time if provided.
    The returned list has length n_timesteps, where each element is a list of length n_channels.
    i.e., signals[t][c] is the value of channel c at timestep t.
    """
    rng = np.random.RandomState(seed)
    channels = [rng.normal(0.0, 1.0, n_timesteps).tolist() for _ in range(n_channels)]
    if anomaly_time is not None:
        for ch in channels:
            if 0 <= anomaly_time < n_timesteps:
                ch[anomaly_time] = amplitude
    signals = [[ch[t] for ch in channels] for t in range(n_timesteps)]
    return signals

def test_ensemble_detector_initialization():
    """Test that EnsembleDetector can be instantiated with valid parameters."""
    detector = EnsembleDetector(n_subspaces=5, seed=42)
    assert detector is not None
    assert detector.n_subspaces == 5
    assert detector.seed == 42

def test_ensemble_detector_detect_returns_correct_shape():
    """
    Test that detect returns a list of labels with length equal to the number of timesteps.
    """
    n_test_timesteps = 10
    n_test_channels = 5
    signals = _make_signals(n_test_channels, n_test_timesteps, seed=42)
    detector = EnsembleDetector(n_subspaces=3, seed=42)
    result = detector.detect(signals)
    assert isinstance(result, list)
    assert len(result) == n_test_timesteps
    for label in result:
        assert isinstance(label, (int, np.integer)), f'Label must be an integer, got {type(label)}'
        assert label in [0, 1], f'Label must be 0 or 1, got {label}'

def test_ensemble_detector_detects_anomaly():
    """
    Positive test: An injected anomaly at a specific time should be detected.
    """
    n_test_timesteps = 100
    anomaly_time = 5
    amplitude = 100.0
    signals = _make_signals(N_CHANNELS, n_test_timesteps, seed=42, anomaly_time=anomaly_time, amplitude=amplitude)
    
    detector = EnsembleDetector(n_subspaces=N_SUBSPACES, seed=42)
    result = detector.detect(signals)
    
    # Verify that the anomaly is detected. 
    # The exact timing might vary depending on how the detector aggregates votes or handles windows, 
    # but a large spike should trigger a detection somewhere in the signal, preferably near the source.
    # However, to be robust against implementation details (like smoothing or window offsets), 
    # we assert that *some* anomaly is detected in the vicinity of the injected one.
    # We use a window of +/- 2 timesteps. 
    # If the detector is robust, it should catch it.
    
    neighborhood_start = max(0, anomaly_time - 2)
    neighborhood_end = min(n_test_timesteps, anomaly_time + 3) # exclusive
    
    detected_in_neighborhood = any((result[i] == 1 for i in range(neighborhood_start, neighborhood_end)))
    
    # Additionally, we can check if it's detected *anywhere* to ensure the detector isn't totally broken, 
    # but the neighborhood check is the meaningful test for localization.
    # Let's stick to the neighborhood check as per previous attempts.
    
    assert detected_in_neighborhood, f'Anomaly not detected near time {anomaly_time}. Result slice: {result[anomaly_time-2:anomaly_time+3]}'

def test_ensemble_detector_clean_data_no_false_positives():
    """
    Test that clean data does NOT trigger detections for all timesteps.
    """
    n_test_timesteps = 100
    signals = _make_signals(N_CHANNELS, n_test_timesteps, seed=999)
    detector = EnsembleDetector(n_subspaces=N_SUBSPACES, seed=42)
    result = detector.detect(signals)
    assert len(result) == n_test_timesteps
    assert not all((l == 1 for l in result)), 'Detector flagged ALL timesteps as anomalies on clean data'

def test_ensemble_detector_determinism():
    """Test that the same seed produces the same results."""
    n_test_timesteps = 50
    anomaly_time = n_test_timesteps // 2
    signals = _make_signals(N_CHANNELS, n_test_timesteps, seed=42, anomaly_time=anomaly_time)
    det1 = EnsembleDetector(n_subspaces=5, seed=123)
    det2 = EnsembleDetector(n_subspaces=5, seed=123)
    res1 = det1.detect(signals)
    res2 = det2.detect(signals)
    assert res1 == res2, 'Results should be deterministic for the same seed'

def test_zscore_detector_initialization():
    """Test that ZScoreDetector can be instantiated with valid parameters."""
    detector = ZScoreDetector(threshold=Z_THRESHOLD)
    assert detector is not None
    assert detector.threshold == Z_THRESHOLD

def test_zscore_detector_detect_returns_correct_shape():
    """
    Test that ZScoreDetector.detect returns a list of binary labels with length equal to timesteps.
    """
    n_test_timesteps = 10
    n_test_channels = 5
    signals = _make_signals(n_test_channels, n_test_timesteps, seed=42)
    detector = ZScoreDetector(threshold=Z_THRESHOLD)
    result = detector.detect(signals)
    assert isinstance(result, list)
    assert len(result) == n_test_timesteps
    for label in result:
        assert isinstance(label, (int, np.integer)), f'Label must be an integer, got {type(label)}'
        assert label in [0, 1], f'Label must be 0 or 1, got {label}'

def test_zscore_detector_detects_anomaly():
    """
    Positive test: A large spike at a specific time should be detected as an anomaly at that time.
    """
    n_test_timesteps = 50
    anomaly_time = 5
    signals = _make_signals(N_CHANNELS, n_test_timesteps, seed=42, anomaly_time=anomaly_time, amplitude=100.0)
    detector = ZScoreDetector(threshold=Z_THRESHOLD)
    result = detector.detect(signals)
    assert len(result) == n_test_timesteps
    assert result[anomaly_time] == 1, f'Anomaly not detected at time {anomaly_time} (result[anomaly_time]={result[anomaly_time]})'

def test_zscore_detector_clean_data():
    """
    Test that clean data with a high threshold results in no detections (all 0s),
    or at least doesn't flag a specific low-noise time if possible.
    For strict determinism with Z-score, clean data (N(0,1)) should rarely exceed 5.0.
    """
    n_test_timesteps = 100
    signals = _make_signals(N_CHANNELS, n_test_timesteps, seed=999)
    detector = ZScoreDetector(threshold=5.0)
    result = detector.detect(signals)
    assert len(result) == n_test_timesteps
    assert all((l == 0 for l in result)), f'False positives detected on clean data with high threshold: {result}'
