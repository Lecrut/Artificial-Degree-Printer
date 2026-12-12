import numpy as np
import pytest
from evaluator import compute_metrics, aggregate_results, aggregate_overall


class TestComputeMetrics:
    def test_perfect_predictions(self):
        y_true = [0, 1, 0, 1, 0]
        y_pred = [0, 1, 0, 1, 0]
        result = compute_metrics(y_true, y_pred)
        assert result['f1_score'] == 1.0
        assert result['precision'] == 1.0
        assert result['recall'] == 1.0
        assert result['n_true_anomalies'] == 2
        assert set(result.keys()) == {'f1_score', 'precision', 'recall', 'n_true_anomalies'}

    def test_no_anomalies_detected(self):
        y_true = [0, 1, 1, 0, 1]
        y_pred = [0, 0, 0, 0, 0]
        result = compute_metrics(y_true, y_pred)
        assert result['recall'] == 0.0
        assert result['n_true_anomalies'] == 3

    def test_false_positives(self):
        y_true = [0, 0, 0, 0, 0]
        y_pred = [1, 0, 0, 1, 0]
        result = compute_metrics(y_true, y_pred)
        assert result['precision'] == 0.0
        assert result['recall'] == 0.0
        assert result['n_true_anomalies'] == 0

    def test_partial_detection(self):
        y_true = [0, 1, 1, 0, 1, 0]
        y_pred = [0, 1, 0, 0, 0, 0]
        result = compute_metrics(y_true, y_pred)
        assert result['n_true_anomalies'] == 3
        assert result['recall'] == pytest.approx(1 / 3)
        assert result['precision'] == 1.0

    def test_empty_sequences(self):
        result = compute_metrics([], [])
        assert result['f1_score'] == 0.0
        assert result['precision'] == 0.0
        assert result['recall'] == 0.0
        assert result['n_true_anomalies'] == 0

    def test_different_lengths_raises(self):
        with pytest.raises(ValueError):
            compute_metrics([0, 1], [0])

    def test_return_types(self):
        result = compute_metrics([0, 1, 0], [0, 1, 1])
        assert isinstance(result['f1_score'], float)
        assert isinstance(result['precision'], float)
        assert isinstance(result['recall'], float)
        assert isinstance(result['n_true_anomalies'], int)
        for key in ['f1_score', 'precision', 'recall']:
            assert 0.0 <= result[key] <= 1.0


class TestAggregateResults:
    def _make_raw(self, method, setting, metric_val, rep=0, seed=0):
        return {
            'run_id': rep * 10 + seed + 1,
            'method': method,
            'contamination_ratio': setting,
            'repetition': rep,
            'seed_index': seed,
            'f1_score': metric_val,
            'precision': metric_val,
            'recall': metric_val,
            'y_true': [0, 1],
            'y_pred': [0, 1],
        }

    def test_empty_input_returns_empty(self):
        assert aggregate_results([]) == []

    def test_single_run(self):
        raw = [self._make_raw('zscore', 0.05, 0.8)]
        agg = aggregate_results(raw, metrics=['f1_score'])
        assert len(agg) == 1
        record = agg[0]
        assert record['method'] == 'zscore'
        assert record['metric'] == 'f1_score'
        assert record['mean'] == pytest.approx(0.8)
        assert record['std'] == 0.0
        assert record['n_runs'] == 1
        assert record['ci_low'] == record['mean']
        assert record['ci_high'] == record['mean']

    def test_multiple_runs_mean_and_std(self):
        vals = [0.7, 0.8, 0.9]
        raw = [self._make_raw('zscore', 0.05, v, rep=i) for i, v in enumerate(vals)]
        agg = aggregate_results(raw, metrics=['f1_score'])
        assert len(agg) == 1
        assert agg[0]['mean'] == pytest.approx(np.mean(vals))
        assert agg[0]['std'] == pytest.approx(np.std(vals, ddof=1))
        assert agg[0]['n_runs'] == 3
        assert agg[0]['ci_low'] < agg[0]['mean'] < agg[0]['ci_high']

    def test_grouping_by_method_and_setting(self):
        raw = [
            self._make_raw('zscore', 0.05, 0.5, rep=0),
            self._make_raw('zscore', 0.05, 0.6, rep=1),
            self._make_raw('random_subspace', 0.05, 0.9, rep=0),
            self._make_raw('zscore', 0.10, 0.3, rep=0),
        ]
        agg = aggregate_results(raw, metrics=['f1_score'])
        assert len(agg) == 3
        keys = [(r['method'], r['setting']) for r in agg]
        assert ('zscore', 'contamination_ratio=0.05') in keys
        assert ('random_subspace', 'contamination_ratio=0.05') in keys
        assert ('zscore', 'contamination_ratio=0.1') in keys

    def test_multiple_metrics(self):
        raw = [self._make_raw('zscore', 0.05, 0.5, rep=0)]
        agg = aggregate_results(raw, metrics=['f1_score', 'precision', 'recall'])
        metric_names = {r['metric'] for r in agg}
        assert metric_names == {'f1_score', 'precision', 'recall'}
        assert len(agg) == 3

    def test_sorted_output(self):
        raw = [
            self._make_raw('random_subspace', 0.10, 0.9, rep=0),
            self._make_raw('zscore', 0.10, 0.5, rep=0),
            self._make_raw('zscore', 0.05, 0.7, rep=0),
            self._make_raw('random_subspace', 0.05, 0.8, rep=0),
        ]
        agg = aggregate_results(raw, metrics=['f1_score', 'precision'])
        keys = [(r['metric'], r['method'], r['setting']) for r in agg]
        assert keys == sorted(keys)

    def test_output_keys(self):
        raw = [self._make_raw('zscore', 0.05, 0.5, rep=0)]
        agg = aggregate_results(raw, metrics=['f1_score'])
        expected_keys = {'method', 'metric', 'setting', 'mean', 'std', 'n_runs', 'ci_low', 'ci_high'}
        assert set(agg[0].keys()) == expected_keys


class TestAggregateOverall:
    def _make_raw(self, method, setting, metric_val, rep=0, seed=0):
        return {
            'run_id': rep * 10 + seed + 1,
            'method': method,
            'contamination_ratio': setting,
            'repetition': rep,
            'seed_index': seed,
            'f1_score': metric_val,
            'precision': metric_val,
            'recall': metric_val,
            'y_true': [0, 1],
            'y_pred': [0, 1],
        }

    def test_empty_input_returns_empty(self):
        assert aggregate_overall([]) == []

    def test_single_run(self):
        raw = [self._make_raw('zscore', 0.05, 0.75)]
        agg = aggregate_overall(raw, metrics=['f1_score'])
        assert len(agg) == 1
        record = agg[0]
        assert record['method'] == 'zscore'
        assert record['metric'] == 'f1_score'
        assert record['setting'] == ''
        assert record['mean'] == pytest.approx(0.75)
        assert record['std'] == 0.0
        assert record['n_runs'] == 1
        assert record['ci_low'] == record['mean']
        assert record['ci_high'] == record['mean']

    def test_pools_across_settings(self):
        vals = [0.6, 0.7, 0.8, 0.9]
        raw = [
            self._make_raw('zscore', 0.05, vals[0], rep=0),
            self._make_raw('zscore', 0.05, vals[1], rep=1),
            self._make_raw('zscore', 0.10, vals[2], rep=2),
            self._make_raw('zscore', 0.15, vals[3], rep=3),
        ]
        agg = aggregate_overall(raw, metrics=['f1_score'])
        assert len(agg) == 1
        assert agg[0]['n_runs'] == 4
        assert agg[0]['mean'] == pytest.approx(np.mean(vals))
        assert agg[0]['std'] == pytest.approx(np.std(vals, ddof=1))

    def test_groups_by_method_only(self):
        raw = [
            self._make_raw('zscore', 0.05, 0.5, rep=0),
            self._make_raw('zscore', 0.10, 0.6, rep=1),
            self._make_raw('random_subspace', 0.05, 0.9, rep=0),
            self._make_raw('random_subspace', 0.10, 0.8, rep=1),
        ]
        agg = aggregate_overall(raw, metrics=['f1_score'])
        assert len(agg) == 2
        methods = {r['method'] for r in agg}
        assert methods == {'zscore', 'random_subspace'}

    def test_multiple_metrics(self):
        raw = [self._make_raw('zscore', 0.05, 0.5, rep=0)]
        agg = aggregate_overall(raw, metrics=['f1_score', 'precision', 'recall'])
        assert len(agg) == 3
        metric_names = {r['metric'] for r in agg}
        assert metric_names == {'f1_score', 'precision', 'recall'}

    def test_sorted_output(self):
        raw = [
            self._make_raw('random_subspace', 0.10, 0.9, rep=0),
            self._make_raw('zscore', 0.10, 0.5, rep=0),
            self._make_raw('zscore', 0.05, 0.7, rep=1),
            self._make_raw('random_subspace', 0.05, 0.8, rep=1),
        ]
        agg = aggregate_overall(raw, metrics=['f1_score', 'precision'])
        keys = [(r['metric'], r['method']) for r in agg]
        assert keys == sorted(keys)

    def test_setting_always_empty(self):
        raw = [
            self._make_raw('zscore', 0.05, 0.5, rep=0),
            self._make_raw('zscore', 0.10, 0.6, rep=1),
        ]
        agg = aggregate_overall(raw, metrics=['f1_score'])
        for record in agg:
            assert record['setting'] == ''

    def test_output_keys(self):
        raw = [self._make_raw('zscore', 0.05, 0.5, rep=0)]
        agg = aggregate_overall(raw, metrics=['f1_score'])
        expected_keys = {'method', 'metric', 'setting', 'mean', 'std', 'n_runs', 'ci_low', 'ci_high'}
        assert set(agg[0].keys()) == expected_keys
