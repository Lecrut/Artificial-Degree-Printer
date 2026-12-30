import numpy as np
import pytest

from parameters import ENSEMBLE_SIZE, SUBSPACE_FRACTION, ZSCORE_THRESHOLD
from subspace_ensemble import RandomSubspaceEnsemble, generate_random_subspaces


# ---------------------------------------------------------------------------
# generate_random_subspaces
# ---------------------------------------------------------------------------


class TestGenerateRandomSubspaces:
    """Tests for the generate_random_subspaces function."""

    def test_returns_correct_count(self):
        result = generate_random_subspaces(n_channels=10, subsample_size=3, n_subspaces=7, seed=42)
        assert len(result) == 7

    def test_each_subspace_has_correct_size_and_sorted_ints(self):
        result = generate_random_subspaces(n_channels=10, subsample_size=4, n_subspaces=5, seed=0)
        for subspace in result:
            assert isinstance(subspace, tuple)
            assert len(subspace) == 4
            assert all(isinstance(idx, int) for idx in subspace)
            assert list(subspace) == sorted(subspace)

    def test_indices_within_valid_range(self):
        result = generate_random_subspaces(n_channels=8, subsample_size=3, n_subspaces=10, seed=1)
        for subspace in result:
            for idx in subspace:
                assert 0 <= idx < 8

    def test_indices_are_distinct(self):
        result = generate_random_subspaces(n_channels=6, subsample_size=5, n_subspaces=8, seed=99)
        for subspace in result:
            assert len(set(subspace)) == len(subspace)

    def test_deterministic_same_seed(self):
        a = generate_random_subspaces(n_channels=12, subsample_size=5, n_subspaces=6, seed=123)
        b = generate_random_subspaces(n_channels=12, subsample_size=5, n_subspaces=6, seed=123)
        assert a == b

    def test_different_seeds_produce_different_subspaces(self):
        a = generate_random_subspaces(n_channels=20, subsample_size=5, n_subspaces=10, seed=0)
        b = generate_random_subspaces(n_channels=20, subsample_size=5, n_subspaces=10, seed=999)
        assert a != b

    def test_subsample_size_equal_to_n_channels(self):
        result = generate_random_subspaces(n_channels=5, subsample_size=5, n_subspaces=3, seed=7)
        assert len(result) == 3
        for subspace in result:
            assert subspace == (0, 1, 2, 3, 4)

    def test_subsample_size_one(self):
        result = generate_random_subspaces(n_channels=10, subsample_size=1, n_subspaces=5, seed=3)
        assert len(result) == 5
        for subspace in result:
            assert len(subspace) == 1
            assert 0 <= subspace[0] < 10

    def test_zero_n_subspaces_returns_empty(self):
        result = generate_random_subspaces(n_channels=5, subsample_size=2, n_subspaces=0, seed=0)
        assert result == []

    def test_raises_when_subsample_exceeds_n_channels(self):
        with pytest.raises(ValueError):
            generate_random_subspaces(n_channels=3, subsample_size=5, n_subspaces=2, seed=0)

    def test_raises_when_subsample_size_less_than_one(self):
        with pytest.raises(ValueError):
            generate_random_subspaces(n_channels=5, subsample_size=0, n_subspaces=2, seed=0)

    def test_raises_when_n_subspaces_negative(self):
        with pytest.raises(ValueError):
            generate_random_subspaces(n_channels=5, subsample_size=2, n_subspaces=-1, seed=0)


# ---------------------------------------------------------------------------
# RandomSubspaceEnsemble — __init__
# ---------------------------------------------------------------------------


class TestRandomSubspaceEnsembleInit:
    """Tests for RandomSubspaceEnsemble constructor."""

    def test_default_parameters(self):
        ens = RandomSubspaceEnsemble()
        assert ens.subsample_fraction == SUBSPACE_FRACTION
        assert ens.ensemble_size == ENSEMBLE_SIZE
        assert ens.threshold == ZSCORE_THRESHOLD

    def test_custom_parameters(self):
        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=20, threshold=4.0)
        assert ens.subsample_fraction == 0.5
        assert ens.ensemble_size == 20
        assert ens.threshold == 4.0

    def test_raises_on_subsample_fraction_zero(self):
        with pytest.raises(ValueError):
            RandomSubspaceEnsemble(subsample_fraction=0.0)

    def test_raises_on_subsample_fraction_above_one(self):
        with pytest.raises(ValueError):
            RandomSubspaceEnsemble(subsample_fraction=1.5)

    def test_raises_on_subsample_fraction_negative(self):
        with pytest.raises(ValueError):
            RandomSubspaceEnsemble(subsample_fraction=-0.1)

    def test_raises_on_ensemble_size_zero(self):
        with pytest.raises(ValueError):
            RandomSubspaceEnsemble(ensemble_size=0)

    def test_raises_on_ensemble_size_negative(self):
        with pytest.raises(ValueError):
            RandomSubspaceEnsemble(ensemble_size=-5)

    def test_raises_on_threshold_zero(self):
        with pytest.raises(ValueError):
            RandomSubspaceEnsemble(threshold=0.0)

    def test_raises_on_threshold_negative(self):
        with pytest.raises(ValueError):
            RandomSubspaceEnsemble(threshold=-1.0)


# ---------------------------------------------------------------------------
# RandomSubspaceEnsemble — fit
# ---------------------------------------------------------------------------


class TestRandomSubspaceEnsembleFit:
    """Tests for RandomSubspaceEnsemble.fit."""

    def test_fit_stores_learned_statistics(self):
        """After fitting, predict_scores must return finite values for
        training data, confirming that internal statistics were stored."""
        rng = np.random.default_rng(0)
        train_data = rng.normal(size=(100, 6))
        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=5, threshold=3.0)
        ens.fit(train_data)
        scores = ens.predict_scores(train_data)
        assert scores.shape == (100,)
        assert np.all(np.isfinite(scores))

    def test_fit_raises_on_1d_array(self):
        ens = RandomSubspaceEnsemble()
        with pytest.raises(ValueError):
            ens.fit(np.ones(50))

    def test_fit_raises_on_3d_array(self):
        ens = RandomSubspaceEnsemble()
        with pytest.raises(ValueError):
            ens.fit(np.ones((10, 5, 3)))

    def test_fit_raises_on_single_row(self):
        ens = RandomSubspaceEnsemble()
        with pytest.raises(ValueError):
            ens.fit(np.ones((1, 5)))

    def test_fit_accepts_two_rows(self):
        """Two rows is acceptable per docstring (>= 2 rows)."""
        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=3, threshold=3.0)
        train_data = np.random.default_rng(1).normal(size=(2, 4))
        ens.fit(train_data)
        scores = ens.predict_scores(train_data)
        assert scores.shape == (2,)
        assert np.all(np.isfinite(scores))


# ---------------------------------------------------------------------------
# RandomSubspaceEnsemble — predict_scores
# ---------------------------------------------------------------------------


class TestRandomSubspaceEnsemblePredictScores:
    """Tests for RandomSubspaceEnsemble.predict_scores."""

    def test_output_shape_and_type(self):
        rng = np.random.default_rng(42)
        n_timesteps = 80
        n_channels = 6
        train_data = rng.normal(loc=0, scale=1, size=(n_timesteps, n_channels))
        test_data = rng.normal(loc=0, scale=1, size=(n_timesteps, n_channels))

        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=5, threshold=3.0)
        ens.fit(train_data)
        scores = ens.predict_scores(test_data)

        assert isinstance(scores, np.ndarray)
        assert scores.ndim == 1
        assert scores.shape == (n_timesteps,)

    def test_scores_are_non_negative(self):
        rng = np.random.default_rng(7)
        train_data = rng.normal(size=(100, 5))
        test_data = rng.normal(size=(100, 5))

        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=5, threshold=3.0)
        ens.fit(train_data)
        scores = ens.predict_scores(test_data)

        assert np.all(scores >= 0)

    def test_anomalous_timestep_gets_higher_score(self):
        """A clear anomaly injected at a single timestep should produce
        a significantly higher score at that timestep compared to normal data."""
        rng = np.random.default_rng(10)
        n_timesteps = 200
        n_channels = 6
        train_data = rng.normal(loc=0, scale=1, size=(n_timesteps, n_channels))
        test_data = rng.normal(loc=0, scale=1, size=(n_timesteps, n_channels))

        anomaly_timestep = 150
        anomaly_channel = 2
        test_data[anomaly_timestep, anomaly_channel] = 50.0

        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=10, threshold=3.0)
        ens.fit(train_data)
        scores = ens.predict_scores(test_data)

        median_score = np.median(scores)
        assert scores[anomaly_timestep] > 3 * median_score

    def test_scores_all_anomalous_on_pure_anomaly_data(self):
        """If test_data is very different from train_data, all timesteps
        should receive high scores."""
        rng = np.random.default_rng(20)
        n_channels = 5
        train_data = rng.normal(loc=0, scale=0.1, size=(200, n_channels))
        test_data = rng.normal(loc=100, scale=10, size=(100, n_channels))

        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=10, threshold=3.0)
        ens.fit(train_data)
        scores = ens.predict_scores(test_data)

        # Every score should be far above the threshold
        assert np.all(scores > 3.0)

    def test_raises_on_wrong_column_count(self):
        rng = np.random.default_rng(5)
        train_data = rng.normal(size=(100, 6))
        test_data = rng.normal(size=(50, 4))  # wrong number of columns

        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=5, threshold=3.0)
        ens.fit(train_data)
        with pytest.raises(ValueError):
            ens.predict_scores(test_data)


# ---------------------------------------------------------------------------
# RandomSubspaceEnsemble — predict_labels
# ---------------------------------------------------------------------------


class TestRandomSubspaceEnsemblePredictLabels:
    """Tests for RandomSubspaceEnsemble.predict_labels."""

    def test_output_shape_and_values(self):
        rng = np.random.default_rng(55)
        n_timesteps = 100
        n_channels = 5
        train_data = rng.normal(size=(n_timesteps, n_channels))
        test_data = rng.normal(size=(n_timesteps, n_channels))

        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=5, threshold=3.0)
        ens.fit(train_data)
        labels = ens.predict_labels(test_data)

        assert isinstance(labels, np.ndarray)
        assert labels.ndim == 1
        assert labels.shape == (n_timesteps,)
        assert set(np.unique(labels)).issubset({0, 1})

    def test_normal_data_mostly_zero(self):
        """With data drawn from the same distribution as training,
        most labels should be 0."""
        rng = np.random.default_rng(60)
        n_channels = 6
        train_data = rng.normal(loc=0, scale=1, size=(300, n_channels))
        test_data = rng.normal(loc=0, scale=1, size=(300, n_channels))

        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=10, threshold=3.0)
        ens.fit(train_data)
        labels = ens.predict_labels(test_data)

        assert np.mean(labels == 0) > 0.95

    def test_all_below_threshold_returns_all_zeros(self):
        """With very high threshold and normal test data, all labels are 0."""
        rng = np.random.default_rng(65)
        train_data = rng.normal(size=(200, 5))
        test_data = rng.normal(size=(200, 5))

        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=5, threshold=100.0)
        ens.fit(train_data)
        labels = ens.predict_labels(test_data)

        assert np.all(labels == 0)

    def test_injected_anomaly_detected(self):
        """A strong anomaly should produce a label of 1 at the right timestep."""
        rng = np.random.default_rng(70)
        n_timesteps = 200
        n_channels = 5
        train_data = rng.normal(loc=0, scale=1, size=(n_timesteps, n_channels))
        test_data = rng.normal(loc=0, scale=1, size=(n_timesteps, n_channels))

        anomaly_t = 100
        test_data[anomaly_t, :] = 100.0

        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=10, threshold=3.0)
        ens.fit(train_data)
        labels = ens.predict_labels(test_data)

        assert labels[anomaly_t] == 1

    def test_empty_test_data_returns_empty_array(self):
        """Edge case: test_data with zero rows returns an empty array."""
        rng = np.random.default_rng(75)
        train_data = rng.normal(size=(100, 5))
        test_data = np.empty((0, 5))

        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=5, threshold=3.0)
        ens.fit(train_data)
        labels = ens.predict_labels(test_data)

        assert labels.shape == (0,)

    def test_integer_dtype(self):
        """Labels should be integers, not floats."""
        rng = np.random.default_rng(80)
        train_data = rng.normal(size=(100, 4))
        test_data = rng.normal(size=(100, 4))

        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=5, threshold=3.0)
        ens.fit(train_data)
        labels = ens.predict_labels(test_data)

        assert np.issubdtype(labels.dtype, np.integer)

    def test_raises_on_wrong_column_count(self):
        rng = np.random.default_rng(85)
        train_data = rng.normal(size=(100, 6))
        test_data = rng.normal(size=(50, 3))

        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=5, threshold=3.0)
        ens.fit(train_data)
        with pytest.raises(ValueError):
            ens.predict_labels(test_data)


# ---------------------------------------------------------------------------
# Integration: end-to-end with known anomaly
# ---------------------------------------------------------------------------


class TestEndToEnd:
    """End-to-end integration tests with synthetic data."""

    def test_detects_single_channel_anomaly(self):
        """A point anomaly in a single channel should be detected."""
        rng = np.random.default_rng(99)
        n_timesteps = 300
        n_channels = 8
        train_data = rng.normal(loc=0, scale=1, size=(n_timesteps, n_channels))
        test_data = rng.normal(loc=0, scale=1, size=(n_timesteps, n_channels))

        test_data[250, 3] = 30.0

        ens = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=15, threshold=3.0)
        ens.fit(train_data)
        labels = ens.predict_labels(test_data)

        assert labels[250] == 1

    def test_reproduces_with_same_internal_seeding(self):
        """Two fits with identical data should yield identical predictions."""
        rng = np.random.default_rng(101)
        train_data = rng.normal(size=(150, 6))
        test_data = rng.normal(size=(150, 6))
        test_data[75, 0] = 100.0

        ens1 = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=10, threshold=3.0)
        ens1.fit(train_data)
        scores1 = ens1.predict_scores(test_data)

        ens2 = RandomSubspaceEnsemble(subsample_fraction=0.5, ensemble_size=10, threshold=3.0)
        ens2.fit(train_data)
        scores2 = ens2.predict_scores(test_data)

        assert np.allclose(scores1, scores2)
