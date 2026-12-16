import itertools

import pytest

from academic_blueprint.parameters import (
    ALPHA_LEVELS,
    EPSILON_LEVELS,
    GAMMA_LEVELS,
    N_REPETITIONS,
    N_SEEDS,
    N_TEST_EPISODES,
    SMOKE_OVERRIDES,
    TEST_EPISODES,
    TRAINING_EPISODES,
    all_hyperparameter_combinations,
)


class TestAllHyperparameterCombinations:
    """Tests for the all_hyperparameter_combinations function."""

    def test_returns_list(self):
        result = all_hyperparameter_combinations()
        assert isinstance(result, list)

    def test_length_equals_cartesian_product(self):
        result = all_hyperparameter_combinations()
        expected_length = len(ALPHA_LEVELS) * len(GAMMA_LEVELS) * len(EPSILON_LEVELS)
        assert len(result) == expected_length

    def test_length_is_not_trivially_small(self):
        """Ensure the function produces the full grid (not a subset)."""
        result = all_hyperparameter_combinations()
        assert len(result) == 5 * 5 * 5  # 125 combos

    def test_elements_are_three_element_tuples(self):
        result = all_hyperparameter_combinations()
        for item in result:
            assert isinstance(item, tuple)
            assert len(item) == 3

    def test_elements_are_floats(self):
        result = all_hyperparameter_combinations()
        for alpha, gamma, epsilon in result:
            assert isinstance(alpha, float)
            assert isinstance(gamma, float)
            assert isinstance(epsilon, float)

    def test_values_come_from_declared_levels(self):
        result = all_hyperparameter_combinations()
        alpha_set = set(ALPHA_LEVELS)
        gamma_set = set(GAMMA_LEVELS)
        epsilon_set = set(EPSILON_LEVELS)
        for alpha, gamma, epsilon in result:
            assert alpha in alpha_set
            assert gamma in gamma_set
            assert epsilon in epsilon_set

    def test_matches_itertools_product_ordering(self):
        """Order must be itertools.product(ALPHA, GAMMA, EPSILON): alpha slowest, epsilon fastest."""
        result = all_hyperparameter_combinations()
        expected = list(itertools.product(ALPHA_LEVELS, GAMMA_LEVELS, EPSILON_LEVELS))
        assert result == expected

    def test_all_combinations_are_unique(self):
        result = all_hyperparameter_combinations()
        assert len(result) == len(set(result))

    def test_first_element_uses_first_levels(self):
        """First tuple should use the first value of each level list."""
        result = all_hyperparameter_combinations()
        assert result[0] == (ALPHA_LEVELS[0], GAMMA_LEVELS[0], EPSILON_LEVELS[0])

    def test_last_element_uses_last_levels(self):
        """Last tuple should use the last value of each level list."""
        result = all_hyperparameter_combinations()
        assert result[-1] == (ALPHA_LEVELS[-1], GAMMA_LEVELS[-1], EPSILON_LEVELS[-1])

    def test_unpacking_works(self):
        """Each element is directly unpackable into three named variables."""
        for alpha, gamma, epsilon in all_hyperparameter_combinations():
            assert 0.0 < alpha <= 1.0
            assert 0.0 < gamma <= 1.0
            assert 0.0 < epsilon <= 1.0


class TestConstants:
    """Tests for module-level constants."""

    def test_alpha_levels_is_list_of_five(self):
        assert isinstance(ALPHA_LEVELS, list)
        assert len(ALPHA_LEVELS) == 5
        assert all(isinstance(a, float) for a in ALPHA_LEVELS)

    def test_gamma_levels_is_list_of_five(self):
        assert isinstance(GAMMA_LEVELS, list)
        assert len(GAMMA_LEVELS) == 5
        assert all(isinstance(g, float) for g in GAMMA_LEVELS)

    def test_epsilon_levels_is_list_of_five(self):
        assert isinstance(EPSILON_LEVELS, list)
        assert len(EPSILON_LEVELS) == 5
        assert all(isinstance(e, float) for e in EPSILON_LEVELS)

    def test_training_episodes_positive_int(self):
        assert isinstance(TRAINING_EPISODES, int)
        assert TRAINING_EPISODES > 0

    def test_test_episodes_positive_int(self):
        assert isinstance(TEST_EPISODES, int)
        assert TEST_EPISODES > 0

    def test_n_seeds_positive_int(self):
        assert isinstance(N_SEEDS, int)
        assert N_SEEDS > 0

    def test_n_repetitions_positive_int(self):
        assert isinstance(N_REPETITIONS, int)
        assert N_REPETITIONS > 0

    def test_n_test_episodes_positive_int(self):
        assert isinstance(N_TEST_EPISODES, int)
        assert N_TEST_EPISODES > 0

    def test_smoke_overrides_is_dict_of_ints(self):
        assert isinstance(SMOKE_OVERRIDES, dict)
        for key, value in SMOKE_OVERRIDES.items():
            assert isinstance(key, str)
            assert isinstance(value, int)

    def test_smoke_overrides_reduces_training(self):
        """Smoke test should use fewer episodes than full experiment."""
        assert SMOKE_OVERRIDES["TRAINING_EPISODES"] < TRAINING_EPISODES

    def test_smoke_overrides_reduces_seeds(self):
        """Smoke test should use fewer seeds than full experiment."""
        assert SMOKE_OVERRIDES["N_SEEDS"] < N_SEEDS
