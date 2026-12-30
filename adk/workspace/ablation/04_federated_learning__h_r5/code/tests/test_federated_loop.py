"""Tests for federated_loop.run_federated via its declared interface."""
import numpy as np
import pytest
import parameters
from federated_loop import run_federated


def test_returns_dict_with_required_keys():
    """run_federated returns a dict with keys 'method', 'alpha', 'final_acc', 'accuracy_history'."""
    alpha = parameters.DIRICHLET_ALPHA_LEVELS[0]
    seed = parameters.SMOKE_SEEDS[0]
    result = run_federated('fedavg', alpha, seed)
    assert isinstance(result, dict)
    assert 'method' in result
    assert 'alpha' in result
    assert 'final_acc' in result
    assert 'accuracy_history' in result


def test_method_and_alpha_keys_match_inputs():
    """The 'method' and 'alpha' keys in the result match the arguments passed in."""
    alpha = parameters.DIRICHLET_ALPHA_LEVELS[0]
    seed = parameters.SMOKE_SEEDS[0]
    result = run_federated('fedavg', alpha, seed)
    assert result['method'] == 'fedavg'
    assert result['alpha'] == alpha


def test_accuracy_history_is_list_of_floats():
    """The value under 'accuracy_history' is a list whose elements are all floats."""
    result = run_federated('fedavg', parameters.DIRICHLET_ALPHA_LEVELS[0], parameters.SMOKE_SEEDS[0])
    history = result['accuracy_history']
    assert isinstance(history, list)
    assert len(history) > 0
    for val in history:
        assert isinstance(val, float)


def test_accuracy_history_length_matches_rounds():
    """Length of accuracy_history equals the number of communication rounds."""
    result = run_federated('fedavg', parameters.DIRICHLET_ALPHA_LEVELS[0], parameters.SMOKE_SEEDS[0])
    n_rounds = getattr(parameters, 'SMOKE_N_ROUNDS', None) or parameters.N_ROUNDS
    assert len(result['accuracy_history']) == n_rounds


def test_accuracies_in_valid_range():
    """Every per-round accuracy is in [0, 1]."""
    result = run_federated('fedavg', parameters.DIRICHLET_ALPHA_LEVELS[0], parameters.SMOKE_SEEDS[0])
    for val in result['accuracy_history']:
        assert 0.0 <= val <= 1.0, f"Accuracy {val} outside [0, 1]"


def test_final_acc_equals_last_accuracy():
    """The 'final_acc' key equals the last element of 'accuracy_history'."""
    result = run_federated('fedavg', parameters.DIRICHLET_ALPHA_LEVELS[0], parameters.SMOKE_SEEDS[0])
    history = result['accuracy_history']
    assert result['final_acc'] == history[-1]


def test_invalid_method_raises_value_error():
    """An unrecognised method string raises ValueError."""
    with pytest.raises(ValueError):
        run_federated('invalid_method_xyz', parameters.DIRICHLET_ALPHA_LEVELS[0], parameters.SMOKE_SEEDS[0])


def test_deterministic_same_seed_same_result():
    """Two calls with the same (method, alpha, rep_seed) produce identical accuracy histories."""
    alpha = parameters.DIRICHLET_ALPHA_LEVELS[0]
    seed = parameters.SMOKE_SEEDS[0]
    r1 = run_federated('fedavg', alpha, seed)
    r2 = run_federated('fedavg', alpha, seed)
    assert r1['accuracy_history'] == r2['accuracy_history']
    assert r1['final_acc'] == r2['final_acc']


def test_fedprox_fixed_runs_and_produces_valid_history():
    """Method 'fedprox_fixed' executes and returns a well-formed accuracy history."""
    result = run_federated('fedprox_fixed', parameters.DIRICHLET_ALPHA_LEVELS[0], parameters.SMOKE_SEEDS[0])
    assert isinstance(result, dict)
    assert 'accuracy_history' in result
    assert len(result['accuracy_history']) > 0
    for val in result['accuracy_history']:
        assert 0.0 <= val <= 1.0


def test_adaptive_fedprox_runs_and_produces_valid_history():
    """Method 'adaptive_fedprox' executes and returns a well-formed accuracy history."""
    result = run_federated('adaptive_fedprox', parameters.DIRICHLET_ALPHA_LEVELS[0], parameters.SMOKE_SEEDS[0])
    assert isinstance(result, dict)
    assert 'accuracy_history' in result
    assert len(result['accuracy_history']) > 0
    for val in result['accuracy_history']:
        assert 0.0 <= val <= 1.0


def test_different_seeds_produce_different_histories():
    """Non-vacuous: different rep_seed values yield different accuracy histories."""
    alpha = parameters.DIRICHLET_ALPHA_LEVELS[0]
    seeds = parameters.SMOKE_SEEDS
    if len(seeds) < 2:
        seeds = [0, 1]
    r1 = run_federated('fedavg', alpha, seeds[0])
    r2 = run_federated('fedavg', alpha, seeds[1])
    assert r1['accuracy_history'] != r2['accuracy_history']


def test_accuracy_does_not_stay_at_chance_level():
    """Non-vacuous: after enough rounds, the best accuracy should exceed chance level (1/n_classes)."""
    result = run_federated('fedavg', parameters.DIRICHLET_ALPHA_LEVELS[0], parameters.SMOKE_SEEDS[0])
    chance = 1.0 / parameters.N_CLASSES
    best_accuracy = max(result['accuracy_history'])
    assert best_accuracy > chance, (
        f"Best accuracy {best_accuracy} did not exceed chance level {chance}"
    )


def test_all_methods_in_method_levels_are_accepted():
    """Each method declared in parameters.METHOD_LEVELS is accepted without error."""
    alpha = parameters.DIRICHLET_ALPHA_LEVELS[0]
    seed = parameters.SMOKE_SEEDS[0]
    for method in parameters.METHOD_LEVELS:
        result = run_federated(method, alpha, seed)
        assert isinstance(result, dict)
        assert 'accuracy_history' in result
        assert 'method' in result
        assert result['method'] == method
