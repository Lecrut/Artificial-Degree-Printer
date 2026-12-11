import pytest
import numpy as np
from metrics import compute_accuracy, compute_convergence_rounds, compute_drift, aggregate_metrics
from parameters import ASYMPTOTIC_ACC_THRESHOLD

def test_compute_accuracy_returns_last_element():
    """Positive test: accuracy should be the final (last) value in history."""
    history = [{'accuracy': 0.1, 'drift': 0.5}, {'accuracy': 0.3, 'drift': 0.4}, {'accuracy': 0.6, 'drift': 0.3}, {'accuracy': 0.8, 'drift': 0.2}, {'accuracy': 0.92, 'drift': 0.1}]
    assert compute_accuracy(history) == pytest.approx(0.92)

def test_compute_accuracy_single_element():
    history = [{'accuracy': 0.55, 'drift': 0.3}]
    assert compute_accuracy(history) == pytest.approx(0.55)

def test_compute_accuracy_empty_history_returns_zero():
    assert compute_accuracy([]) == 0.0

def test_compute_accuracy_all_zeros():
    """Detects a broken impl that always returns a positive value."""
    history = [{'accuracy': 0.0, 'drift': 0.0}, {'accuracy': 0.0, 'drift': 0.0}, {'accuracy': 0.0, 'drift': 0.0}]
    assert compute_accuracy(history) == 0.0

def test_compute_accuracy_perfect():
    history = [{'accuracy': 0.5, 'drift': 0.4}, {'accuracy': 0.7, 'drift': 0.3}, {'accuracy': 0.9, 'drift': 0.2}, {'accuracy': 1.0, 'drift': 0.1}]
    assert compute_accuracy(history) == pytest.approx(1.0)

def test_compute_convergence_rounds_first_round_above_threshold():
    """Round 0 already meets the threshold."""
    history = [{'accuracy': 0.9, 'drift': 0.1}, {'accuracy': 0.92, 'drift': 0.1}, {'accuracy': 0.95, 'drift': 0.1}]
    assert compute_convergence_rounds(history, 0.85) == 0

def test_compute_convergence_rounds_delayed_convergence():
    """Convergence happens at index 2."""
    history = [{'accuracy': 0.1, 'drift': 0.5}, {'accuracy': 0.3, 'drift': 0.4}, {'accuracy': 0.86, 'drift': 0.3}, {'accuracy': 0.9, 'drift': 0.2}, {'accuracy': 0.93, 'drift': 0.1}]
    assert compute_convergence_rounds(history, 0.85) == 2

def test_compute_convergence_rounds_never_reaches_threshold():
    history = [{'accuracy': 0.1, 'drift': 0.5}, {'accuracy': 0.2, 'drift': 0.4}, {'accuracy': 0.3, 'drift': 0.3}]
    assert compute_convergence_rounds(history, 0.95) == -1

def test_compute_convergence_rounds_empty_history():
    assert compute_convergence_rounds([], 0.5) == -1

def test_compute_convergence_rounds_exact_threshold():
    """Boundary: accuracy exactly equal to threshold should count."""
    history = [{'accuracy': 0.3, 'drift': 0.5}, {'accuracy': 0.85, 'drift': 0.3}, {'accuracy': 0.9, 'drift': 0.2}]
    assert compute_convergence_rounds(history, 0.85) == 1

def test_compute_convergence_rounds_uses_first_occurrence():
    """When threshold is reached multiple times, return the first index."""
    history = [{'accuracy': 0.5, 'drift': 0.5}, {'accuracy': 0.86, 'drift': 0.3}, {'accuracy': 0.7, 'drift': 0.4}, {'accuracy': 0.88, 'drift': 0.2}]
    assert compute_convergence_rounds(history, 0.85) == 1

def test_compute_drift_zero_when_all_clients_match_global():
    """Zero drift when every client model equals the global model."""
    global_model = np.array([1.0, 2.0, 3.0])
    client_models = [np.array([1.0, 2.0, 3.0]), np.array([1.0, 2.0, 3.0])]
    assert compute_drift(client_models, global_model) == pytest.approx(0.0)

def test_compute_drift_known_value():
    """Two clients at known distances from global."""
    global_model = np.array([0.0, 0.0])
    client_models = [np.array([3.0, 4.0]), np.array([0.0, 0.0])]
    expected = (5.0 + 0.0) / 2
    assert compute_drift(client_models, global_model) == pytest.approx(expected)

def test_compute_drift_empty_clients_returns_zero():
    global_model = np.array([1.0, 2.0])
    assert compute_drift([], global_model) == pytest.approx(0.0)

def test_compute_drift_single_client():
    """Single client at L2 distance 3.0 from global."""
    global_model = np.array([1.0, 1.0])
    client_models = [np.array([4.0, 1.0])]
    assert compute_drift(client_models, global_model) == pytest.approx(3.0)

def test_compute_drift_detects_nonzero_spread():
    """Positive test: distinct clients produce strictly positive drift."""
    global_model = np.array([0.0, 0.0, 0.0])
    client_models = [np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])]
    drift = compute_drift(client_models, global_model)
    assert drift > 0.0

def test_aggregate_metrics_empty_histories():
    result = aggregate_metrics([])
    assert set(result.keys()) == {'final_accuracy', 'accuracy_std', 'convergence_rounds', 'client_drift'}
    assert result['final_accuracy'] == 0.0
    assert result['accuracy_std'] == 0.0
    assert result['convergence_rounds'] == -1.0
    assert result['client_drift'] == 0.0

def test_aggregate_metrics_single_history():
    """Single history: std must be 0.0, final_accuracy is that history's last element."""
    histories = [[{'accuracy': 0.2, 'drift': 0.5}, {'accuracy': 0.5, 'drift': 0.3}, {'accuracy': 0.8, 'drift': 0.1}]]
    result = aggregate_metrics(histories)
    assert result['final_accuracy'] == pytest.approx(0.8)
    assert result['accuracy_std'] == 0.0

def test_aggregate_metrics_two_histories_mean_and_std():
    """Two histories: check mean and population std of final accuracies."""
    histories = [[{'accuracy': 0.0, 'drift': 0.5}, {'accuracy': 0.6, 'drift': 0.3}, {'accuracy': 0.8, 'drift': 0.1}], [{'accuracy': 0.0, 'drift': 0.5}, {'accuracy': 0.4, 'drift': 0.3}, {'accuracy': 0.6, 'drift': 0.1}]]
    result = aggregate_metrics(histories)
    expected_mean = (0.8 + 0.6) / 2
    expected_std = np.std([0.8, 0.6], ddof=0)
    assert result['final_accuracy'] == pytest.approx(expected_mean)
    assert result['accuracy_std'] == pytest.approx(expected_std)

def test_aggregate_metrics_all_converged():
    """All histories reach ASYMPTOTIC_ACC_THRESHOLD at a known round."""
    thresh = ASYMPTOTIC_ACC_THRESHOLD
    high = thresh + 0.01
    low = thresh - 0.01
    h1 = [{'accuracy': low, 'drift': 0.5}, {'accuracy': high, 'drift': 0.3}, {'accuracy': high, 'drift': 0.2}]
    h2 = [{'accuracy': low, 'drift': 0.5}, {'accuracy': high, 'drift': 0.3}, {'accuracy': high, 'drift': 0.2}]
    result = aggregate_metrics([h1, h2])
    assert result['convergence_rounds'] == pytest.approx(1.0)

def test_aggregate_metrics_none_converged():
    """No history reaches the threshold => convergence_rounds == -1.0."""
    histories = [[{'accuracy': 0.1, 'drift': 0.5}, {'accuracy': 0.2, 'drift': 0.4}], [{'accuracy': 0.3, 'drift': 0.5}, {'accuracy': 0.4, 'drift': 0.4}]]
    result = aggregate_metrics(histories)
    assert result['convergence_rounds'] == -1.0

def test_aggregate_metrics_keys_are_exactly_three():
    """Ensure exactly four keys are returned."""
    result = aggregate_metrics([[{'accuracy': 0.5, 'drift': 0.3}, {'accuracy': 0.7, 'drift': 0.1}]])
    assert len(result) == 4
    assert set(result.keys()) == {'final_accuracy', 'accuracy_std', 'convergence_rounds', 'client_drift'}

def test_aggregate_metrics_positive_test_detects_difference():
    """Two very different histories should produce non-zero std."""
    histories = [[{'accuracy': 0.9, 'drift': 0.1}, {'accuracy': 0.95, 'drift': 0.05}], [{'accuracy': 0.1, 'drift': 0.5}, {'accuracy': 0.2, 'drift': 0.4}]]
    result = aggregate_metrics(histories)
    assert result['accuracy_std'] > 0.0
