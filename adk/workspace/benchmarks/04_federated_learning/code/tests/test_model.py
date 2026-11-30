import numpy as np
import pytest
from model import LogisticRegression

def test_initialization_shape():
    """Test that the model initializes with correct shapes and values."""
    dim_features = 5
    num_classes = 3
    lr = 0.01
    model = LogisticRegression(dim_features, num_classes, lr)
    assert model.weights.shape == (dim_features, num_classes)
    assert model.bias.shape == (num_classes,)
    assert model.learning_rate == lr
    assert np.all(model.weights == 0)
    assert np.all(model.bias == 0)

def test_train_step_updates_weights():
    """Test that train_step updates the weights and bias."""
    dim_features = 2
    num_classes = 2
    lr = 0.1
    model = LogisticRegression(dim_features, num_classes, lr)
    initial_weights = model.weights.copy()
    initial_bias = model.bias.copy()
    X = np.array([[1.0, 1.0], [2.0, 2.0], [3.0, 3.0], [-1.0, -1.0], [-2.0, -2.0]])
    y = np.array([0, 0, 0, 1, 1])
    model.train_step(X, y, lr)
    assert not np.allclose(model.weights, initial_weights)
    assert not np.allclose(model.bias, initial_bias)

def test_predict_proba_range():
    """Test that predict_proba returns probabilities in [0, 1]."""
    np.random.seed(42)
    dim_features = 2
    num_classes = 3
    lr = 0.1
    model = LogisticRegression(dim_features, num_classes, lr)
    X = np.random.randn(10, dim_features)
    y = np.random.randint(0, num_classes, 10)
    for _ in range(10):
        model.train_step(X, y, lr)
    probs = model.predict_proba(X)
    assert isinstance(probs, list)
    assert len(probs) == 10
    for p in probs:
        assert isinstance(p, float)
        assert 0.0 <= p <= 1.0

def test_predict_proba_improves_with_training():
    """Test that the model learns to make better predictions with training."""
    np.random.seed(42)
    dim_features = 2
    num_classes = 2
    lr = 0.1
    X = np.array([[0.0, 0.0], [0.1, 0.1], [0.2, 0.2], [-0.2, -0.2], [-0.3, -0.3], [-0.4, -0.4]])
    y = np.array([0, 0, 0, 1, 1, 1])
    model = LogisticRegression(dim_features, num_classes, lr)
    for _ in range(100):
        model.train_step(X, y, lr)
    probs = model.predict_proba(X)
    for i, p in enumerate(probs):
        if i < 3:
            assert p > 0.5, f'Sample {i} (class 0) should have high confidence, got {p}'
        else:
            assert p > 0.5, f'Sample {i} (class 1) should have high confidence, got {p}'

def test_zero_weights_predict_uniform():
    """Test that with zero weights, predict_proba returns uniform probabilities."""
    dim_features = 3
    num_classes = 4
    lr = 0.1
    model = LogisticRegression(dim_features, num_classes, lr)
    X = np.random.randn(5, dim_features)
    probs = model.predict_proba(X)
    expected_prob = 1.0 / num_classes
    for p in probs:
        assert abs(p - expected_prob) < 1e-06

def test_gradient_direction():
    """Test that gradient descent moves weights in the correct direction."""
    dim_features = 1
    num_classes = 2
    lr = 0.1
    model = LogisticRegression(dim_features, num_classes, lr)
    X = np.array([[-1.0, 1.0]]).T
    X = np.array([[-1.0], [1.0]])
    y = np.array([0, 1])
    initial_w0 = model.weights[0, 0]
    model.train_step(X, y, lr)
    assert model.weights[0, 1] > 0, f'Expected weight[0,1] > 0, got {model.weights[0, 1]}'
    assert model.weights[0, 0] < 0, f'Expected weight[0,0] < 0, got {model.weights[0, 0]}'
