"""Tests for evaluator module (evaluate and aggregate_results)."""
import numpy as np
import pytest
from evaluator import BINARIZATION_THRESHOLD, evaluate, aggregate_results

class TestEvaluateReturnShape:
    """Basic return type, structure, and single-class edge cases."""

    def test_returns_dict_with_all_five_keys(self):
        """evaluate returns a dict with exactly the five declared metric keys."""
        scores = np.array([0.1, 0.8, 0.3, 0.9])
        labels = np.array([0, 1, 0, 1])
        result = evaluate(scores, labels)
        assert isinstance(result, dict)
        assert set(result.keys()) == {'auroc', 'auprc', 'precision', 'recall', 'f1_score'}

    def test_all_values_are_float_on_two_class_input(self):
        """Each metric value is a Python float for valid two-class input."""
        scores = np.array([0.2, 0.8, 0.3, 0.9])
        labels = np.array([0, 1, 0, 1])
        result = evaluate(scores, labels)
        for key, val in result.items():
            assert isinstance(val, float), f'{key} is {type(val)}, expected float'

    def test_all_zero_labels_returns_nan(self):
        """All-zero (single-class negative) labels yield NaN for every metric."""
        scores = np.array([0.1, 0.5, 0.9])
        labels = np.zeros(3, dtype=int)
        result = evaluate(scores, labels)
        for key in ('auroc', 'auprc', 'precision', 'recall', 'f1_score'):
            assert np.isnan(result[key]), f'{key} should be NaN for all-zero labels'

    def test_all_one_labels_returns_nan(self):
        """All-one (single-class positive) labels yield NaN for every metric."""
        scores = np.array([0.1, 0.5, 0.9])
        labels = np.ones(3, dtype=int)
        result = evaluate(scores, labels)
        for key in ('auroc', 'auprc', 'precision', 'recall', 'f1_score'):
            assert np.isnan(result[key]), f'{key} should be NaN for all-one labels'

    def test_empty_input_returns_nan(self):
        """Empty arrays (length 0) yield NaN for every metric."""
        scores = np.array([])
        labels = np.array([])
        result = evaluate(scores, labels)
        for key in ('auroc', 'auprc', 'precision', 'recall', 'f1_score'):
            assert np.isnan(result[key]), f'{key} should be NaN for empty input'

class TestEvaluateDetection:
    """Positive tests that verify real detection behaviour."""

    def test_perfect_separation_yields_auroc_one(self):
        """Perfectly separated scores produce AUROC = 1.0."""
        scores = np.array([0.1, 0.2, 0.8, 0.9])
        labels = np.array([0, 0, 1, 1])
        result = evaluate(scores, labels)
        assert result['auroc'] == pytest.approx(1.0), f"Expected AUROC 1.0, got {result['auroc']}"

    def test_inverse_separation_yields_auroc_below_half(self):
        """Inversely separated scores produce AUROC < 0.5."""
        scores = np.array([0.8, 0.9, 0.1, 0.2])
        labels = np.array([0, 0, 1, 1])
        result = evaluate(scores, labels)
        assert result['auroc'] < 0.5, f"Expected AUROC < 0.5, got {result['auroc']}"

    def test_perfect_detection_yields_precision_recall_f1_one(self):
        """All scores above threshold: precision=0.5, recall=1.0, F1=2/3."""
        scores = np.array([0.6, 0.7, 0.8, 0.9])
        labels = np.array([0, 0, 1, 1])
        result = evaluate(scores, labels)
        assert result['precision'] == pytest.approx(0.5)
        assert result['recall'] == pytest.approx(1.0)
        assert result['f1_score'] == pytest.approx(2.0 / 3.0)

    def test_all_negatives_predicted_yields_precision_zero(self):
        """When no sample meets the threshold, precision is 0 (zero_division=0)."""
        scores = np.array([0.05, 0.1, 0.15, 0.2])
        labels = np.array([0, 0, 1, 1])
        result = evaluate(scores, labels)
        assert result['precision'] == pytest.approx(0.0)
        assert result['recall'] == pytest.approx(0.0)

    def test_mixed_detection_gives_intermediate_metrics(self):
        """A mix of predicted positives/negatives with TP and FN gives intermediate recall."""
        scores = np.array([0.6, 0.2, 0.3, 0.4, 0.55, 0.65])
        labels = np.array([1, 0, 0, 1, 1, 1])
        result = evaluate(scores, labels)
        assert 0.0 < result['recall'] < 1.0
        assert 0.0 < result['precision'] <= 1.0
        assert 0.0 < result['f1_score'] <= 1.0

    def test_random_labels_auroc_near_half(self):
        """Random uncorrelated scores produce AUROC near 0.5."""
        rng = np.random.default_rng(42)
        n = 2000
        scores = rng.random(n)
        labels = (rng.random(n) < 0.5).astype(int)
        result = evaluate(scores, labels)
        assert 0.4 <= result['auroc'] <= 0.6, f"Random scores should give AUROC ~0.5, got {result['auroc']}"

    def test_auprc_higher_for_good_detector(self):
        """Better separation yields higher AUPRC."""
        labels = np.array([0, 0, 0, 0, 1, 1, 1, 1, 1])
        good_scores = np.array([0.1, 0.15, 0.2, 0.25, 0.55, 0.6, 0.65, 0.7, 0.8])
        poor_scores = np.array([0.3, 0.35, 0.4, 0.45, 0.42, 0.48, 0.52, 0.58, 0.62])
        good = evaluate(good_scores, labels)
        poor = evaluate(poor_scores, labels)
        assert good['auprc'] > poor['auprc'], f"Expected better detector AUPRC > worse, got {good['auprc']} vs {poor['auprc']}"

    def test_binariescore_at_threshold_boundary(self):
        """Scores exactly at BINARIZATION_THRESHOLD count as predicted positive (>=)."""
        scores = np.array([BINARIZATION_THRESHOLD, BINARIZATION_THRESHOLD + 0.1, BINARIZATION_THRESHOLD - 0.1, 0.1])
        labels = np.array([1, 1, 0, 0])
        result = evaluate(scores, labels)
        assert result['recall'] == pytest.approx(1.0), f"Scores at threshold should be predicted positive, recall={result['recall']}"
        assert result['precision'] == pytest.approx(1.0), f"All predicted positive should be TP, precision={result['precision']}"

    def test_f1_consistent_with_precision_and_recall(self):
        """F1 equals harmonic mean of precision and recall when both > 0."""
        scores = np.array([0.6, 0.2, 0.3, 0.4, 0.55, 0.65])
        labels = np.array([1, 0, 0, 1, 1, 1])
        result = evaluate(scores, labels)
        if result['precision'] > 0 and result['recall'] > 0:
            expected_f1 = 2.0 * result['precision'] * result['recall'] / (result['precision'] + result['recall'])
            assert result['f1_score'] == pytest.approx(expected_f1), f"F1 {result['f1_score']} != harmonic mean {expected_f1}"

class TestAggregateResults:
    """Tests for aggregate_results."""

    def test_returns_list_of_dicts(self):
        """aggregate_results returns a list where every element is a dict."""
        rows = [{'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.9}, {'metric': 'auroc', 'method': 'zscore', 'setting': 'easy', 'value': 0.7}]
        result = aggregate_results(rows, ['auroc'])
        assert isinstance(result, list)
        assert all((isinstance(r, dict) for r in result))

    def test_two_methods_two_repetitions_produces_at_least_two_groups(self):
        """Two methods across two repetitions yield at least two summary groups."""
        rows = [{'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.9}, {'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.95}, {'metric': 'auroc', 'method': 'zscore', 'setting': 'easy', 'value': 0.7}, {'metric': 'auroc', 'method': 'zscore', 'setting': 'easy', 'value': 0.6}]
        result = aggregate_results(rows, ['auroc'])
        assert len(result) >= 2, f'Expected at least 2 groups for 2 methods, got {len(result)}'

    def test_empty_rows_returns_empty_list(self):
        """Empty rows list returns an empty list."""
        result = aggregate_results([], ['auroc'])
        assert isinstance(result, list)
        assert len(result) == 0

    def test_output_dict_has_all_declared_keys(self):
        """Each summary dict has exactly the keys from the interface."""
        rows = [{'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.8}]
        result = aggregate_results(rows, ['auroc'])
        assert len(result) > 0
        for r in result:
            assert set(r.keys()) == {'method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'}

    def test_mean_value_computed_correctly(self):
        """The 'value' key in a summary group equals the mean of input values."""
        rows = [{'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.8}, {'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.9}, {'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.7}]
        result = aggregate_results(rows, ['auroc'])
        easy_rows = [r for r in result if r['setting'] == 'easy' and r['method'] == 'subspace']
        assert len(easy_rows) >= 1
        assert easy_rows[0]['value'] == pytest.approx(0.8, abs=1e-06)

    def test_sample_std_dev_with_ddof_one(self):
        """std_dev uses sample standard deviation (ddof=1)."""
        rows = [{'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.8}, {'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.9}, {'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.7}]
        result = aggregate_results(rows, ['auroc'])
        easy_rows = [r for r in result if r['setting'] == 'easy' and r['method'] == 'subspace']
        assert len(easy_rows) >= 1
        expected_std = float(np.std([0.8, 0.9, 0.7], ddof=1))
        assert easy_rows[0]['std_dev'] == pytest.approx(expected_std, abs=1e-06)

    def test_single_row_group_std_dev_is_zero(self):
        """A group with a single row has std_dev = 0.0."""
        rows = [{'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.85}]
        result = aggregate_results(rows, ['auroc'])
        easy_rows = [r for r in result if r['setting'] == 'easy']
        assert len(easy_rows) >= 1
        assert easy_rows[0]['std_dev'] == pytest.approx(0.0)

    def test_n_runs_counts_repetitions(self):
        """n_runs equals the number of input rows for a group."""
        rows = [{'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.8}, {'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.9}, {'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.7}]
        result = aggregate_results(rows, ['auroc'])
        easy_rows = [r for r in result if r['setting'] == 'easy']
        assert len(easy_rows) >= 1
        assert easy_rows[0]['n_runs'] == 3

    def test_cross_setting_aggregation_produces_empty_setting_row(self):
        """A row with setting='' aggregates across all settings for that method+metric."""
        rows = [{'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.9}, {'metric': 'auroc', 'method': 'subspace', 'setting': 'hard', 'value': 0.7}]
        result = aggregate_results(rows, ['auroc'])
        cross_rows = [r for r in result if r['setting'] == '' and r['method'] == 'subspace' and (r['metric'] == 'auroc')]
        assert len(cross_rows) == 1
        assert cross_rows[0]['value'] == pytest.approx(0.8, abs=1e-06)

    def test_nan_value_propagates_to_group(self):
        """If any value in a group is NaN, the group mean and std_dev are NaN."""
        nan = float('nan')
        rows = [{'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': 0.9}, {'metric': 'auroc', 'method': 'subspace', 'setting': 'easy', 'value': nan}]
        result = aggregate_results(rows, ['auroc'])
        easy_rows = [r for r in result if r['setting'] == 'easy']
        assert len(easy_rows) >= 1
        assert np.isnan(easy_rows[0]['value']), f"Expected NaN mean with NaN input, got {easy_rows[0]['value']}"
        assert np.isnan(easy_rows[0]['std_dev']), f"Expected NaN std_dev with NaN input, got {easy_rows[0]['std_dev']}"
