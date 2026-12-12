import numpy as np
import pytest
from server import aggregate, select_participants, compute_mean_gradient_norm, compute_weight_variance

def test_aggregate_returns_weighted_average():
    """Verify aggregate computes sample-count-weighted average correctly."""
    models = [np.array([[1.0, 2.0], [3.0, 4.0]]), np.array([[5.0, 6.0], [7.0, 8.0]])]
    sample_counts = [1, 3]
    result = aggregate(models, sample_counts)
    expected = (1.0 * models[0] + 3.0 * models[1]) / 4.0
    assert np.allclose(result, expected)
    assert result.shape == (2, 2)

def test_aggregate_single_client():
    """Verify aggregate returns the model when there is only one client."""
    models = [np.array([[10.0, 20.0], [30.0, 40.0]])]
    sample_counts = [5]
    result = aggregate(models, sample_counts)
    assert np.array_equal(result, models[0])

def test_aggregate_raises_on_empty_input():
    """Verify aggregate raises ValueError when inputs are empty."""
    with pytest.raises(ValueError):
        aggregate([], [])

def test_aggregate_raises_on_zero_sample_counts():
    """Verify aggregate raises ValueError when all sample counts are zero."""
    models = [np.array([[1.0], [2.0]])]
    sample_counts = [0]
    with pytest.raises(ValueError):
        aggregate(models, sample_counts)

def test_select_participants_deterministic():
    """Verify select_participants returns the same result for the same seed."""
    result1 = select_participants(10, 0.3, seed=42)
    result2 = select_participants(10, 0.3, seed=42)
    assert result1 == result2
    assert isinstance(result1, list)

def test_select_participants_sorted_and_in_range():
    """Verify select_participants returns sorted indices within [0, n_clients)."""
    result = select_participants(20, 0.5, seed=123)
    assert result == sorted(result)
    for idx in result:
        assert 0 <= idx < 20
        assert isinstance(idx, int)

def test_select_participants_zero_straggler_prob():
    """Verify all clients participate when straggler_prob is 0."""
    n_clients = 10
    result = select_participants(n_clients, 0.0, seed=42)
    assert result == list(range(n_clients))

def test_select_participants_high_straggler_prob():
    """Verify most clients drop out when straggler_prob is high."""
    result = select_participants(100, 0.9, seed=42)
    assert len(result) < 100

def test_compute_mean_gradient_norm_nonnegative():
    """Verify compute_mean_gradient_norm returns a non-negative float."""
    updates = [np.array([[1.0, 2.0], [3.0, 4.0]]), np.array([[0.5, 1.0], [1.5, 2.0]])]
    result = compute_mean_gradient_norm(updates)
    assert isinstance(result, float)
    assert result >= 0.0

def test_compute_mean_gradient_norm_empty_list():
    """Verify compute_mean_gradient_norm returns 0.0 for empty list."""
    result = compute_mean_gradient_norm([])
    assert result == 0.0

def test_compute_mean_gradient_norm_known_value():
    """Verify compute_mean_gradient_norm matches manual calculation."""
    updates = [np.array([[3.0, 4.0]])]
    result = compute_mean_gradient_norm(updates)
    assert np.isclose(result, 5.0)

def test_compute_mean_gradient_norm_multiple_updates():
    """Verify compute_mean_gradient_norm averages correctly over multiple updates."""
    updates = [np.array([[3.0, 0.0]]), np.array([[0.0, 4.0]])]
    result = compute_mean_gradient_norm(updates)
    assert np.isclose(result, 3.5)

def test_compute_weight_variance_identical_arrays():
    """Verify compute_weight_variance returns 0.0 for identical arrays."""
    weights = np.array([[1.0, 2.0], [3.0, 4.0]])
    prev_weights = np.array([[1.0, 2.0], [3.0, 4.0]])
    result = compute_weight_variance(weights, prev_weights)
    assert result == 0.0

def test_compute_weight_variance_nonnegative():
    """Verify compute_weight_variance returns a non-negative float."""
    weights = np.array([[1.0, 2.0], [3.0, 4.0]])
    prev_weights = np.array([[0.0, 0.0], [0.0, 0.0]])
    result = compute_weight_variance(weights, prev_weights)
    assert isinstance(result, float)
    assert result >= 0.0

def test_compute_weight_variance_known_value():
    """Verify compute_weight_variance matches manual calculation."""
    weights = np.array([[2.0, 4.0]])
    prev_weights = np.array([[0.0, 0.0]])
    result = compute_weight_variance(weights, prev_weights)
    assert np.isclose(result, 10.0)

def test_aggregate_raises_on_mismatched_lengths():
    """Verify aggregate raises ValueError when models and sample_counts have different lengths."""
    models = [np.array([[1.0, 2.0], [3.0, 4.0]])]
    sample_counts = [1, 3]
    with pytest.raises(ValueError):
        aggregate(models, sample_counts)
