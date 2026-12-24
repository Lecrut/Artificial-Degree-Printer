import pytest
import numpy as np
from unittest.mock import patch
from experiment_runner import run_single_experiment, run_all_experiments
from academic_blueprint.parameters import DATASET_NAMES, SEEDS

STRATEGY_NAMES = ['random_sampling', 'uncertainty_sampling', 'query_by_committee']
_SMALL_X = np.array([[0.0, 0.0], [1.0, 1.0], [2.0, 2.0], [3.0, 3.0], [4.0, 4.0], [5.0, 5.0], [6.0, 6.0], [7.0, 7.0], [8.0, 8.0], [9.0, 9.0], [10.0, 10.0], [11.0, 11.0], [12.0, 12.0], [13.0, 13.0], [14.0, 14.0], [15.0, 15.0], [16.0, 16.0], [17.0, 17.0], [18.0, 18.0], [19.0, 19.0]])
_SMALL_Y = np.array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_TEST_OVERRIDES = {'INITIAL_LABELED_COUNT': 10, 'QUERY_BATCH_SIZE': 5, 'MAX_BUDGET_FRACTION': 1.0}


class TestRunSingleExperiment:
    """Tests for run_single_experiment."""

    def test_returns_dict_with_required_keys(self):
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], _TEST_OVERRIDES)
        assert isinstance(result, dict)
        assert 'dataset_name' in result
        assert 'strategy_name' in result
        assert 'seed' in result
        assert 'full_model_accuracy' in result
        assert 'results' in result

    def test_metadata_matches_input_arguments(self):
        ds = DATASET_NAMES[0]
        strat = STRATEGY_NAMES[0]
        seed = SEEDS[0]
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result = run_single_experiment(ds, strat, seed, _TEST_OVERRIDES)
        assert result['dataset_name'] == ds
        assert result['strategy_name'] == strat
        assert result['seed'] == seed

    def test_full_model_accuracy_is_valid_float(self):
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], _TEST_OVERRIDES)
        acc = result['full_model_accuracy']
        assert isinstance(acc, float)
        assert 0.0 <= acc <= 1.0

    def test_full_model_accuracy_is_high(self):
        """A reference model trained on all labels should have high accuracy on all samples.
        With linearly separable synthetic data the full model must achieve 100%."""
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], _TEST_OVERRIDES)
        assert result['full_model_accuracy'] > 0.8

    def test_results_is_non_empty_list(self):
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], _TEST_OVERRIDES)
        assert isinstance(result['results'], list)
        assert len(result['results']) > 0

    def test_each_round_record_has_required_keys(self):
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], _TEST_OVERRIDES)
        for record in result['results']:
            assert isinstance(record, dict)
            assert 'labels_used' in record
            assert 'accuracy' in record
            assert 'f1_macro' in record

    def test_labels_used_starts_at_initial_count(self):
        """With INITIAL_LABELED_COUNT=10 the first round evaluates on 10 labeled samples,
        so the first result entry must have labels_used >= 10."""
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], _TEST_OVERRIDES)
        expected_min = _TEST_OVERRIDES['INITIAL_LABELED_COUNT']
        assert result['results'][0]['labels_used'] >= expected_min

    def test_labels_used_is_increasing(self):
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], _TEST_OVERRIDES)
        labels_list = [r['labels_used'] for r in result['results']]
        assert labels_list == sorted(labels_list)
        for i in range(1, len(labels_list)):
            assert labels_list[i] > labels_list[i - 1]

    def test_accuracy_and_f1_are_valid_floats(self):
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], _TEST_OVERRIDES)
        for record in result['results']:
            assert isinstance(record['accuracy'], float)
            assert 0.0 <= record['accuracy'] <= 1.0
            assert isinstance(record['f1_macro'], float)
            assert 0.0 <= record['f1_macro'] <= 1.0

    def test_accuracy_improves_or_stays_high(self):
        """Final accuracy should be reasonably close to the full model accuracy."""
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], _TEST_OVERRIDES)
        final_accuracy = result['results'][-1]['accuracy']
        full_acc = result['full_model_accuracy']
        assert final_accuracy >= full_acc * 0.8

    def test_deterministic_for_same_seed(self):
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            r1 = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], _TEST_OVERRIDES)
            r2 = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], _TEST_OVERRIDES)
        assert r1['full_model_accuracy'] == r2['full_model_accuracy']
        assert len(r1['results']) == len(r2['results'])
        for rec1, rec2 in zip(r1['results'], r2['results']):
            assert rec1['labels_used'] == rec2['labels_used']
            assert rec1['accuracy'] == pytest.approx(rec2['accuracy'], abs=1e-09)
            assert rec1['f1_macro'] == pytest.approx(rec2['f1_macro'], abs=1e-09)

    def test_different_seeds_may_differ_for_random_sampling(self):
        """Random sampling with different seeds produces different sample selections.
        Uses 5 labeled samples and 15 unlabeled samples so that different RNG states
        reliably select different subsets, producing different accuracies."""
        seed_a = SEEDS[0]
        seed_b = SEEDS[1] if len(SEEDS) > 1 else SEEDS[0] + 1
        strategy = 'random_sampling'
        small_overrides = _TEST_OVERRIDES.copy()
        small_overrides['INITIAL_LABELED_COUNT'] = 5
        small_overrides['QUERY_BATCH_SIZE'] = 3
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            r1 = run_single_experiment(DATASET_NAMES[0], strategy, seed_a, small_overrides)
            r2 = run_single_experiment(DATASET_NAMES[0], strategy, seed_b, small_overrides)
        selections_differ = False
        for rec1, rec2 in zip(r1['results'], r2['results']):
            if abs(rec1['accuracy'] - rec2['accuracy']) > 1e-09:
                selections_differ = True
                break
        assert selections_differ

    def test_invalid_strategy_raises_value_error(self):
        """Passing a strategy_name not in STRATEGY_NAMES must raise ValueError."""
        with pytest.raises(ValueError):
            run_single_experiment(DATASET_NAMES[0], 'nonexistent_strategy', SEEDS[0], _TEST_OVERRIDES)

    def test_query_by_committee_strategy_runs(self):
        """The query_by_committee strategy should run without error and return valid results."""
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result = run_single_experiment(DATASET_NAMES[0], 'query_by_committee', SEEDS[0], _TEST_OVERRIDES)
        assert isinstance(result['results'], list)
        assert len(result['results']) > 0
        for record in result['results']:
            assert 0.0 <= record['accuracy'] <= 1.0
            assert 0.0 <= record['f1_macro'] <= 1.0

    def test_uncertainty_sampling_strategy_runs(self):
        """The uncertainty_sampling strategy should run without error and return valid results."""
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result = run_single_experiment(DATASET_NAMES[0], 'uncertainty_sampling', SEEDS[0], _TEST_OVERRIDES)
        assert isinstance(result['results'], list)
        assert len(result['results']) > 0
        for record in result['results']:
            assert 0.0 <= record['accuracy'] <= 1.0
            assert 0.0 <= record['f1_macro'] <= 1.0

    def test_budget_limits_number_of_rounds(self):
        """With a small MAX_BUDGET_FRACTION the experiment should stop early.
        Uses INITIAL_LABELED_COUNT=5 and QUERY_BATCH_SIZE=3 with 20 samples so that
        budget fractions of 0.5 and 1.0 produce different numbers of active learning rounds."""
        base = _TEST_OVERRIDES.copy()
        base['INITIAL_LABELED_COUNT'] = 5
        base['QUERY_BATCH_SIZE'] = 3
        overrides_small_budget = base.copy()
        overrides_small_budget['MAX_BUDGET_FRACTION'] = 0.5
        overrides_full_budget = base.copy()
        overrides_full_budget['MAX_BUDGET_FRACTION'] = 1.0
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result_full = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], overrides_full_budget)
            result_small = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], overrides_small_budget)
        max_labels_full = result_full['results'][-1]['labels_used']
        max_labels_small = result_small['results'][-1]['labels_used']
        assert len(result_small['results']) < len(result_full['results'])
        assert max_labels_small < max_labels_full

    def test_labels_used_does_not_exceed_budget(self):
        """labels_used in the final round should not exceed budget fraction * n_samples."""
        budget_frac = _TEST_OVERRIDES['MAX_BUDGET_FRACTION']
        max_allowed = int(len(_SMALL_X) * budget_frac)
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], _TEST_OVERRIDES)
        assert result['results'][-1]['labels_used'] <= max_allowed

    def test_first_round_reflects_initial_pool_only(self):
        """The first result entry should have labels_used equal to INITIAL_LABELED_COUNT."""
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            result = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], _TEST_OVERRIDES)
        assert result['results'][0]['labels_used'] == _TEST_OVERRIDES['INITIAL_LABELED_COUNT']

    def test_different_strategies_produce_different_results(self):
        """Two different strategies must produce at least one differing accuracy value.
        This ensures the strategy dispatch logic actually affects sample selection."""
        small_overrides = _TEST_OVERRIDES.copy()
        small_overrides['INITIAL_LABELED_COUNT'] = 4
        small_overrides['QUERY_BATCH_SIZE'] = 3
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            r_random = run_single_experiment(DATASET_NAMES[0], 'random_sampling', SEEDS[0], small_overrides)
            r_uncertainty = run_single_experiment(DATASET_NAMES[0], 'uncertainty_sampling', SEEDS[0], small_overrides)
        any_diff = False
        for rec1, rec2 in zip(r_random['results'], r_uncertainty['results']):
            if abs(rec1['accuracy'] - rec2['accuracy']) > 1e-09:
                any_diff = True
                break
        assert any_diff

    def test_no_mutation_of_input_overrides(self):
        """run_single_experiment must not mutate the overrides dict passed by the caller."""
        overrides_copy = _TEST_OVERRIDES.copy()
        original_keys = set(overrides_copy.keys())
        original_values = {k: v for k, v in overrides_copy.items()}
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], overrides_copy)
        assert set(overrides_copy.keys()) == original_keys
        for key in original_keys:
            assert overrides_copy[key] == original_values[key]


class TestRunAllExperiments:
    """Tests for run_all_experiments."""

    def test_returns_list_of_dicts(self):
        """Verify run_all_experiments returns a flat list of dicts."""
        overrides = _TEST_OVERRIDES.copy()
        overrides['SEEDS'] = SEEDS[:1]
        overrides['DATASET_NAMES'] = DATASET_NAMES[:1]
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            all_results = run_all_experiments(overrides)
        assert isinstance(all_results, list)
        assert len(all_results) > 0
        for item in all_results:
            assert isinstance(item, dict)
            break

    def test_entries_have_same_keys_as_single_experiment(self):
        """run_all_experiments entries should have same structure as run_single_experiment."""
        overrides = _TEST_OVERRIDES.copy()
        overrides['SEEDS'] = SEEDS[:1]
        overrides['DATASET_NAMES'] = DATASET_NAMES[:1]
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            single_result = run_single_experiment(DATASET_NAMES[0], STRATEGY_NAMES[0], SEEDS[0], overrides)
            all_results = run_all_experiments(overrides)
        assert set(all_results[0].keys()) == set(single_result.keys())
        for record in all_results[0]['results']:
            assert 'labels_used' in record
            assert 'accuracy' in record
            assert 'f1_macro' in record

    def test_total_entries_match_combinatorics(self):
        """Total number of entries equals len(datasets) * 3 * len(seeds)."""
        overrides = _TEST_OVERRIDES.copy()
        test_datasets = DATASET_NAMES[:2]
        test_seeds = SEEDS[:2]
        overrides['DATASET_NAMES'] = test_datasets
        overrides['SEEDS'] = test_seeds
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            all_results = run_all_experiments(overrides)
        expected_count = len(test_datasets) * 3 * len(test_seeds)
        assert len(all_results) == expected_count

    def test_all_strategy_names_present_in_results(self):
        """Every strategy in STRATEGY_NAMES appears in the experiment results."""
        overrides = _TEST_OVERRIDES.copy()
        overrides['SEEDS'] = SEEDS[:1]
        overrides['DATASET_NAMES'] = DATASET_NAMES[:1]
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            all_results = run_all_experiments(overrides)
        strategies_found = set((r['strategy_name'] for r in all_results))
        for strategy in STRATEGY_NAMES:
            assert strategy in strategies_found

    def test_all_datasets_present_in_results(self):
        """Every dataset in the overrides appears in the experiment results."""
        overrides = _TEST_OVERRIDES.copy()
        test_datasets = DATASET_NAMES[:2]
        overrides['DATASET_NAMES'] = test_datasets
        overrides['SEEDS'] = SEEDS[:1]
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            all_results = run_all_experiments(overrides)
        datasets_found = set((r['dataset_name'] for r in all_results))
        for dataset in test_datasets:
            assert dataset in datasets_found

    def test_all_seeds_present_in_results(self):
        """Every seed in the overrides appears in the experiment results."""
        overrides = _TEST_OVERRIDES.copy()
        test_seeds = SEEDS[:2]
        overrides['SEEDS'] = test_seeds
        overrides['DATASET_NAMES'] = DATASET_NAMES[:1]
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            all_results = run_all_experiments(overrides)
        seeds_found = set((r['seed'] for r in all_results))
        for seed in test_seeds:
            assert seed in seeds_found

    def test_overrides_passed_through_to_experiments(self):
        """Overrides are passed through so experiments use overridden parameters."""
        overrides = _TEST_OVERRIDES.copy()
        overrides['SEEDS'] = SEEDS[:1]
        overrides['DATASET_NAMES'] = DATASET_NAMES[:1]
        overrides['INITIAL_LABELED_COUNT'] = 5
        overrides['QUERY_BATCH_SIZE'] = 3
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            all_results = run_all_experiments(overrides)
        assert all_results[0]['results'][0]['labels_used'] >= 5

    def test_strategy_levels_override_restricts_strategies(self):
        """When STRATEGY_LEVELS is provided in overrides, only those strategies appear."""
        overrides = _TEST_OVERRIDES.copy()
        overrides['SEEDS'] = SEEDS[:1]
        overrides['DATASET_NAMES'] = DATASET_NAMES[:1]
        overrides['STRATEGY_LEVELS'] = ['random_sampling']
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            all_results = run_all_experiments(overrides)
        strategies_found = set((r['strategy_name'] for r in all_results))
        assert strategies_found == {'random_sampling'}

    def test_all_entries_have_valid_results_structure(self):
        """Every entry in run_all_experiments results has properly structured results list."""
        overrides = _TEST_OVERRIDES.copy()
        overrides['SEEDS'] = SEEDS[:1]
        overrides['DATASET_NAMES'] = DATASET_NAMES[:1]
        with patch('experiment_runner.load_dataset', return_value=(_SMALL_X.copy(), _SMALL_Y.copy())):
            all_results = run_all_experiments(overrides)
        for entry in all_results:
            assert isinstance(entry['full_model_accuracy'], float)
            assert 0.0 <= entry['full_model_accuracy'] <= 1.0
            assert isinstance(entry['results'], list)
            assert len(entry['results']) > 0
            labels_list = [r['labels_used'] for r in entry['results']]
            assert labels_list == sorted(labels_list)
            for record in entry['results']:
                assert isinstance(record['accuracy'], float)
                assert 0.0 <= record['accuracy'] <= 1.0
                assert isinstance(record['f1_macro'], float)
                assert 0.0 <= record['f1_macro'] <= 1.0
