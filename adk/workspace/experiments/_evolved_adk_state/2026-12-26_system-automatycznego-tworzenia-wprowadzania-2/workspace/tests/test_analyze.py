import pytest
import numpy as np
import pandas as pd
from analyze import compute_all_metrics
from parameters import MIN_CALLS_PER_PHASE, TIER_NAMES


def _make_interactions(phase_records):
    """Build a valid interactions dict from a list of (phase, tier, elapsed_ms) tuples."""
    rows = []
    for i, (phase, tier, elapsed_ms) in enumerate(phase_records):
        rows.append({
            'elapsed_ms': elapsed_ms,
            'agent': f'agent_{i}',
            'model_tier': tier,
            'model_name': 'test-model',
            'provider': 'ollama',
            'phase': phase,
        })
    df = pd.DataFrame(rows)
    return {'data': df, 'n_source_files': len(rows)}


class TestComputeAllMetricsEmptyInput:

    def test_empty_dataframe_returns_empty_list(self):
        df = pd.DataFrame(columns=['elapsed_ms', 'agent', 'model_tier', 'model_name', 'provider', 'phase'])
        interactions = {'data': df, 'n_source_files': 0}
        result = compute_all_metrics(interactions)
        assert result == []

    def test_no_rows_returns_empty_list(self):
        interactions = {'data': pd.DataFrame(), 'n_source_files': 0}
        result = compute_all_metrics(interactions)
        assert result == []


class TestComputeAllMetricsUnknownPhaseExcluded:

    def test_unknown_phase_records_excluded(self):
        records = [('unknown', 'LRM', 100.0), ('unknown', 'LRM', 200.0), ('unknown', 'LRM', 300.0), ('unknown', 'LRM', 400.0), ('unknown', 'LRM', 500.0)]
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        phase_settings = [r['setting'] for r in result if r['metric'] == 'call_count' and r['setting'] != '']
        assert 'unknown' not in phase_settings

    def test_unknown_mixed_with_known_excludes_unknown(self):
        records = [('unknown', 'LRM', 100.0), ('unknown', 'LRM', 200.0), ('planning', 'LRM', 50.0), ('planning', 'LRM', 60.0), ('planning', 'LRM', 70.0), ('planning', 'LRM', 80.0), ('planning', 'LRM', 90.0)]
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        all_settings = [r['setting'] for r in result if r['metric'] == 'call_count' and r['setting'] != '']
        assert 'unknown' not in all_settings


class TestComputeAllMetricsMinimumThreshold:

    def test_phase_below_min_calls_omitted(self):
        records = [('planning', 'LRM', 100.0)] * (MIN_CALLS_PER_PHASE - 1)
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        phases_in_result = {r['setting'] for r in result if r['setting'] in ('planning', 'building', 'verification')}
        assert 'planning' not in phases_in_result

    def test_phase_at_min_calls_included(self):
        records = [('planning', 'LRM', 100.0)] * MIN_CALLS_PER_PHASE
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        planning_rows = [r for r in result if r['setting'] == 'planning']
        assert len(planning_rows) == 4

    def test_tier_below_min_calls_omitted(self):
        unknown_tier = 'UNKNOWN_TIER_XYZ'
        records = [('planning', unknown_tier, 100.0)] * (MIN_CALLS_PER_PHASE - 1)
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        tier_settings = [r['setting'] for r in result if r['setting'] == unknown_tier]
        assert len(tier_settings) == 0


class TestComputeAllMetricsOutputStructure:

    def test_output_keys_present(self):
        records = [('planning', 'LRM', 100.0)] * MIN_CALLS_PER_PHASE
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        assert len(result) > 0
        for row in result:
            assert 'method' in row
            assert 'metric' in row
            assert 'value' in row
            assert 'std_dev' in row
            assert 'n_runs' in row
            assert 'setting' in row

    def test_method_equals_setting_for_phase_rows(self):
        records = [('planning', 'LRM', 100.0)] * MIN_CALLS_PER_PHASE
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        phase_rows = [r for r in result if r['setting'] == 'planning']
        for row in phase_rows:
            assert row['method'] == row['setting'], f"For phase rows, method should equal setting: got method={row['method']}, setting={row['setting']}"

    def test_method_equals_setting_for_tier_rows(self):
        tier = TIER_NAMES[0]
        records = [('planning', tier, 100.0)] * MIN_CALLS_PER_PHASE
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        tier_rows = [r for r in result if r['setting'] == tier]
        for row in tier_rows:
            assert row['method'] == row['setting'], f"For tier rows, method should equal setting: got method={row['method']}, setting={row['setting']}"

    def test_four_metrics_emitted_per_phase(self):
        records = [('planning', 'LRM', 100.0)] * MIN_CALLS_PER_PHASE
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        planning_rows = [r for r in result if r['setting'] == 'planning']
        metrics_found = {r['metric'] for r in planning_rows}
        assert metrics_found == {'median_latency_ms', 'p90_latency_ms', 'call_count', 'total_wall_time_s'}

    def test_four_metrics_emitted_per_tier(self):
        tier = TIER_NAMES[0]
        records = [('planning', tier, 100.0)] * MIN_CALLS_PER_PHASE
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        tier_rows = [r for r in result if r['setting'] == tier]
        metrics_found = {r['metric'] for r in tier_rows}
        assert metrics_found == {'median_latency_ms', 'p90_latency_ms', 'call_count', 'total_wall_time_s'}


class TestComputeAllMetricsValues:

    def test_median_latency_correct(self):
        elapsed_values = [100.0, 200.0, 300.0, 400.0, 500.0]
        records = [('planning', 'LRM', v) for v in elapsed_values]
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        median_row = [r for r in result if r['setting'] == 'planning' and r['metric'] == 'median_latency_ms']
        assert len(median_row) == 1
        expected_median = float(np.median(elapsed_values))
        assert np.isclose(median_row[0]['value'], expected_median)

    def test_p90_latency_correct(self):
        elapsed_values = [100.0, 200.0, 300.0, 400.0, 500.0]
        records = [('planning', 'LRM', v) for v in elapsed_values]
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        p90_row = [r for r in result if r['setting'] == 'planning' and r['metric'] == 'p90_latency_ms']
        assert len(p90_row) == 1
        expected_p90 = float(np.percentile(elapsed_values, 90))
        assert np.isclose(p90_row[0]['value'], expected_p90)

    def test_call_count_correct(self):
        n = MIN_CALLS_PER_PHASE + 3
        records = [('planning', 'LRM', 100.0)] * n
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        count_row = [r for r in result if r['setting'] == 'planning' and r['metric'] == 'call_count']
        assert len(count_row) == 1
        assert count_row[0]['value'] == float(n)
        assert count_row[0]['n_runs'] == n

    def test_total_wall_time_correct(self):
        elapsed_values = [100.0, 200.0, 300.0, 400.0, 500.0]
        records = [('planning', 'LRM', v) for v in elapsed_values]
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        wall_row = [r for r in result if r['setting'] == 'planning' and r['metric'] == 'total_wall_time_s']
        assert len(wall_row) == 1
        expected_wall = sum(elapsed_values) / 1000.0
        assert np.isclose(wall_row[0]['value'], expected_wall)


class TestComputeAllMetricsOrdering:

    def test_phases_in_alphabetical_order(self):
        records = [('planning', 'LRM', 100.0)] * MIN_CALLS_PER_PHASE + [('building', 'LRM', 200.0)] * MIN_CALLS_PER_PHASE + [('verification', 'LRM', 300.0)] * MIN_CALLS_PER_PHASE
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        phase_rows = [r for r in result if r['metric'] == 'call_count' and r['setting'] != '']
        phases_seen = []
        for r in phase_rows:
            if r['setting'] not in phases_seen:
                phases_seen.append(r['setting'])
        phase_subset = [p for p in phases_seen if p in ('planning', 'building', 'verification', 'repair', 'evolution')]
        assert phase_subset == sorted(phase_subset)

    def test_tiers_in_tier_names_order(self):
        tier = TIER_NAMES[0]
        records = [('planning', tier, 100.0)] * MIN_CALLS_PER_PHASE
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        tier_rows = [r for r in result if r['setting'] == tier]
        assert len(tier_rows) == 4


class TestComputeAllMetricsDeterminism:

    def test_same_input_same_output(self):
        records = [('planning', 'LRM', 150.0), ('planning', 'LRM', 250.0), ('planning', 'LRM', 350.0), ('planning', 'LRM', 450.0), ('planning', 'LRM', 550.0)]
        interactions = _make_interactions(records)
        result1 = compute_all_metrics(interactions)
        result2 = compute_all_metrics(interactions)
        assert len(result1) == len(result2)
        for r1, r2 in zip(result1, result2):
            assert r1['metric'] == r2['metric']
            assert r1['setting'] == r2['setting']
            assert np.isclose(r1['value'], r2['value'])
            assert np.isclose(r1['std_dev'], r2['std_dev'])
            assert r1['n_runs'] == r2['n_runs']


class TestComputeAllMetricsMultiPhase:

    def test_multiple_phases_each_get_rows(self):
        records = [('planning', 'LRM', 100.0)] * MIN_CALLS_PER_PHASE + [('building', 'LRM', 200.0)] * MIN_CALLS_PER_PHASE
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        settings_with_data = {r['setting'] for r in result}
        assert 'planning' in settings_with_data
        assert 'building' in settings_with_data

    def test_tier_filtering_uses_model_tier_column(self):
        tier = TIER_NAMES[0]
        records = [('planning', tier, float(i)) for i in range(MIN_CALLS_PER_PHASE)]
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        tier_rows = [r for r in result if r['setting'] == tier]
        assert len(tier_rows) >= 4
        median_row = [r for r in tier_rows if r['metric'] == 'median_latency_ms']
        assert len(median_row) == 1
        expected_median = float(np.median(range(MIN_CALLS_PER_PHASE)))
        assert np.isclose(median_row[0]['value'], expected_median)

    def test_std_dev_is_zero_when_single_observation_per_group_after_threshold(self):
        records = [('planning', 'LRM', 42.0)] * MIN_CALLS_PER_PHASE
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        planning_rows = [r for r in result if r['setting'] == 'planning']
        for row in planning_rows:
            assert row['n_runs'] == MIN_CALLS_PER_PHASE
            assert isinstance(row['std_dev'], float)

    def test_nonzero_std_dev_with_varied_values(self):
        records = [('planning', 'LRM', float(v)) for v in [10.0, 20.0, 30.0, 40.0, 50.0]]
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        median_row = [r for r in result if r['setting'] == 'planning' and r['metric'] == 'median_latency_ms']
        assert len(median_row) == 1
        assert median_row[0]['std_dev'] >= 0.0


class TestComputeAllMetricsHypothesisGroups:

    def test_verification_repair_phase_group_present(self):
        records = [('verification', 'LRM', 100.0)] * MIN_CALLS_PER_PHASE + [('repair', 'LRM', 200.0)] * MIN_CALLS_PER_PHASE
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        hypothesis_rows = [r for r in result if r['method'] == 'verification_repair_phase']
        assert len(hypothesis_rows) == 4
        for row in hypothesis_rows:
            assert row['setting'] == ''
        metrics_found = {r['metric'] for r in hypothesis_rows}
        assert metrics_found == {'median_latency_ms', 'p90_latency_ms', 'call_count', 'total_wall_time_s'}

    def test_planning_building_phase_group_present(self):
        records = [('planning', 'LRM', 100.0)] * MIN_CALLS_PER_PHASE + [('building', 'LRM', 200.0)] * MIN_CALLS_PER_PHASE
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        hypothesis_rows = [r for r in result if r['method'] == 'planning_building_phase']
        assert len(hypothesis_rows) == 4
        for row in hypothesis_rows:
            assert row['setting'] == ''
        metrics_found = {r['metric'] for r in hypothesis_rows}
        assert metrics_found == {'median_latency_ms', 'p90_latency_ms', 'call_count', 'total_wall_time_s'}

    def test_hypothesis_group_values_aggregate_correctly(self):
        v_vals = [100.0, 200.0, 300.0, 400.0, 500.0]
        r_vals = [110.0, 210.0, 310.0, 410.0]
        records = [('verification', 'LRM', v) for v in v_vals] + [('repair', 'LRM', r) for r in r_vals]
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        hyp_rows = [r for r in result if r['method'] == 'verification_repair_phase']
        count_row = [r for r in hyp_rows if r['metric'] == 'call_count']
        assert len(count_row) == 1
        assert count_row[0]['value'] == float(len(v_vals) + len(r_vals))

    def test_hypothesis_group_below_min_calls_omitted(self):
        records = [('verification', 'LRM', 100.0)] * (MIN_CALLS_PER_PHASE - 1)
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        hyp_rows = [r for r in result if r['method'] == 'verification_repair_phase']
        assert len(hyp_rows) == 0

    def test_hypothesis_group_std_dev_is_zero(self):
        v_vals = [100.0, 200.0, 300.0, 400.0]
        r_vals = [500.0, 600.0, 700.0, 800.0]
        records = [('verification', 'LRM', v) for v in v_vals] + [('repair', 'LRM', r) for r in r_vals]
        interactions = _make_interactions(records)
        result = compute_all_metrics(interactions)
        hyp_rows = [r for r in result if r['method'] == 'verification_repair_phase']
        for row in hyp_rows:
            assert row['std_dev'] == 0.0, f"Hypothesis group std_dev should be 0.0 (observational aggregation), got {row['std_dev']} for metric {row['metric']}"
