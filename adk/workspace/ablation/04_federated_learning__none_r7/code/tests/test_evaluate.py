"""Tests for evaluate.run_experiment against the declared interface."""
import math
import pytest
from unittest.mock import patch
from evaluate import run_experiment
from params import DIRICHLET_LEVELS, LEARNING_RATE, LOCAL_EPOCHS, N_CLASSES, N_CLIENTS, N_FEATURES, N_REPS, N_ROUNDS, N_SAMPLES, PROX_MUT, SEEDS, STRAGGLER_RATE


def _make_fake_data(alpha, n_clients, n_samples, n_classes, n_features, seed):
    """Deterministic stand-in for generate_non_iid_data to isolate evaluate.py logic."""
    import numpy as np
    rng = np.random.default_rng(seed + int(alpha * 100))
    per = n_samples // n_clients
    client_X = [rng.standard_normal((per, n_features)) for _ in range(n_clients)]
    client_y = [rng.integers(0, n_classes, size=per) for _ in range(n_clients)]
    test_X = rng.standard_normal((n_samples, n_features))
    test_y = rng.integers(0, n_classes, size=n_samples)
    return client_X, client_y, test_X, test_y


def _make_fake_method_result(n_rounds):
    """Deterministic stand-in for fed_avg/fed_prox to isolate evaluate.py logic."""
    return {
        'per_round_accuracies': [0.4 + 0.01 * i for i in range(n_rounds)],
        'per_round_losses': [2.0 - 0.02 * i for i in range(n_rounds)],
        'final_test_accuracy': 0.4 + 0.01 * (n_rounds - 1),
        'final_test_loss': 2.0 - 0.02 * (n_rounds - 1),
    }


@pytest.fixture(scope='module')
def experiment_results():
    """Run the experiment once; every test shares the same result list."""
    return run_experiment()


def test_returns_a_list():
    """run_experiment must return a Python list (mocked data + methods)."""
    with patch('evaluate.generate_non_iid_data', side_effect=_make_fake_data), \
         patch('evaluate.fed_avg', return_value=_make_fake_method_result(N_ROUNDS)), \
         patch('evaluate.fed_prox', return_value=_make_fake_method_result(N_ROUNDS)):
        result = run_experiment()
    assert isinstance(result, list)


def test_result_length():
    """Total records must equal len(DIRICHLET_LEVELS) * 2 * N_REPS (mocked data + methods)."""
    with patch('evaluate.generate_non_iid_data', side_effect=_make_fake_data), \
         patch('evaluate.fed_avg', return_value=_make_fake_method_result(N_ROUNDS)), \
         patch('evaluate.fed_prox', return_value=_make_fake_method_result(N_ROUNDS)):
        result = run_experiment()
    expected = len(DIRICHLET_LEVELS) * 2 * N_REPS
    assert len(result) == expected


def test_every_record_has_required_keys(experiment_results):
    """Each result dict must contain all seven declared keys."""
    required_keys = {'method', 'alpha', 'run_index', 'seed', 'per_round_accuracies', 'per_round_losses', 'final_test_loss'}
    for rec in experiment_results:
        assert isinstance(rec, dict)
        assert set(rec.keys()) == required_keys


def test_method_field_is_valid_string(experiment_results):
    """The 'method' field must be either 'fed_avg' or 'fed_prox'."""
    valid = {'fed_avg', 'fed_prox'}
    for rec in experiment_results:
        assert rec['method'] in valid


def test_alpha_is_float(experiment_results):
    """The 'alpha' field must be a positive float."""
    for rec in experiment_results:
        assert isinstance(rec['alpha'], float)
        assert rec['alpha'] > 0


def test_run_index_type_and_range(experiment_results):
    """'run_index' must be int in range(N_REPS)."""
    for rec in experiment_results:
        assert isinstance(rec['run_index'], int)
        assert 0 <= rec['run_index'] < N_REPS


def test_seed_type_and_value():
    """The 'seed' field must be int equal to SEEDS[run_index], and the seed
    actually passed to generate_non_iid_data must also equal SEEDS[run_index]
    (not a transformed value)."""
    observed_seeds = []

    def spy_generate(alpha, n_clients, n_samples, n_classes, n_features, seed):
        observed_seeds.append(seed)
        return _make_fake_data(alpha, n_clients, n_samples, n_classes, n_features, seed)

    with patch('evaluate.generate_non_iid_data', side_effect=spy_generate), \
         patch('evaluate.fed_avg', return_value=_make_fake_method_result(N_ROUNDS)), \
         patch('evaluate.fed_prox', return_value=_make_fake_method_result(N_ROUNDS)):
        results = run_experiment()

    expected_seeds = [SEEDS[ri] for _alpha in DIRICHLET_LEVELS for _method in ('fed_avg', 'fed_prox') for ri in range(N_REPS)]
    mismatch_idx = next((i for i, (a, b) in enumerate(zip(observed_seeds, expected_seeds)) if a != b), None)
    assert observed_seeds == expected_seeds, (
        f'generate_non_iid_data received wrong seeds; first mismatch at index {mismatch_idx}'
    )

    for rec in results:
        assert isinstance(rec['seed'], int)
        assert rec['seed'] == SEEDS[rec['run_index']]


def test_per_round_accuracies_type_and_length(experiment_results):
    """per_round_accuracies must be list[float] of length N_ROUNDS."""
    for rec in experiment_results:
        acc = rec['per_round_accuracies']
        assert isinstance(acc, list)
        assert len(acc) == N_ROUNDS
        for val in acc:
            assert isinstance(val, float)


def test_per_round_losses_type_and_length(experiment_results):
    """per_round_losses must be list[float] of length N_ROUNDS.

    Also verifies that the values represent mean local training loss
    (not test loss): at least one record must have per_round_losses
    that differs from final_test_loss, confirming semantic distinction
    between training loss tracked per round and test-set loss.
    """
    found_distinction = False
    for rec in experiment_results:
        losses = rec['per_round_losses']
        assert isinstance(losses, list)
        assert len(losses) == N_ROUNDS
        for val in losses:
            assert isinstance(val, float)
        if any((not math.isclose(lv, rec['final_test_loss'], rel_tol=1e-09, abs_tol=1e-09) for lv in losses)):
            found_distinction = True
    assert found_distinction, 'per_round_losses values are indistinguishable from final_test_loss; they should represent mean local training loss, not test loss'


def test_final_test_loss_is_non_negative_float(experiment_results):
    """final_test_loss must be a float >= 0."""
    for rec in experiment_results:
        assert isinstance(rec['final_test_loss'], float)
        assert rec['final_test_loss'] >= 0.0


def test_accuracies_in_unit_interval(experiment_results):
    """Every accuracy value must lie in [0.0, 1.0]."""
    for rec in experiment_results:
        for val in rec['per_round_accuracies']:
            assert 0.0 <= val <= 1.0


def test_ordering_is_alpha_method_reps(experiment_results):
    """Records must be ordered by alpha (outer), method (middle), run_index (inner)."""
    expected_keys = [(alpha, method, rep) for alpha in DIRICHLET_LEVELS for method in ('fed_avg', 'fed_prox') for rep in range(N_REPS)]
    actual_keys = [(rec['alpha'], rec['method'], rec['run_index']) for rec in experiment_results]
    assert actual_keys == expected_keys


def test_every_method_alpha_group_has_n_reps(experiment_results):
    """Each unique (method, alpha) pair must have exactly N_REPS entries."""
    groups = {}
    for rec in experiment_results:
        key = (rec['method'], rec['alpha'])
        groups.setdefault(key, []).append(rec)
    for alpha in DIRICHLET_LEVELS:
        for method in ('fed_avg', 'fed_prox'):
            group_key = (method, alpha)
            assert group_key in groups, f'Missing group {group_key}'
            assert len(groups[group_key]) == N_REPS


def test_determinism():
    """Two calls to run_experiment must produce identical results, and the
    seed passed to generate_non_iid_data must equal SEEDS[rep] in both calls."""
    observed_seeds = []

    def spy_generate(alpha, n_clients, n_samples, n_classes, n_features, seed):
        observed_seeds.append(seed)
        return _make_fake_data(alpha, n_clients, n_samples, n_classes, n_features, seed)

    with patch('evaluate.generate_non_iid_data', side_effect=spy_generate), \
         patch('evaluate.fed_avg', return_value=_make_fake_method_result(N_ROUNDS)), \
         patch('evaluate.fed_prox', return_value=_make_fake_method_result(N_ROUNDS)):
        first = run_experiment()
        second = run_experiment()

    n_per_call = len(DIRICHLET_LEVELS) * 2 * N_REPS
    expected_seeds = ([SEEDS[ri] for _a in DIRICHLET_LEVELS for _m in ('fed_avg', 'fed_prox') for ri in range(N_REPS)] * 2)
    assert observed_seeds == expected_seeds, 'Seeds passed to generate_non_iid_data do not match SEEDS[rep]'

    assert len(second) == len(first)
    for rec_a, rec_b in zip(first, second):
        assert rec_a['method'] == rec_b['method']
        assert rec_a['alpha'] == rec_b['alpha']
        assert rec_a['run_index'] == rec_b['run_index']
        assert rec_a['seed'] == rec_b['seed']
        assert rec_a['seed'] == SEEDS[rec_a['run_index']]
        for a, b in zip(rec_a['per_round_accuracies'], rec_b['per_round_accuracies']):
            assert math.isclose(a, b, rel_tol=1e-09, abs_tol=1e-09)
        for a, b in zip(rec_a['per_round_losses'], rec_b['per_round_losses']):
            assert math.isclose(a, b, rel_tol=1e-09, abs_tol=1e-09)
        assert math.isclose(rec_a['final_test_loss'], rec_b['final_test_loss'], rel_tol=1e-09, abs_tol=1e-09)


def test_learning_produces_signal(experiment_results):
    """The experiment must produce real training dynamics, not static zeros.

    This test catches a neutral implementation that always returns the same
    value regardless of training: (a) at least one accuracy > 0, and (b) at
    least one final_test_loss > 0.
    """
    any_positive_acc = any((acc > 0.0 for rec in experiment_results for acc in rec['per_round_accuracies']))
    assert any_positive_acc, 'All accuracies are zero \u2014 learning produced no signal'
    any_positive_loss = any((rec['final_test_loss'] > 0.0 for rec in experiment_results))
    assert any_positive_loss, 'All final_test_losses are zero \u2014 no cross-entropy computed'