import pytest
import numpy as np
from evaluation import compute_metrics, aggregate_metrics, F1_SCORE, F1_STD, PRECISION, RECALL, METHOD, SETTING, N_RUNS, STD_DEV, VALUE

class TestComputeMetrics:

    def test_perfect_detection(self):
        """All anomalies correctly detected with no false positives."""
        scores = [0.1, 0.2, 0.9, 0.8, 0.1]
        ground_truth = [0, 0, 1, 1, 0]
        threshold = 0.5
        result = compute_metrics(scores, ground_truth, threshold)
        assert set(result.keys()) == {PRECISION, RECALL, F1_SCORE}
        assert np.isclose(result[PRECISION], 1.0)
        assert np.isclose(result[RECALL], 1.0)
        assert np.isclose(result[F1_SCORE], 1.0)

    def test_no_positives_predicted(self):
        """When no scores exceed threshold, precision is 0.0."""
        scores = [0.1, 0.2, 0.3]
        ground_truth = [1, 0, 1]
        threshold = 0.9
        result = compute_metrics(scores, ground_truth, threshold)
        assert result[PRECISION] == 0.0
        assert result[F1_SCORE] == 0.0

    def test_no_ground_truth_positives(self):
        """When ground truth has no positives, recall is 0.0."""
        scores = [0.9, 0.8, 0.7]
        ground_truth = [0, 0, 0]
        threshold = 0.5
        result = compute_metrics(scores, ground_truth, threshold)
        assert result[RECALL] == 0.0
        assert result[F1_SCORE] == 0.0

    def test_partial_detection(self):
        """Verify precision, recall, and f1 for a partial detection case."""
        scores = [0.6, 0.7, 0.5, 0.1]
        ground_truth = [1, 1, 0, 1]
        threshold = 0.5
        result = compute_metrics(scores, ground_truth, threshold)
        assert np.isclose(result[PRECISION], 2.0 / 3.0)
        assert np.isclose(result[RECALL], 2.0 / 3.0)
        assert np.isclose(result[F1_SCORE], 2.0 / 3.0)

    def test_numpy_inputs(self):
        """Accepts numpy arrays as input."""
        scores = np.array([0.1, 0.9, 0.8, 0.2])
        ground_truth = np.array([0, 1, 1, 0])
        threshold = 0.5
        result = compute_metrics(scores, ground_truth, threshold)
        assert np.isclose(result[PRECISION], 1.0)
        assert np.isclose(result[RECALL], 1.0)
        assert np.isclose(result[F1_SCORE], 1.0)

    def test_empty_input_raises_value_error(self):
        """Empty input raises ValueError."""
        with pytest.raises(ValueError):
            compute_metrics([], [], 0.5)

    def test_scores_exactly_at_threshold_are_positive(self):
        """Scores >= threshold are predicted positive."""
        scores = [0.5, 0.5]
        ground_truth = [1, 1]
        threshold = 0.5
        result = compute_metrics(scores, ground_truth, threshold)
        assert np.isclose(result[PRECISION], 1.0)
        assert np.isclose(result[RECALL], 1.0)

    def test_no_f1_std_key_in_result(self):
        """compute_metrics result does not contain f1_std key."""
        scores = [0.1, 0.9]
        ground_truth = [0, 1]
        threshold = 0.5
        result = compute_metrics(scores, ground_truth, threshold)
        assert F1_STD not in result
        assert len(result) == 3

    def test_all_anomalies_missed(self):
        """All true anomalies are missed gives recall=0 but precision can be non-zero if FP exist."""
        scores = [0.9, 0.8, 0.1, 0.1]
        ground_truth = [0, 0, 1, 1]
        threshold = 0.5
        result = compute_metrics(scores, ground_truth, threshold)
        assert np.isclose(result[RECALL], 0.0)
        assert np.isclose(result[PRECISION], 0.0)
        assert np.isclose(result[F1_SCORE], 0.0)

    def test_all_false_positives(self):
        """All predicted anomalies are false positives."""
        scores = [0.9, 0.9, 0.1, 0.1]
        ground_truth = [0, 0, 1, 1]
        threshold = 0.5
        result = compute_metrics(scores, ground_truth, threshold)
        assert np.isclose(result[PRECISION], 0.0)
        assert np.isclose(result[RECALL], 0.0)
        assert np.isclose(result[F1_SCORE], 0.0)

    def test_metric_values_in_unit_interval(self):
        """All metrics are in [0, 1]."""
        rng = np.random.default_rng(42)
        scores = list(rng.random(100))
        ground_truth = list((rng.random(100) > 0.8).astype(int))
        threshold = 0.5
        result = compute_metrics(scores, ground_truth, threshold)
        for key in [PRECISION, RECALL, F1_SCORE]:
            assert 0.0 <= result[key] <= 1.0

class TestAggregateMetrics:

    def test_empty_input_returns_empty_list(self):
        """Empty all_runs returns empty list."""
        result = aggregate_metrics([])
        assert result == []

    def test_single_run_single_setting(self):
        """Single run produces per-setting and overall rows."""
        runs = [{'method': 'random_subspace', 'setting': 'n_subspaces=10', 'precision': 0.8, 'recall': 0.7, 'f1_score': 0.75}]
        result = aggregate_metrics(runs)
        assert isinstance(result, list)
        assert len(result) > 0
        for row in result:
            assert METHOD in row
            assert SETTING in row
            assert VALUE in row
            assert STD_DEV in row
            assert N_RUNS in row

    def test_output_row_keys(self):
        """Each output row has exactly the expected keys."""
        runs = [{'method': 'random_subspace', 'setting': 'n_subspaces=10', 'precision': 0.8, 'recall': 0.7, 'f1_score': 0.75}]
        result = aggregate_metrics(runs)
        for row in result:
            assert set(row.keys()) == {METHOD, 'metric', VALUE, STD_DEV, N_RUNS, SETTING}

    def test_multiple_runs_same_setting(self):
        """Multiple runs with same method and setting are aggregated."""
        runs = [{'method': 'random_subspace', 'setting': 'ns=10', 'f1_score': 0.6}, {'method': 'random_subspace', 'setting': 'ns=10', 'f1_score': 0.8}]
        result = aggregate_metrics(runs)
        f1_rows = [r for r in result if r['metric'] == F1_SCORE and r[SETTING] == 'ns=10']
        assert len(f1_rows) >= 1
        row = f1_rows[0]
        assert np.isclose(row[VALUE], 0.7)
        assert row[N_RUNS] == 2
        expected_std = np.std([0.6, 0.8], ddof=1)
        assert np.isclose(row[STD_DEV], expected_std)

    def test_single_run_std_dev_is_zero(self):
        """When a group has only one repetition, std_dev is 0.0."""
        runs = [{'method': 'dif', 'setting': 's1', 'f1_score': 0.5}]
        result = aggregate_metrics(runs)
        f1_rows = [r for r in result if r['metric'] == F1_SCORE and r[SETTING] == 's1']
        assert len(f1_rows) >= 1
        assert f1_rows[0][STD_DEV] == 0.0

    def test_overall_row_has_empty_setting(self):
        """The overall summary row has setting set to empty string."""
        runs = [{'method': 'random_subspace', 'setting': 'a=1', 'f1_score': 0.6}, {'method': 'random_subspace', 'setting': 'a=2', 'f1_score': 0.8}]
        result = aggregate_metrics(runs)
        overall_rows = [r for r in result if r[SETTING] == '']
        assert len(overall_rows) > 0
        overall_f1 = [r for r in overall_rows if r['metric'] == F1_SCORE]
        assert len(overall_f1) == 1
        assert np.isclose(overall_f1[0][VALUE], 0.7)
        assert overall_f1[0][N_RUNS] == 2

    def test_multiple_methods_produced_separately(self):
        """Rows for different methods are separate."""
        runs = [{'method': 'random_subspace', 'setting': 's1', 'f1_score': 0.6}, {'method': 'dif', 'setting': 's1', 'f1_score': 0.4}]
        result = aggregate_metrics(runs)
        methods_present = {r[METHOD] for r in result}
        assert 'random_subspace' in methods_present
        assert 'dif' in methods_present

    def test_missing_metric_key_skipped(self):
        """Rows with missing metric keys are skipped for that metric."""
        runs = [{'method': 'random_subspace', 'setting': 's1', 'precision': 0.8, 'recall': 0.7}, {'method': 'random_subspace', 'setting': 's1', 'precision': 0.9, 'f1_score': 0.5}]
        result = aggregate_metrics(runs)
        f1_rows = [r for r in result if r['metric'] == F1_SCORE and r[SETTING] == 's1']
        assert len(f1_rows) >= 1
        assert f1_rows[0][N_RUNS] == 1
        assert np.isclose(f1_rows[0][VALUE], 0.5)

    def test_value_is_float(self):
        """The 'value' field is a float."""
        runs = [{'method': 'random_subspace', 'setting': 's1', 'precision': 0.8}]
        result = aggregate_metrics(runs)
        for row in result:
            assert isinstance(row[VALUE], float)

    def test_n_runs_is_int(self):
        """The 'n_runs' field is an integer."""
        runs = [{'method': 'random_subspace', 'setting': 's1', 'precision': 0.8}, {'method': 'random_subspace', 'setting': 's1', 'precision': 0.9}]
        result = aggregate_metrics(runs)
        for row in result:
            assert isinstance(row[N_RUNS], int)
