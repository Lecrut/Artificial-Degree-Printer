import numpy as np
import pandas as pd
import pytest
from evaluate import aggregate_results, compute_metrics


class TestComputeMetrics:

    def test_returns_dict_with_required_keys(self):
        results = {'round_accuracies': [0.5, 0.7, 0.8], 'loss': [1.0, 0.5, 0.3]}
        metrics = compute_metrics(results)
        assert isinstance(metrics, dict)
        for key in ('test_accuracy', 'final_accuracy', 'mean_accuracy', 'final_loss'):
            assert key in metrics, f'Missing key: {key}'

    def test_test_accuracy_preserves_all_round_values(self):
        accs = [0.5, 0.6, 0.7, 0.8, 0.85]
        results = {'round_accuracies': accs, 'loss': [1.0] * len(accs)}
        metrics = compute_metrics(results)
        assert len(metrics['test_accuracy']) == len(accs)
        for expected, actual in zip(accs, metrics['test_accuracy']):
            assert abs(expected - actual) < 1e-12

    def test_final_accuracy_is_last_round_value(self):
        accs = [0.4, 0.55, 0.65, 0.72, 0.78]
        results = {'round_accuracies': accs, 'loss': [1.0] * len(accs)}
        metrics = compute_metrics(results)
        assert abs(metrics['final_accuracy'] - accs[-1]) < 1e-12

    def test_mean_accuracy_is_arithmetic_mean(self):
        accs = [0.4, 0.6, 0.8]
        results = {'round_accuracies': accs, 'loss': [1.0] * len(accs)}
        metrics = compute_metrics(results)
        expected_mean = sum(accs) / len(accs)
        assert abs(metrics['mean_accuracy'] - expected_mean) < 1e-12

    def test_final_loss_matches_last_loss_value(self):
        losses = [1.2, 0.8, 0.5, 0.3]
        accs = [0.4, 0.5, 0.7, 0.8]
        results = {'round_accuracies': accs, 'loss': losses}
        metrics = compute_metrics(results)
        assert abs(metrics['final_loss'] - losses[-1]) < 1e-12

    def test_fallback_to_accuracy_key_when_round_accuracies_missing(self):
        accs = [0.3, 0.5, 0.7]
        results = {'accuracy': accs, 'loss': [1.0, 0.6, 0.4]}
        metrics = compute_metrics(results)
        assert len(metrics['test_accuracy']) == len(accs)
        for expected, actual in zip(accs, metrics['test_accuracy']):
            assert abs(expected - actual) < 1e-12

    def test_round_accuracies_takes_precedence_over_accuracy(self):
        primary = [0.5, 0.6, 0.7]
        fallback = [0.1, 0.2, 0.3]
        results = {'round_accuracies': primary, 'accuracy': fallback, 'loss': [1.0, 0.5, 0.3]}
        metrics = compute_metrics(results)
        for expected, actual in zip(primary, metrics['test_accuracy']):
            assert abs(expected - actual) < 1e-12

    def test_missing_loss_returns_zero_final_loss(self):
        results = {'round_accuracies': [0.5, 0.7], 'loss': []}
        metrics = compute_metrics(results)
        assert metrics['final_loss'] == 0.0

    def test_missing_loss_key_entirely_returns_zero(self):
        results = {'round_accuracies': [0.5, 0.7]}
        metrics = compute_metrics(results)
        assert metrics['final_loss'] == 0.0

    def test_both_accuracy_keys_missing_gives_empty_list_and_zeros(self):
        results = {'loss': [1.0, 0.5, 0.3]}
        metrics = compute_metrics(results)
        assert metrics['test_accuracy'] == []
        assert metrics['final_accuracy'] == 0.0
        assert metrics['mean_accuracy'] == 0.0

    def test_empty_accuracy_list_gives_zeros(self):
        results = {'round_accuracies': [], 'loss': [1.0]}
        metrics = compute_metrics(results)
        assert metrics['test_accuracy'] == []
        assert metrics['final_accuracy'] == 0.0
        assert metrics['mean_accuracy'] == 0.0

    def test_single_round_accuracy(self):
        results = {'round_accuracies': [0.75], 'loss': [0.5]}
        metrics = compute_metrics(results)
        assert metrics['final_accuracy'] == 0.75
        assert abs(metrics['mean_accuracy'] - 0.75) < 1e-12

    def test_learners_accuracy_increases_over_rounds(self):
        accs = [0.4, 0.5, 0.6, 0.7, 0.8, 0.85]
        results = {'round_accuracies': accs, 'loss': [1.0, 0.8, 0.6, 0.5, 0.4, 0.3]}
        metrics = compute_metrics(results)
        assert metrics['final_accuracy'] > metrics['test_accuracy'][0]
        assert metrics['mean_accuracy'] == pytest.approx(sum(accs) / len(accs), abs=1e-12)

    def test_scalar_types_are_float(self):
        results = {'round_accuracies': [0.5, 0.7], 'loss': [1.0, 0.5]}
        metrics = compute_metrics(results)
        assert isinstance(metrics['final_accuracy'], float)
        assert isinstance(metrics['mean_accuracy'], float)
        assert isinstance(metrics['final_loss'], float)

    def test_test_accuracy_is_list(self):
        results = {'round_accuracies': [0.5, 0.6, 0.7], 'loss': [1.0, 0.5, 0.3]}
        metrics = compute_metrics(results)
        assert isinstance(metrics['test_accuracy'], list)

    def test_final_loss_with_per_round_arrays_averages_last_round(self):
        loss = [[0.1, 0.9], [0.3, 0.7], [0.5, 0.5], [0.3, 0.3]]
        accs = [0.4, 0.5, 0.7, 0.8]
        results = {'round_accuracies': accs, 'loss': loss}
        metrics = compute_metrics(results)
        expected = np.mean(loss[-1])
        assert abs(metrics['final_loss'] - expected) < 1e-12

    def test_empty_round_accuracies_does_not_fall_through_to_accuracy(self):
        accs = [0.3, 0.5, 0.7]
        results = {'round_accuracies': [], 'accuracy': accs, 'loss': [1.0, 0.5, 0.3]}
        metrics = compute_metrics(results)
        assert metrics['test_accuracy'] == []
        assert metrics['final_accuracy'] == 0.0
        assert abs(metrics['mean_accuracy'] - 0.0) < 1e-12


class TestAggregateResults:

    @staticmethod
    def _make_run_dict(final_acc, method, alpha, straggler_rate):
        return {
            'test_accuracy': [final_acc],
            'final_accuracy': final_acc,
            'mean_accuracy': final_acc,
            'final_loss': 1.0 - final_acc,
            '_method': method,
            '_alpha': alpha,
            '_straggler_rate': straggler_rate,
        }

    def test_returns_dataframe_with_exact_columns(self):
        all_results = [self._make_run_dict(0.8, 'fedavg', 0.1, 0.0)]
        df = aggregate_results(all_results)
        assert isinstance(df, pd.DataFrame)
        expected_cols = {'method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'}
        assert set(df.columns) == expected_cols

    def test_empty_input_returns_empty_df_with_columns(self):
        df = aggregate_results([])
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 0
        expected_cols = {'method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'}
        assert set(df.columns) == expected_cols

    def test_metric_column_has_exactly_three_unique_values(self):
        all_results = [self._make_run_dict(0.8, 'fedavg', 0.1, 0.0)]
        df = aggregate_results(all_results)
        expected_metrics = {'test_accuracy_variance', 'final_test_accuracy_mean', 'final_test_accuracy_std'}
        assert set(df['metric'].unique()) == expected_metrics

    def test_n_runs_matches_number_of_runs(self):
        alpha = float(0.1)
        straggler = float(0.0)
        all_results = [
            self._make_run_dict(0.7, 'fedavg', alpha, straggler),
            self._make_run_dict(0.8, 'fedavg', alpha, straggler),
            self._make_run_dict(0.9, 'fedavg', alpha, straggler),
        ]
        df = aggregate_results(all_results)
        agg_rows = df[df['setting'] == '']
        assert len(agg_rows) > 0
        assert all(agg_rows['n_runs'] == 3)
        setting_rows = df[df['setting'] != '']
        assert len(setting_rows) > 0
        assert (setting_rows['n_runs'] == 3).all()
        assert (setting_rows['n_runs'] <= 3).all()

    def test_mean_value_correct_for_single_setting(self):
        alpha = float(0.1)
        straggler = float(0.0)
        accs = [0.6, 0.7, 0.8]
        all_results = [self._make_run_dict(a, 'fedavg', alpha, straggler) for a in accs]
        df = aggregate_results(all_results)
        mean_rows = df[(df['metric'] == 'final_test_accuracy_mean') & (df['setting'] == '')]
        assert len(mean_rows) == 1
        expected_mean = sum(accs) / len(accs)
        assert abs(mean_rows.iloc[0]['value'] - expected_mean) < 1e-10

    def test_std_value_correct_for_single_setting(self):
        alpha = float(0.1)
        straggler = float(0.0)
        accs = [0.6, 0.7, 0.8]
        all_results = [self._make_run_dict(a, 'fedavg', alpha, straggler) for a in accs]
        df = aggregate_results(all_results)
        std_rows = df[(df['metric'] == 'final_test_accuracy_std') & (df['setting'] == '')]
        assert len(std_rows) == 1
        expected_std = float(np.std(accs))
        assert abs(std_rows.iloc[0]['value'] - expected_std) < 1e-10

    def test_variance_metric_value_correct(self):
        alpha = float(0.1)
        straggler = float(0.0)
        accs = [0.6, 0.7, 0.8]
        all_results = [self._make_run_dict(a, 'fedavg', alpha, straggler) for a in accs]
        df = aggregate_results(all_results)
        var_rows = df[(df['metric'] == 'test_accuracy_variance') & (df['setting'] == '')]
        assert len(var_rows) == 1
        expected_var = float(np.var(accs))
        assert abs(var_rows.iloc[0]['value'] - expected_var) < 1e-10

    def test_multiple_methods_produce_distinct_rows(self):
        all_results = [
            self._make_run_dict(0.7, 'fedavg', 0.1, 0.0),
            self._make_run_dict(0.8, 'fedprox', 0.1, 0.0),
        ]
        df = aggregate_results(all_results)
        assert set(df['method'].unique()) == {'fedavg', 'fedprox'}

    def test_multiple_settings_create_setting_specific_rows(self):
        all_results = [
            self._make_run_dict(0.7, 'fedavg', 0.1, 0.0),
            self._make_run_dict(0.8, 'fedavg', 0.5, 0.2),
        ]
        df = aggregate_results(all_results)
        settings = set(df['setting'].unique())
        assert 'alpha=0.1;straggler_rate=0.0' in settings
        assert 'alpha=0.5;straggler_rate=0.2' in settings

    def test_aggregate_row_has_empty_setting(self):
        all_results = [
            self._make_run_dict(0.7, 'fedavg', 0.1, 0.0),
            self._make_run_dict(0.8, 'fedavg', 0.5, 0.2),
        ]
        df = aggregate_results(all_results)
        assert '' in set(df['setting'].unique())

    def test_aggregate_row_pools_all_runs_for_method(self):
        accs = [0.6, 0.7, 0.8, 0.9]
        all_results = [
            self._make_run_dict(accs[0], 'fedavg', 0.1, 0.0),
            self._make_run_dict(accs[1], 'fedavg', 0.1, 0.0),
            self._make_run_dict(accs[2], 'fedavg', 0.5, 0.2),
            self._make_run_dict(accs[3], 'fedavg', 0.5, 0.2),
        ]
        df = aggregate_results(all_results)
        agg_rows = df[(df['setting'] == '') & (df['method'] == 'fedavg') & (df['metric'] == 'final_test_accuracy_mean')]
        assert len(agg_rows) == 1
        expected_mean = sum(accs) / len(accs)
        assert abs(agg_rows.iloc[0]['value'] - expected_mean) < 1e-10
        assert agg_rows.iloc[0]['n_runs'] == len(accs)

    def test_setting_format_is_semicolon_delimited(self):
        all_results = [self._make_run_dict(0.8, 'fedavg', 0.1, 0.0)]
        df = aggregate_results(all_results)
        non_empty = df[df['setting'] != '']
        for s in non_empty['setting']:
            parts = s.split(';')
            assert len(parts) == 2
            for part in parts:
                assert '=' in part

    def test_dataframe_is_sorted_by_method_metric_setting(self):
        all_results = [
            self._make_run_dict(0.7, 'fedavg', 0.1, 0.0),
            self._make_run_dict(0.8, 'fedprox', 0.1, 0.0),
        ]
        df = aggregate_results(all_results)
        sort_keys = list(zip(df['method'], df['metric'], df['setting']))
        assert sort_keys == sorted(sort_keys)

    def test_value_column_is_numeric(self):
        all_results = [self._make_run_dict(0.8, 'fedavg', 0.1, 0.0)]
        df = aggregate_results(all_results)
        assert pd.api.types.is_numeric_dtype(df['value'])
        assert pd.api.types.is_numeric_dtype(df['std_dev'])
        assert pd.api.types.is_integer_dtype(df['n_runs'])

    def test_fedprox_outperforms_fedavg_on_easy_data(self):
        fedavg_accs = [0.6, 0.62, 0.58]
        fedprox_accs = [0.75, 0.78, 0.76]
        all_results = [
            self._make_run_dict(a, 'fedavg', 0.1, 0.0) for a in fedavg_accs
        ] + [
            self._make_run_dict(a, 'fedprox', 0.1, 0.0) for a in fedprox_accs
        ]
        df = aggregate_results(all_results)
        mean_rows = df[df['metric'] == 'final_test_accuracy_mean']
        fedavg_mean = mean_rows[mean_rows['method'] == 'fedavg']['value'].mean()
        fedprox_mean = mean_rows[mean_rows['method'] == 'fedprox']['value'].mean()
        assert fedprox_mean > fedavg_mean

    def test_mean_accuracy_value_is_nonzero(self):
        accs = [0.5, 0.6, 0.7, 0.8]
        all_results = [self._make_run_dict(a, 'fedavg', 0.1, 0.0) for a in accs]
        df = aggregate_results(all_results)
        mean_rows = df[df['metric'] == 'final_test_accuracy_mean']
        assert (mean_rows['value'] > 0).all()
        assert not np.allclose(mean_rows['value'], 0.0)

    def test_aggregate_n_runs_equals_sum_of_per_setting_n_runs(self):
        all_results = [
            self._make_run_dict(0.6, 'fedavg', 0.1, 0.0),
            self._make_run_dict(0.7, 'fedavg', 0.1, 0.0),
            self._make_run_dict(0.8, 'fedavg', 0.5, 0.2),
            self._make_run_dict(0.9, 'fedavg', 0.5, 0.2),
            self._make_run_dict(0.85, 'fedavg', 0.5, 0.2),
        ]
        df = aggregate_results(all_results)
        for metric in ['final_test_accuracy_mean', 'final_test_accuracy_std', 'test_accuracy_variance']:
            metric_rows = df[df['metric'] == metric]
            agg_row = metric_rows[metric_rows['setting'] == '']
            setting_rows = metric_rows[metric_rows['setting'] != '']
            assert len(agg_row) == 1
            assert agg_row.iloc[0]['n_runs'] == setting_rows['n_runs'].sum()

    def test_std_dev_in_aggregate_row_differs_from_per_setting_rows(self):
        all_results = [
            self._make_run_dict(0.6, 'fedavg', 0.1, 0.0),
            self._make_run_dict(0.9, 'fedavg', 0.1, 0.0),
            self._make_run_dict(0.3, 'fedavg', 0.5, 0.2),
            self._make_run_dict(0.4, 'fedavg', 0.5, 0.2),
        ]
        df = aggregate_results(all_results)
        mean_rows = df[df['metric'] == 'final_test_accuracy_mean']
        agg_row = mean_rows[mean_rows['setting'] == '']
        setting_rows = mean_rows[mean_rows['setting'] != '']
        assert len(agg_row) == 1
        agg_std = agg_row.iloc[0]['std_dev']
        assert agg_std > 0
        assert agg_std > setting_rows['std_dev'].max()
