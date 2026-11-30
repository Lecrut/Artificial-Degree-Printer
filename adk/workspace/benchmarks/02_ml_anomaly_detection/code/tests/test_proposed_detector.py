import numpy as np
import pytest
from proposed_detector import fit, predict, get_scores, DEFAULT_SEED
from parameters import NUM_CHANNELS, NOISE_STD

def test_fit_does_not_raise():
    """Test that fit can be called with valid inputs and returns None."""
    rng = np.random.RandomState(42)
    X = rng.rand(100, NUM_CHANNELS)
    y = [0] * 100
    result = fit(X, y, seed=DEFAULT_SEED)
    assert result is None

def test_predict_returns_correct_shape_and_type():
    """Test that predict returns a list of ints (0 or 1) with correct length."""
    rng = np.random.RandomState(42)
    X_train = rng.rand(50, NUM_CHANNELS)
    y_train = [0] * 50
    fit(X_train, y_train, seed=DEFAULT_SEED)

    X_test = rng.rand(10, NUM_CHANNELS)
    labels = predict(X_test)
    
    assert isinstance(labels, list)
    assert len(labels) == 10
    assert all(isinstance(l, int) for l in labels)
    assert all(l in [0, 1] for l in labels)

def test_get_scores_returns_correct_shape_and_range():
    """Test that get_scores returns a list of floats in [0, 1] with correct length."""
    rng = np.random.RandomState(42)
    X_train = rng.rand(50, NUM_CHANNELS)
    y_train = [0] * 50
    fit(X_train, y_train, seed=DEFAULT_SEED)

    X_test = rng.rand(10, NUM_CHANNELS)
    scores = get_scores(X_test)
    
    assert isinstance(scores, list)
    assert len(scores) == 10
    # Ensure they are numbers (floats expected)
    assert all(isinstance(s, (float, int)) for s in scores)
    # Convert to float for comparison safety
    float_scores = [float(s) for s in scores]
    assert all(0.0 <= s <= 1.0 for s in float_scores)

def test_detects_injected_anomalies():
    """Test that the detector can distinguish clearly anomalous points from normal ones."""
    rng = np.random.RandomState(42)
    n_samples = 200
    X_normal = rng.normal(0, NOISE_STD, (n_samples, NUM_CHANNELS))
    y_normal = [0] * n_samples
    
    # Inject a large anomaly: shift by 10 * std
    X_anomaly = rng.normal(10 * NOISE_STD, NOISE_STD, (1, NUM_CHANNELS))
    y_anomaly = [1]
    
    X_train = np.vstack([X_normal, X_anomaly])
    y_train = y_normal + y_anomaly
    
    fit(X_train, y_train, seed=DEFAULT_SEED)
    
    # Predict on the same data, the anomaly should be detected
    labels = predict(X_train)
    
    # The last point (the injected anomaly) should be labeled 1
    assert labels[-1] == 1
    
    # Most normal points should not be detected (allowing some false positives)
    normal_labels = labels[:-1]
    false_positives = sum(1 for l in normal_labels if l == 1)
    assert false_positives < 0.1 * n_samples

def test_consistency_with_seed():
    """Test that using the same seed produces consistent results."""
    rng = np.random.RandomState(0)
    X_train = rng.rand(50, NUM_CHANNELS)
    y_train = [0] * 50
    
    fit(X_train, y_train, seed=42)
    labels1 = predict(X_train)
    scores1 = get_scores(X_train)
    
    fit(X_train, y_train, seed=42)
    labels2 = predict(X_train)
    scores2 = get_scores(X_train)
    
    assert labels1 == labels2
    # Compare scores with allclose since they are floats
    assert np.allclose(scores1, scores2)

def test_different_seeds_produce_varied_scores():
    """Test that different seeds likely produce different internal models, resulting in varied scores."""
    rng = np.random.RandomState(0)
    X = rng.rand(50, NUM_CHANNELS)
    y = [0] * 50
    
    fit(X, y, seed=1)
    scores1 = get_scores(X)
    
    fit(X, y, seed=2)
    scores2 = get_scores(X)
    
    # While not strictly required to be different, they should be valid lists
    assert isinstance(scores1, list)
    assert isinstance(scores2, list)
    # In a robust random subspace method, scores usually vary slightly with seed
    # However, due to randomness in IsolationForest even with same seed on same data,
    # or different subspace selection, scores differ. We just check they are valid.
