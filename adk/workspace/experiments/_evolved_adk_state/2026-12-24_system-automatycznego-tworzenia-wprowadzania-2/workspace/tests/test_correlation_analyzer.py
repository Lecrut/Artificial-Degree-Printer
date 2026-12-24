import numpy as np
import pytest
from correlation_analyzer import (
    CORRELATION_METRIC,
    QUALITY_METRIC_NAME,
    NO_CORRELATION,
    MIN_PAIRED_FOR_CORRELATION,
    compute_correlation,
    compare_by_category,
    compare_to_threshold,
)
from adk_params import CORRELATION_ALPHA


def _make_complexity(task_id: str, score: float) -> dict:
    return {
        'task_id': task_id,
        'composite_complexity_score': score,
        'module_count': 5,
        'module_line_count': 100.0,
        'private_ratio': 0.3,
        'task_count': 3,
        'failure_count': 1,
        'repair_iterations': 2,
    }


def _make_quality(task_id: str, completion_rate: float | None, has_results: bool = True) -> dict:
    qm: dict = {}
    if completion_rate is not None:
        qm[QUALITY_METRIC_NAME] = completion_rate
    return {
        'task_id': task_id,
        'has_results': has_results,
        'quality_metrics': qm,
    }


class TestConstants:

    def test_correlation_metric_is_string(self):
        assert isinstance(CORRELATION_METRIC, str)

    def test_quality_metric_name_is_string(self):
        assert isinstance(QUALITY_METRIC_NAME, str)

    def test_no_correlation_is_zero(self):
        assert NO_CORRELATION == 0.0

    def test_min_paired_is_positive_int(self):
        assert isinstance(MIN_PAIRED_FOR_CORRELATION, int)
        assert MIN_PAIRED_FOR_CORRELATION > 0


class TestComputeCorrelation:

    def test_insufficient_data_returns_none_defaults(self):
        """With fewer than MIN_PAIRED_FOR_CORRELATION pairs, r and p are None."""
        complexity_data = [_make_complexity('01_task_a', 0.5)]
        quality_data = {'01_task_a': _make_quality('01_task_a', 0.8)}
        result = compute_correlation(complexity_data, quality_data)
        assert result['pearson_r'] is None
        assert result['pearson_p'] is None
        assert result['spearman_r'] is None
        assert result['spearman_p'] is None
        assert result['is_significant'] is False
        assert result['sign'] == 'none'

    def test_empty_inputs_returns_defaults(self):
        result = compute_correlation([], {})
        assert result['pearson_r'] is None
        assert result['spearman_r'] is None
        assert result['n_paired'] == 0
        assert result['is_significant'] is False
        assert result['sign'] == 'none'

    def test_negative_correlation_detected(self):
        """Perfectly negatively correlated data yields r close to -1."""
        n = max(MIN_PAIRED_FOR_CORRELATION, 5)
        task_ids = [f'{i+1:02d}_t' for i in range(n)]
        scores = [i / (n - 1) for i in range(n)]
        rates = [1.0 - i / (n - 1) for i in range(n)]
        complexity_data = [_make_complexity(tid, s) for tid, s in zip(task_ids, scores)]
        quality_data = {tid: _make_quality(tid, r) for tid, r in zip(task_ids, rates)}
        result = compute_correlation(complexity_data, quality_data)
        assert result['n_paired'] == n
        assert result['pearson_r'] is not None
        assert np.isclose(result['pearson_r'], -1.0, atol=1e-6)
        assert result['sign'] == 'negative'

    def test_positive_correlation_detected(self):
        """Perfectly positively correlated data yields r close to +1."""
        n = max(MIN_PAIRED_FOR_CORRELATION, 5)
        task_ids = [f'{i+1:02d}_t' for i in range(n)]
        scores = [i / (n - 1) for i in range(n)]
        rates = [i / (n - 1) for i in range(n)]
        complexity_data = [_make_complexity(tid, s) for tid, s in zip(task_ids, scores)]
        quality_data = {tid: _make_quality(tid, r) for tid, r in zip(task_ids, rates)}
        result = compute_correlation(complexity_data, quality_data)
        assert result['n_paired'] == n
        assert result['pearson_r'] is not None
        assert np.isclose(result['pearson_r'], 1.0, atol=1e-6)
        assert result['sign'] == 'positive'

    def test_significance_flag_consistent(self):
        """is_significant is True when a p-value is below alpha and n >= MIN_PAIRED."""
        n = max(MIN_PAIRED_FOR_CORRELATION, 10)
        task_ids = [f'{i+1:02d}_t' for i in range(n)]
        scores = list(np.linspace(0, 1, n))
        rates = [1.0 - s for s in scores]
        complexity_data = [_make_complexity(tid, s) for tid, s in zip(task_ids, scores)]
        quality_data = {tid: _make_quality(tid, r) for tid, r in zip(task_ids, rates)}
        result = compute_correlation(complexity_data, quality_data)
        assert result['pearson_p'] is not None
        expected = (
            result['pearson_p'] < CORRELATION_ALPHA
            or (result['spearman_p'] is not None and result['spearman_p'] < CORRELATION_ALPHA)
        ) and result['n_paired'] >= MIN_PAIRED_FOR_CORRELATION
        assert result['is_significant'] == expected

    def test_entries_without_quality_excluded(self):
        """Benchmarks with has_results=False or no quality entry are excluded from pairing."""
        n = max(MIN_PAIRED_FOR_CORRELATION + 2, 5)
        task_ids = [f'{i+1:02d}_x' for i in range(n)]
        scores = [i / (n - 1) for i in range(n)]
        rates = [1.0 - i / (n - 1) for i in range(n)]
        complexity_data = [_make_complexity(tid, s) for tid, s in zip(task_ids, scores)]
        quality_data = {
            '01_x': _make_quality('01_x', rates[0]),
            '02_x': _make_quality('02_x', rates[1], has_results=False),
            '03_x': _make_quality('03_x', None),
        }
        for i in range(3, n):
            quality_data[task_ids[i]] = _make_quality(task_ids[i], rates[i])
        result = compute_correlation(complexity_data, quality_data)
        assert result['n_paired'] == n - 2

    def test_result_keys_present(self):
        result = compute_correlation([], {})
        expected_keys = {'pearson_r', 'pearson_p', 'spearman_r', 'spearman_p', 'n_paired', 'is_significant', 'sign'}
        assert set(result.keys()) == expected_keys

    def test_deterministic_same_result(self):
        """Two calls with the same inputs return identical results."""
        n = max(MIN_PAIRED_FOR_CORRELATION, 5)
        task_ids = [f'{i+1:02d}_t' for i in range(n)]
        scores = list(np.linspace(0.1, 0.9, n))
        rates = [1.0 - s for s in scores]
        complexity_data = [_make_complexity(tid, s) for tid, s in zip(task_ids, scores)]
        quality_data = {tid: _make_quality(tid, r) for tid, r in zip(task_ids, rates)}
        r1 = compute_correlation(complexity_data, quality_data)
        r2 = compute_correlation(complexity_data, quality_data)
        assert r1 == r2

    def test_spearman_also_computed(self):
        """Both Pearson and Spearman are returned when enough data."""
        n = max(MIN_PAIRED_FOR_CORRELATION, 6)
        task_ids = [f'{i+1:02d}_t' for i in range(n)]
        scores = [i / (n - 1) for i in range(n)]
        rates = [1.0 - i / (n - 1) for i in range(n)]
        complexity_data = [_make_complexity(tid, s) for tid, s in zip(task_ids, scores)]
        quality_data = {tid: _make_quality(tid, r) for tid, r in zip(task_ids, rates)}
        result = compute_correlation(complexity_data, quality_data)
        assert result['spearman_r'] is not None
        assert result['spearman_p'] is not None


class TestCompareByCategory:

    def test_empty_complexity_returns_empty_dict(self):
        result = compare_by_category([], {})
        assert result == {}

    def test_categories_derived_from_task_id_prefix(self):
        """Benchmarks with the same prefix end up in the same category."""
        complexity_data = [
            _make_complexity('01_rl_a', 0.3),
            _make_complexity('01_rl_b', 0.5),
            _make_complexity('02_ml_c', 0.7),
        ]
        quality_data = {
            '01_rl_a': _make_quality('01_rl_a', 0.9),
            '01_rl_b': _make_quality('01_rl_b', 0.8),
            '02_ml_c': _make_quality('02_ml_c', 0.6),
        }
        result = compare_by_category(complexity_data, quality_data)
        assert isinstance(result, dict)
        assert len(result) > 0
        for cat, info in result.items():
            assert isinstance(cat, str)
            assert 'benchmark_count' in info
            assert 'mean_complexity_score' in info
            assert 'mean_completion_rate' in info
            assert 'task_ids' in info
            assert isinstance(info['benchmark_count'], int)
            assert isinstance(info['mean_complexity_score'], float)
            assert isinstance(info['task_ids'], list)

    def test_mean_complexity_score_computed_correctly(self):
        complexity_data = [_make_complexity('01_task_a', 0.2), _make_complexity('01_task_b', 0.4)]
        quality_data = {
            '01_task_a': _make_quality('01_task_a', 0.9),
            '01_task_b': _make_quality('01_task_b', 0.7),
        }
        result = compare_by_category(complexity_data, quality_data)
        assert len(result) >= 1
        for info in result.values():
            if set(info['task_ids']) == {'01_task_a', '01_task_b'}:
                assert np.isclose(info['mean_complexity_score'], 0.3)
                break

    def test_no_quality_data_gives_none_completion(self):
        """When quality entries have no usable metrics, mean_completion_rate is None."""
        complexity_data = [_make_complexity('01_task_a', 0.5)]
        quality_data = {'01_task_a': _make_quality('01_task_a', None, has_results=False)}
        result = compare_by_category(complexity_data, quality_data)
        for info in result.values():
            if '01_task_a' in info['task_ids']:
                assert info['mean_completion_rate'] is None
                break

    def test_deterministic_same_result(self):
        complexity_data = [_make_complexity('01_a', 0.3), _make_complexity('02_b', 0.6)]
        quality_data = {'01_a': _make_quality('01_a', 0.9), '02_b': _make_quality('02_b', 0.5)}
        r1 = compare_by_category(complexity_data, quality_data)
        r2 = compare_by_category(complexity_data, quality_data)
        assert r1 == r2

    def test_result_contains_all_benchmarks(self):
        """Total benchmark count across categories equals len(complexity_data)."""
        complexity_data = [
            _make_complexity('01_a', 0.3),
            _make_complexity('01_b', 0.5),
            _make_complexity('02_c', 0.7),
        ]
        quality_data = {
            '01_a': _make_quality('01_a', 0.9),
            '01_b': _make_quality('01_b', 0.8),
            '02_c': _make_quality('02_c', 0.6),
        }
        result = compare_by_category(complexity_data, quality_data)
        total_count = sum(info['benchmark_count'] for info in result.values())
        assert total_count == 3

    def test_mean_completion_rate_computed_correctly(self):
        """Mean completion rate within a category is the average of available rates."""
        complexity_data = [_make_complexity('01_a', 0.3), _make_complexity('01_b', 0.5)]
        quality_data = {
            '01_a': _make_quality('01_a', 0.8),
            '01_b': _make_quality('01_b', 0.6),
        }
        result = compare_by_category(complexity_data, quality_data)
        for info in result.values():
            if set(info['task_ids']) == {'01_a', '01_b'}:
                assert np.isclose(info['mean_completion_rate'], 0.7)
                break


class TestCompareToThreshold:

    def test_empty_complexity_returns_inconclusive(self):
        result = compare_to_threshold([], {}, 0.5)
        assert result['hypothesis_status'] == 'inconclusive'
        assert result['n_total'] == 0
        assert result['fraction_below'] == 0.0

    def test_all_below_threshold_confirmed(self):
        complexity_data = [_make_complexity('01_a', 0.2), _make_complexity('01_b', 0.3)]
        quality_data = {'01_a': _make_quality('01_a', 0.9), '01_b': _make_quality('01_b', 0.8)}
        result = compare_to_threshold(complexity_data, quality_data, 0.5)
        assert result['hypothesis_status'] == 'confirmed'
        assert result['n_below'] == 2
        assert result['n_total'] == 2
        assert np.isclose(result['fraction_below'], 1.0)

    def test_none_below_threshold_rejected(self):
        complexity_data = [_make_complexity('01_a', 0.7), _make_complexity('01_b', 0.8)]
        quality_data = {'01_a': _make_quality('01_a', 0.5), '01_b': _make_quality('01_b', 0.6)}
        result = compare_to_threshold(complexity_data, quality_data, 0.5)
        assert result['hypothesis_status'] == 'rejected'
        assert result['n_below'] == 0
        assert np.isclose(result['fraction_below'], 0.0)

    def test_partial_below(self):
        complexity_data = [_make_complexity('01_a', 0.3), _make_complexity('01_b', 0.7)]
        quality_data = {'01_a': _make_quality('01_a', 0.9), '01_b': _make_quality('01_b', 0.5)}
        result = compare_to_threshold(complexity_data, quality_data, 0.5)
        assert result['hypothesis_status'] == 'partial'
        assert result['n_below'] == 1
        assert np.isclose(result['fraction_below'], 0.5)

    def test_per_benchmark_structure(self):
        complexity_data = [_make_complexity('01_a', 0.4)]
        quality_data = {'01_a': _make_quality('01_a', 0.9)}
        result = compare_to_threshold(complexity_data, quality_data, 0.5)
        per_bench = result['per_benchmark']
        assert isinstance(per_bench, list)
        assert len(per_bench) == 1
        entry = per_bench[0]
        assert 'task_id' in entry
        assert 'score' in entry
        assert 'threshold' in entry
        assert 'below_threshold' in entry
        assert 'has_quality_data' in entry
        assert entry['task_id'] == '01_a'
        assert np.isclose(entry['score'], 0.4)
        assert np.isclose(entry['threshold'], 0.5)
        assert entry['below_threshold'] is True

    def test_result_keys_present(self):
        result = compare_to_threshold([], {}, 0.5)
        expected_keys = {'per_benchmark', 'n_below', 'n_total', 'fraction_below', 'hypothesis_status'}
        assert set(result.keys()) == expected_keys

    def test_deterministic_same_result(self):
        complexity_data = [_make_complexity('01_a', 0.3), _make_complexity('02_b', 0.7)]
        quality_data = {'01_a': _make_quality('01_a', 0.9), '02_b': _make_quality('02_b', 0.5)}
        r1 = compare_to_threshold(complexity_data, quality_data, 0.5)
        r2 = compare_to_threshold(complexity_data, quality_data, 0.5)
        assert r1 == r2

    def test_fraction_below_zero_when_no_benchmarks(self):
        result = compare_to_threshold([], {}, 1.0)
        assert result['fraction_below'] == 0.0

    def test_has_quality_data_flag(self):
        """has_quality_data is False when quality entry is missing."""
        complexity_data = [_make_complexity('01_a', 0.3)]
        quality_data: dict = {}
        result = compare_to_threshold(complexity_data, quality_data, 0.5)
        assert result['per_benchmark'][0]['has_quality_data'] is False

    def test_boundary_score_equals_threshold_not_below(self):
        """Score exactly equal to threshold should not count as below."""
        complexity_data = [_make_complexity('01_a', 0.5)]
        quality_data = {'01_a': _make_quality('01_a', 0.9)}
        result = compare_to_threshold(complexity_data, quality_data, 0.5)
        assert result['per_benchmark'][0]['below_threshold'] is False
        assert result['n_below'] == 0
        assert result['hypothesis_status'] == 'rejected'

    def test_n_total_matches_input_length(self):
        """n_total equals the number of entries in complexity_data."""
        complexity_data = [_make_complexity('01_a', 0.1), _make_complexity('02_b', 0.6), _make_complexity('03_c', 0.9)]
        quality_data = {
            '01_a': _make_quality('01_a', 0.9),
            '02_b': _make_quality('02_b', 0.7),
            '03_c': _make_quality('03_c', 0.5),
        }
        result = compare_to_threshold(complexity_data, quality_data, 0.5)
        assert result['n_total'] == 3
        assert len(result['per_benchmark']) == 3
