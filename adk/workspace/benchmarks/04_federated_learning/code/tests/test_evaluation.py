import numpy as np
from model import LogisticRegression
from evaluation import compute_metrics


def test_compute_metrics_interface():
    """Test that compute_metrics returns a dict with float accuracy and loss."""
    dim_features = 2
    num_classes = 2
    n_samples = 5
    np.random.seed(42)
    model = LogisticRegression(dim_features=dim_features, num_classes=num_classes, learning_rate=0.1)
    X = np.random.randn(n_samples, dim_features)
    y = np.random.randint(0, num_classes, n_samples)
    
    # One step to initialize
    model.train_step(X, y, 0.1)
    
    metrics = compute_metrics(model, (X, y))
    assert isinstance(metrics, dict)
    assert 'accuracy' in metrics
    assert 'loss' in metrics
    assert isinstance(metrics['accuracy'], float)
    assert isinstance(metrics['loss'], float)


def test_compute_metrics_perfect_accuracy():
    """Test that a trained model on separable data achieves high accuracy and low loss."""
    dim_features = 2
    num_classes = 2
    n_samples = 10
    np.random.seed(42)
    model = LogisticRegression(dim_features=dim_features, num_classes=num_classes, learning_rate=0.1)
    
    # Create separable data
    X = np.zeros((n_samples, dim_features))
    y = np.zeros(n_samples, dtype=int)
    for i in range(n_samples):
        c = i % num_classes
        y[i] = c
        X[i, c] = 5.0
        X[i, :] += np.random.randn(dim_features) * 0.1
    
    for _ in range(200):
        model.train_step(X, y, 0.5)
    
    metrics = compute_metrics(model, (X, y))
    assert metrics['accuracy'] > 0.9
    assert metrics['loss'] < 0.1


def test_compute_metrics_consistency():
    """Test that compute_metrics is deterministic."""
    dim_features = 2
    num_classes = 2
    n_samples = 10
    np.random.seed(42)
    model = LogisticRegression(dim_features=dim_features, num_classes=num_classes, learning_rate=0.1)
    X = np.random.randn(n_samples, dim_features)
    y = np.random.randint(0, num_classes, n_samples)
    
    model.train_step(X, y, 0.1)
    
    m1 = compute_metrics(model, (X, y))
    m2 = compute_metrics(model, (X, y))
    
    assert m1['accuracy'] == m2['accuracy']
    assert m1['loss'] == m2['loss']
