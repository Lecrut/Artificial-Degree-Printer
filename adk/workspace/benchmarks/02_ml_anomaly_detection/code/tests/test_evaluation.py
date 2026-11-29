import numpy as np
import pytest
from evaluation import evaluate


def test_evaluate_returns_correct_keys():
    """Verify that evaluate returns exactly the four required metric keys with float values."""
    X_train = np.ones((10, 3)) * 1.0
    X_test = np.ones((5, 3)) * 1.0
    y_test = np.zeros(5)
    result = evaluate('zscore', 3.0, 2, 5, 42, X_train, X_test, y_test)
    expected_keys = {'Accuracy', 'Precision', 'Recall', 'F1-Score'}
    assert set(result.keys()) == expected_keys
    for value in result.values():
        assert isinstance(value, float), f'Metric value must be float, got {type(value)}'


def test_evaluate_zscore_detects_anomaly_on_high_noise():
    """Test that ZScoreDetector correctly identifies anomalies injected as high noise.

    This is a positive test: we inject clear outliers (value 10) and verify they are detected 
    (high Recall) while normal points (small values) are mostly left alone.
    Since evaluate uses np.max(raw_scores, axis=1) for Z-score thresholds, we ensure that 
    the anomaly signal in at least one channel is strong enough to exceed the threshold 
    even after standardization.

    We use a large offset (value 10) so that the Z-score exceeds the threshold of 3.0 
    relative to the training data std (~1.0).
    """
    np.random.seed(42)
    # Training data with std ~ 1.0 and mean ~ 0
    X_train = np.random.randn(50, 3) * 1.0
    
    n_normal = 10
    n_anomaly = 10
    
    # Normal points are very close to zero (mean of training)
    X_normal = np.zeros((n_normal, 3))
    
    # Anomaly points have a value of 20 in the first channel.
    # Z-score for channel 0: (20 - mean_0) / std_0
    # Since mean ~ 0 and std ~ 1, Z-score ~ 20.
    # This is >> threshold 3.0, so it will be detected regardless of reduction method (max vs any)
    X_anomaly = np.zeros((n_anomaly, 3))
    X_anomaly[:, 0] = 20.0 
    
    X_test = np.vstack([X_normal, X_anomaly])
    y_test = np.array([0] * n_normal + [1] * n_anomaly)
    
    result = evaluate('zscore', 3.0, 2, 5, 42, X_train, X_test, y_test)
    
    # Verify metrics are valid floats
    assert isinstance(result['Recall'], float), f"Recall must be a float, got {type(result['Recall'])}"
    if np.isnan(result['Recall']) or np.isinf(result['Recall']):
        raise AssertionError(f"Recall is invalid: {result['Recall']} for {result}")
    
    # Verify binary predictions would be 1D (implicit in recall calculation logic)
    assert result['Recall'] >= 0.8, f"ZScoreDetector should detect most anomalies, got Recall {result['Recall']}"


def test_evaluate_rsdet_detects_anomaly_on_high_noise():
    """Test that RSDetector correctly identifies anomalies in a mixed normal/anomalous set.

    This is a positive test: we inject clear outliers (value 10) and verify they are detected 
    (high Recall) while normal points (small values) are mostly left alone.
    """
    np.random.seed(42)
    X_train = np.random.randn(50, 3)
    n_normal = 5
    n_anomaly = 5
    total = n_normal + n_anomaly
    X_normal = np.random.randn(n_normal, 3) * 0.5
    X_anomaly = np.ones((n_anomaly, 3)) * 5.0 + np.random.randn(n_anomaly, 3) * 0.1
    X_test = np.vstack([X_normal, X_anomaly])
    y_test = np.array([0] * n_normal + [1] * n_anomaly)
    result = evaluate('rsdet', 3.0, 2, 5, 42, X_train, X_test, y_test)
    assert isinstance(result['Recall'], float), f"Recall must be a float, got {type(result['Recall'])}"
    if np.isnan(result['Recall']) or np.isinf(result['Recall']):
        raise AssertionError(f"Recall is invalid: {result['Recall']} for {result}")
    assert result['Recall'] >= 0.5, f"RSDetector should detect clear outliers, got Recall {result['Recall']}"


def test_evaluate_handles_invalid_detector_type():
    """Test that evaluate returns zeroed metrics for invalid detector_type."""
    X_train = np.ones((10, 3))
    X_test = np.ones((5, 3))
    y_test = np.zeros(5)
    result = evaluate('invalid_detector', 3.0, 2, 5, 42, X_train, X_test, y_test)
    assert np.allclose(result['Precision'], 0.0)
    assert np.allclose(result['Recall'], 0.0)
    assert np.allclose(result['F1-Score'], 0.0)
    assert np.allclose(result['Accuracy'], 0.0)


def test_evaluate_handles_empty_input():
    """Test that evaluate returns zeroed metrics for empty inputs."""
    X_train = np.array([]).reshape(0, 3)
    X_test = np.array([]).reshape(0, 3)
    y_test = np.array([])
    result = evaluate('zscore', 3.0, 2, 5, 42, X_train, X_test, y_test)
    assert np.allclose(result['Precision'], 0.0)
    assert np.allclose(result['Recall'], 0.0)
    assert np.allclose(result['F1-Score'], 0.0)
    assert np.allclose(result['Accuracy'], 0.0)


def test_evaluate_accuracy_on_perfect_prediction():
    """Test that Accuracy is 1.0 when predictions perfectly match ground truth.

    This ensures the positive case for Accuracy metric works correctly.
    We use RSDetector here because ZScoreDetector with all-zero training data 
    leads to zero standard deviation, which may cause NaN or division by zero issues 
    in Z-score calculation, making it fail to produce valid predictions.
    """
    np.random.seed(42)
    X_train = np.ones((50, 3)) * 1.0
    X_test = np.ones((10, 3)) * 1.0
    y_test = np.zeros(10)
    result = evaluate('rsdet', 3.0, 2, 5, 42, X_train, X_test, y_test)
    assert result['Accuracy'] == 1.0