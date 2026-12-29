import pytest
import numpy as np
from parameters import (
    get_param,
    NUM_CLIENTS,
    NUM_CLASSES,
    N_FEATURES,
    SAMPLES_PER_CLASS,
    TEST_FRACTION,
    DIRICHLET_LEVELS,
    STRAGGLER_FRACTIONS,
    NUM_ROUNDS,
    NUM_REPS,
    SEEDS,
    LEARNING_RATE,
    LOCAL_EPOCHS,
    LOCAL_BATCH_SIZE,
    DRIFT_THRESHOLD,
    MU_ADJUSTMENT_FACTOR,
    MU_MAX,
    CONVERGENCE_THRESHOLD,
    SMOKE_OVERRIDES,
    LABELS,
    METRICS,
    MU_LEVELS,
)


class TestGetParamSmokeFalse:
    """Tests for get_param with smoke=False (default)."""

    def test_returns_num_clients_normal(self):
        assert get_param('NUM_CLIENTS') == NUM_CLIENTS

    def test_returns_num_rounds_normal(self):
        assert get_param('NUM_ROUNDS') == NUM_ROUNDS

    def test_returns_samples_per_class_normal(self):
        assert get_param('SAMPLES_PER_CLASS') == SAMPLES_PER_CLASS

    def test_returns_num_reps_normal(self):
        assert get_param('NUM_REPS') == NUM_REPS

    def test_default_smoke_is_false(self):
        assert get_param('NUM_CLIENTS') == get_param('NUM_CLIENTS', smoke=False)


class TestGetParamSmokeTrue:
    """Tests for get_param with smoke=True."""

    def test_num_rounds_smoke_reduced(self):
        result = get_param('NUM_ROUNDS', smoke=True)
        assert result == SMOKE_OVERRIDES['NUM_ROUNDS']
        assert result < NUM_ROUNDS

    def test_num_reps_smoke_reduced(self):
        result = get_param('NUM_REPS', smoke=True)
        assert result == SMOKE_OVERRIDES['NUM_REPS']
        assert result < NUM_REPS

    def test_samples_per_class_smoke_reduced(self):
        result = get_param('SAMPLES_PER_CLASS', smoke=True)
        assert result == SMOKE_OVERRIDES['SAMPLES_PER_CLASS']
        assert result < SAMPLES_PER_CLASS

    def test_num_clients_smoke_reduced(self):
        result = get_param('NUM_CLIENTS', smoke=True)
        assert result == SMOKE_OVERRIDES['NUM_CLIENTS']
        assert result < NUM_CLIENTS


class TestGetParamNotInSmokeOverrides:
    """Tests for parameters not present in SMOKE_OVERRIDES."""

    def test_non_override_returns_constant_when_smoke_true(self):
        result = get_param('LEARNING_RATE', smoke=True)
        assert result == LEARNING_RATE

    def test_non_override_returns_constant_when_smoke_false(self):
        result = get_param('LEARNING_RATE', smoke=False)
        assert result == LEARNING_RATE

    def test_num_classes_not_in_smoke(self):
        assert 'NUM_CLASSES' not in SMOKE_OVERRIDES
        assert get_param('NUM_CLASSES', smoke=True) == NUM_CLASSES

    def test_drift_threshold_not_in_smoke(self):
        assert 'DRIFT_THRESHOLD' not in SMOKE_OVERRIDES
        assert get_param('DRIFT_THRESHOLD', smoke=True) == DRIFT_THRESHOLD


class TestGetParamUnknownName:
    """Tests for unknown parameter names."""

    def test_unknown_name_returns_none(self):
        result = get_param('TOTALLY_FAKE_PARAM')
        assert result is None

    def test_unknown_name_smoke_true_returns_none(self):
        result = get_param('TOTALLY_FAKE_PARAM', smoke=True)
        assert result is None

    def test_lowercase_name_returns_none(self):
        assert get_param('num_rounds') is None

    def test_empty_string_returns_none(self):
        assert get_param('') is None


class TestGetParamReturnType:
    """Tests for return types of get_param."""

    def test_returns_int_for_num_clients(self):
        result = get_param('NUM_CLIENTS')
        assert isinstance(result, int)

    def test_returns_int_for_num_rounds_smoke(self):
        result = get_param('NUM_ROUNDS', smoke=True)
        assert isinstance(result, int)

    def test_returns_none_type_for_unknown(self):
        result = get_param('UNKNOWN')
        assert result is None


class TestModuleConstants:
    """Sanity checks on the module-level constants themselves."""

    def test_num_clients_positive(self):
        assert NUM_CLIENTS > 0

    def test_num_classes_positive(self):
        assert NUM_CLASSES > 0

    def test_n_features_positive(self):
        assert N_FEATURES > 0

    def test_samples_per_class_positive(self):
        assert SAMPLES_PER_CLASS > 0

    def test_test_fraction_between_0_and_1(self):
        assert 0.0 < TEST_FRACTION < 1.0

    def test_dirichlet_levels_all_positive(self):
        assert all(a > 0 for a in DIRICHLET_LEVELS)

    def test_straggler_fractions_between_0_and_1(self):
        assert all(0.0 <= s <= 1.0 for s in STRAGGLER_FRACTIONS)

    def test_num_rounds_positive(self):
        assert NUM_ROUNDS > 0

    def test_num_reps_positive(self):
        assert NUM_REPS > 0

    def test_seeds_all_positive(self):
        assert all(s > 0 for s in SEEDS)

    def test_learning_rate_positive(self):
        assert LEARNING_RATE > 0

    def test_convergence_threshold_between_0_and_1(self):
        assert 0.0 < CONVERGENCE_THRESHOLD < 1.0

    def test_smoke_overrides_keys_subset_of_module(self):
        for key in SMOKE_OVERRIDES:
            assert hasattr(__import__('parameters'), key)

    def test_smoke_overrides_values_smaller(self):
        for key, val in SMOKE_OVERRIDES.items():
            original = getattr(__import__('parameters'), key)
            assert val < original

    def test_labels_keys_are_substrings_of_metrics_or_methods(self):
        for key in LABELS:
            assert key in METRICS or key in ('fedavg', 'adaptive_fedprox', 'dirichlet_alpha', 'straggler_fraction', 'mu')

    def test_metrics_list_not_empty(self):
        assert len(METRICS) > 0

    def test_mu_levels_all_positive(self):
        assert all(m > 0 for m in MU_LEVELS)
