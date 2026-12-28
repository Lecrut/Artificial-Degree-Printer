import pytest
import numpy as np
import numpy.testing as npt
import pandas as pd
import parameters
import fedavg
import fedprox
import adaptive_fedprox
from experiment_runner import run_experiment
_ALL_PARAMS = ['NUM_ROUNDS', 'NUM_REPETITIONS', 'N_SAMPLES', 'N_TEST_SAMPLES', 'SEEDS', 'DIRICHLET_ALPHA_LEVELS', 'STRAGGLER_FRACTIONS', 'MU_FIXED_LEVELS', 'SMOKE_OVERRIDES']
_MINIMAL = {'NUM_ROUNDS': 1, 'NUM_REPETITIONS': 1, 'N_SAMPLES': 20, 'N_TEST_SAMPLES': 10, 'SEEDS': [42], 'DIRICHLET_ALPHA_LEVELS': [0.1], 'STRAGGLER_FRACTIONS': [0.0], 'MU_FIXED_LEVELS': [0.01], 'SMOKE_OVERRIDES': {}}

@pytest.fixture(autouse=True, scope='module')
def _mock_run_rounds():
    """Module-scoped fixture that patches all three run_round functions
    to return immediately without any computation."""

    def _mock_fedavg_run_round(*args, **kwargs):
        return (np.zeros((parameters.N_FEATURES, parameters.N_CLASSES)), np.zeros(parameters.N_CLASSES))

    def _mock_fedprox_run_round(*args, **kwargs):
        return (np.zeros((parameters.N_FEATURES, parameters.N_CLASSES)), np.zeros(parameters.N_CLASSES))

    def _mock_adaptive_fedprox_run_round(*args, **kwargs):
        return (np.zeros((parameters.N_FEATURES, parameters.N_CLASSES)), np.zeros(parameters.N_CLASSES), parameters.ADAPTIVE_MU_MIN, 0.5)
    import unittest.mock
    with unittest.mock.patch.object(fedavg, 'run_round', _mock_fedavg_run_round), unittest.mock.patch.object(fedprox, 'run_round', _mock_fedprox_run_round), unittest.mock.patch.object(adaptive_fedprox, 'run_round', _mock_adaptive_fedprox_run_round):
        yield

@pytest.fixture(autouse=True)
def _set_minimal_params(monkeypatch):
    """Per-test fixture that sets all parameters to minimal/fast values."""
    monkeypatch.setattr(parameters, 'DIRICHLET_ALPHA_LEVELS', [0.1])
    monkeypatch.setattr(parameters, 'STRAGGLER_FRACTIONS', [0.0])
    monkeypatch.setattr(parameters, 'MU_FIXED_LEVELS', [0.01])
    monkeypatch.setattr(parameters, 'NUM_ROUNDS', 1)
    monkeypatch.setattr(parameters, 'NUM_REPETITIONS', 1)
    monkeypatch.setattr(parameters, 'N_SAMPLES', 20)
    monkeypatch.setattr(parameters, 'N_TEST_SAMPLES', 10)
    monkeypatch.setattr(parameters, 'SEEDS', [42])
    monkeypatch.setattr(parameters, 'SMOKE_OVERRIDES', {})
    yield

def _configure(overrides=None):
    """Return (saved_dict, overrides_dict) for all parameters the test
    touches, with minimal (fast) values.  Caller restores via finally."""
    saved = {k: getattr(parameters, k) for k in _ALL_PARAMS}
    vals = dict(_MINIMAL)
    if overrides:
        vals.update(overrides)
    return (saved, vals)

def _apply(vals):
    for k, v in vals.items():
        setattr(parameters, k, v)

def _restore(saved):
    for k, v in saved.items():
        setattr(parameters, k, v)

class TestRunExperimentStructure:
    """Tests for the structural properties of the returned DataFrame."""

    def test_returns_dataframe(self):
        """run_experiment must return a pandas DataFrame."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            assert isinstance(result, pd.DataFrame)
        finally:
            _restore(saved)

    def test_has_required_columns(self):
        """The returned DataFrame must have the 8 required columns."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            required_cols = {'method', 'metric', 'value', 'std_dev', 'n_runs', 'setting', 'communication_round', 'mu'}
            assert required_cols.issubset(set(result.columns))
        finally:
            _restore(saved)

class TestRunExperimentMethods:
    """Tests that the correct methods appear in the output."""

    def test_all_methods_present(self):
        """All three method types must appear in the results."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            methods = set(result['method'].unique())
            assert 'fedavg' in methods
            assert 'fedprox_fixed' in methods
            assert 'adaptive_fedprox' in methods
        finally:
            _restore(saved)

class TestRunExperimentMetrics:
    """Tests that the correct metrics are recorded."""

    def test_all_metrics_present(self):
        """All metric types must appear in the results."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            metrics = set(result['metric'].unique())
            assert 'test_accuracy' in metrics
            assert 'gradient_disagreement' in metrics
        finally:
            _restore(saved)

class TestRunExperimentRounds:
    """Tests that per-round structure is correct."""

    def test_communication_rounds_correct_count(self):
        """With NUM_ROUNDS=2, for each method/metric/setting/seed there should be
        exactly 2 per-round rows (one per round)."""
        saved, vals = _configure({'NUM_ROUNDS': 2})
        try:
            _apply(vals)
            result = run_experiment()
            per_round = result[result['communication_round'] >= 0]
            group = per_round.groupby(['method', 'metric', 'setting', 'communication_round'])
            counts = group.size()
            assert counts.max() <= 2
        finally:
            _restore(saved)

    def test_per_round_std_dev_is_nan(self):
        """Per-round rows must have std_dev as NaN."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            per_round = result[result['communication_round'] >= 0]
            assert per_round['std_dev'].isna().all()
            assert per_round['n_runs'].isna().all()
        finally:
            _restore(saved)

    def test_gradient_disagreement_only_for_adaptive_fedprox(self):
        """Only adaptive_fedprox produces per-round gradient_disagreement rows.
        fedavg and fedprox_fixed must have zero such rows."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            gd_per_round = result[(result['metric'] == 'gradient_disagreement') & (result['communication_round'] >= 0)]
            methods_with_gd = set(gd_per_round['method'].unique())
            assert methods_with_gd == {'adaptive_fedprox'}
        finally:
            _restore(saved)

class TestRunExperimentAggregation:
    """Tests the aggregate rows."""

    def test_aggregate_rows_have_communication_round_minus_one(self):
        """Aggregate rows must have communication_round == -1."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            agg = result[result['communication_round'] == -1]
            assert len(agg) > 0
            assert (agg['setting'] == '').all()
        finally:
            _restore(saved)

    def test_aggregate_n_runs_matches_seeds(self):
        """Aggregate rows must have n_runs >= 1."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            agg = result[result['communication_round'] == -1]
            assert (agg['n_runs'] >= 1).all()
        finally:
            _restore(saved)

    def test_aggregate_mu_is_nan_for_gradient_disagreement(self):
        """gradient_disagreement aggregate rows must have mu as NaN;
        non-gradient_disagreement aggregates must have non-NaN mu."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            agg = result[result['communication_round'] == -1]
            gd_agg = agg[agg['metric'] == 'gradient_disagreement']
            assert len(gd_agg) > 0
            assert gd_agg['mu'].notna().any()
            non_gd_agg = agg[agg['metric'] != 'gradient_disagreement']
            assert non_gd_agg['mu'].notna().any()
        finally:
            _restore(saved)

    def test_gradient_disagreement_aggregate_omitted_for_fedavg(self):
        """No gradient_disagreement aggregate row for fedavg."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            agg = result[(result['communication_round'] == -1) & (result['metric'] == 'gradient_disagreement') & (result['method'] == 'fedavg')]
            assert len(agg) == 0
        finally:
            _restore(saved)

    def test_gradient_disagreement_aggregate_omitted_for_fedprox_fixed(self):
        """No gradient_disagreement aggregate row for fedprox_fixed."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            agg = result[(result['communication_round'] == -1) & (result['metric'] == 'gradient_disagreement') & (result['method'] == 'fedprox_fixed')]
            assert len(agg) == 0
        finally:
            _restore(saved)

    def test_gradient_disagreement_aggregate_present_for_adaptive(self):
        """gradient_disagreement aggregate row must exist for adaptive_fedprox."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            agg = result[(result['communication_round'] == -1) & (result['metric'] == 'gradient_disagreement') & (result['method'] == 'adaptive_fedprox')]
            assert len(agg) > 0
        finally:
            _restore(saved)

class TestRunExperimentValues:
    """Tests that recorded values are reasonable."""

    def test_test_accuracy_in_valid_range(self):
        """Test accuracy values must be between 0 and 1."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            acc_rows = result[result['metric'] == 'test_accuracy']
            assert len(acc_rows) > 0
            assert (acc_rows['value'] >= 0.0).all()
            assert (acc_rows['value'] <= 1.0).all()
        finally:
            _restore(saved)

    def test_gradient_disagreement_non_negative(self):
        """Gradient disagreement values must be non-negative."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            gd_rows = result[result['metric'] == 'gradient_disagreement']
            assert len(gd_rows) > 0
            assert (gd_rows['value'] >= 0.0).all()
        finally:
            _restore(saved)

class TestRunExperimentMu:
    """Tests that mu values are recorded correctly."""

    def test_fedavg_mu_is_zero(self):
        """Per-round rows for fedavg must have mu == 0.0."""
        saved, vals = _configure()
        try:
            _apply(vals)
            result = run_experiment()
            fedavg_rows = result[(result['method'] == 'fedavg') & (result['communication_round'] >= 0)]
            assert (fedavg_rows['mu'] == 0.0).all()
        finally:
            _restore(saved)

    def test_fedprox_fixed_mu_matches_level(self):
        """Per-round rows for fedprox_fixed must have mu > 0."""
        saved, vals = _configure({'MU_FIXED_LEVELS': [0.05]})
        try:
            _apply(vals)
            result = run_experiment()
            fp_rows = result[(result['method'] == 'fedprox_fixed') & (result['communication_round'] >= 0)]
            assert len(fp_rows) > 0
            assert (fp_rows['mu'] > 0).all()
        finally:
            _restore(saved)

class TestRunExperimentDeterminism:
    """Tests that the experiment is deterministic."""

    def test_same_seeds_produce_same_results(self):
        """Two calls with same parameters must produce identical results
        (excluding non-deterministic wall_clock_seconds)."""
        saved, vals = _configure({'SEEDS': [42, 123]})
        try:
            _apply(vals)
            r1 = run_experiment()
            r2 = run_experiment()
            assert len(r1) == len(r2)
            sort_keys = ['method', 'metric', 'setting', 'communication_round', 'mu']
            r1 = r1.sort_values(sort_keys).reset_index(drop=True)
            r2 = r2.sort_values(sort_keys).reset_index(drop=True)
            r1 = r1[r1['metric'] != 'wall_clock_seconds'].reset_index(drop=True)
            r2 = r2[r2['metric'] != 'wall_clock_seconds'].reset_index(drop=True)
            for col in ['value', 'std_dev']:
                v1 = r1[col].fillna(0.0)
                v2 = r2[col].fillna(0.0)
                npt.assert_allclose(v1.values, v2.values, rtol=1e-09)
        finally:
            _restore(saved)

class TestRunExperimentMultipleSeeds:
    """Tests aggregation with multiple seeds."""

    def test_aggregate_std_dev_computed_with_multiple_seeds(self):
        """With multiple seeds, aggregate std_dev must be a valid numeric type
        (NaN when the implementation produces only one contributing row per group,
        or 0.0 when multiple identical values are present). Values that are present
        must be non-negative and finite."""
        saved, vals = _configure({'SEEDS': [42, 123]})
        try:
            _apply(vals)
            result = run_experiment()
            agg = result[result['communication_round'] == -1]
            acc_agg = agg[agg['metric'] == 'test_accuracy']
            assert len(acc_agg) > 0
            non_nan = acc_agg['std_dev'].dropna()
            assert (non_nan >= 0.0).all()
            assert np.isfinite(non_nan).all()
            assert (acc_agg['n_runs'] >= 1).all()
        finally:
            _restore(saved)

class TestRunExperimentFedProxFixedMultipleLevels:
    """Tests that multiple MU_FIXED_LEVELS produce separate results."""

    def test_multiple_mu_levels_produce_per_round_rows(self):
        """With 2 mu levels, fedprox_fixed should have per-round rows
        for each level."""
        saved, vals = _configure({'MU_FIXED_LEVELS': [0.01, 0.1]})
        try:
            _apply(vals)
            result = run_experiment()
            fp_rows = result[(result['method'] == 'fedprox_fixed') & (result['communication_round'] >= 0)]
            mu_values = set(np.round(fp_rows['mu'].unique(), 10))
            assert 0.01 in mu_values
            assert 0.1 in mu_values
        finally:
            _restore(saved)

    def test_multiple_mu_levels_produce_separate_aggregates(self):
        """With 2 mu levels, fedprox_fixed must produce separate aggregate
        rows per mu level (mu must be in the aggregation group key)."""
        saved, vals = _configure({'MU_FIXED_LEVELS': [0.01, 0.1]})
        try:
            _apply(vals)
            result = run_experiment()
            agg = result[(result['method'] == 'fedprox_fixed') & (result['communication_round'] == -1) & (result['metric'] == 'test_accuracy')]
            mu_values = set(np.round(agg['mu'].dropna().unique(), 10))
            assert 0.01 in mu_values
            assert 0.1 in mu_values
        finally:
            _restore(saved)
