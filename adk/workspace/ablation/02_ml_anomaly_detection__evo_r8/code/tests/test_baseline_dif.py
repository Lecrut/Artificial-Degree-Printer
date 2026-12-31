import pytest
import numpy as np
import torch
from baseline_dif import DeepIsolationForest
from parameters import N_RANDOM_NETS, N_ITREES, SUBSAMPLE_SIZE, DEVIATION_WEIGHT


class TestDeepIsolationForestInit:
    """Tests for DeepIsolationForest.__init__."""

    def test_stores_all_parameters(self):
        model = DeepIsolationForest(
            n_nets=3,
            n_itrees=50,
            subsample_size=100,
            deviation_weight=0.5,
            random_state=7,
        )
        assert model.n_nets == 3
        assert model.n_itrees == 50
        assert model.subsample_size == 100
        assert model.deviation_weight == 0.5

    def test_default_parameters_from_constants(self):
        model = DeepIsolationForest()
        assert model.n_nets == N_RANDOM_NETS
        assert model.n_itrees == N_ITREES
        assert model.subsample_size == SUBSAMPLE_SIZE
        assert model.deviation_weight == DEVIATION_WEIGHT

    def test_initially_not_fitted(self):
        model = DeepIsolationForest(random_state=0)
        assert model.is_fitted is False


class TestDeepIsolationForestFit:
    """Tests for DeepIsolationForest.fit."""

    def test_fit_sets_is_fitted_to_true(self):
        model = DeepIsolationForest(n_nets=2, n_itrees=10, subsample_size=20, random_state=0)
        data = np.random.default_rng(0).normal(size=(50, 5))
        model.fit(data)
        assert model.is_fitted is True

    def test_refit_resets_state(self):
        model = DeepIsolationForest(n_nets=2, n_itrees=10, subsample_size=20, random_state=0)
        data1 = np.random.default_rng(0).normal(size=(50, 5))
        data2 = np.random.default_rng(1).normal(size=(40, 5))
        model.fit(data1)
        model.fit(data2)
        assert model.is_fitted is True
        # Scoring with data from either set should work after re-fit
        scores = model.score(data2)
        assert isinstance(scores, list)
        assert len(scores) == 40

    def test_fit_returns_none(self):
        model = DeepIsolationForest(n_nets=1, n_itrees=5, subsample_size=10, random_state=0)
        data = np.random.default_rng(0).normal(size=(30, 5))
        result = model.fit(data)
        assert result is None


class TestDeepIsolationForestScore:
    """Tests for DeepIsolationForest.score."""

    def test_raises_runtime_error_before_fit(self):
        model = DeepIsolationForest(random_state=0)
        data = np.random.default_rng(0).normal(size=(10, 5))
        with pytest.raises(RuntimeError):
            model.score(data)

    def test_returns_list_of_correct_length(self):
        model = DeepIsolationForest(n_nets=2, n_itrees=10, subsample_size=20, random_state=0)
        train = np.random.default_rng(0).normal(size=(50, 5))
        model.fit(train)
        test = np.random.default_rng(1).normal(size=(25, 5))
        scores = model.score(test)
        assert isinstance(scores, list)
        assert len(scores) == 25

    def test_scores_are_floats(self):
        model = DeepIsolationForest(n_nets=2, n_itrees=10, subsample_size=20, random_state=0)
        train = np.random.default_rng(0).normal(size=(50, 5))
        model.fit(train)
        test = np.random.default_rng(1).normal(size=(20, 5))
        scores = model.score(test)
        for s in scores:
            assert isinstance(s, float)

    def test_scores_in_open_interval_zero_one(self):
        model = DeepIsolationForest(n_nets=2, n_itrees=10, subsample_size=20, random_state=0)
        train = np.random.default_rng(0).normal(size=(50, 5))
        model.fit(train)
        test = np.random.default_rng(1).normal(size=(30, 5))
        scores = model.score(test)
        for s in scores:
            assert 0.0 < s < 1.0

    def test_empty_test_data_returns_empty_list(self):
        model = DeepIsolationForest(n_nets=1, n_itrees=5, subsample_size=10, random_state=0)
        train = np.random.default_rng(0).normal(size=(50, 5))
        model.fit(train)
        empty = np.empty((0, 5))
        scores = model.score(empty)
        assert scores == []


class TestDeepIsolationForestReproducibility:
    """Tests for deterministic reproducibility."""

    def test_same_random_state_produces_identical_scores(self):
        rng = np.random.default_rng(0)
        train = rng.normal(size=(60, 5))
        test_data = np.random.default_rng(1).normal(size=(20, 5))

        model_a = DeepIsolationForest(n_nets=2, n_itrees=10, subsample_size=30, random_state=42)
        model_a.fit(train)
        scores_a = model_a.score(test_data)

        model_b = DeepIsolationForest(n_nets=2, n_itrees=10, subsample_size=30, random_state=42)
        model_b.fit(train)
        scores_b = model_b.score(test_data)

        assert len(scores_a) == len(scores_b)
        for sa, sb in zip(scores_a, scores_b):
            assert sa == pytest.approx(sb, abs=1e-10)

    def test_different_random_state_produces_different_scores(self):
        rng = np.random.default_rng(0)
        train = rng.normal(size=(60, 5))
        test_data = np.random.default_rng(1).normal(size=(15, 5))

        model_a = DeepIsolationForest(n_nets=2, n_itrees=10, subsample_size=30, random_state=1)
        model_a.fit(train)
        scores_a = model_a.score(test_data)

        model_b = DeepIsolationForest(n_nets=2, n_itrees=10, subsample_size=30, random_state=999)
        model_b.fit(train)
        scores_b = model_b.score(test_data)

        # At least one score should differ (extremely unlikely to be identical)
        assert any(abs(a - b) > 1e-12 for a, b in zip(scores_a, scores_b))


class TestDeepIsolationForestAnomalyDetection:
    """Positive behavioural tests: detector must score anomalies higher than normal data."""

    def test_anomalies_score_higher_than_normal(self):
        rng = np.random.default_rng(123)
        # Training: normal Gaussian data centred at origin
        train = rng.normal(loc=0.0, scale=0.5, size=(200, 5))

        model = DeepIsolationForest(n_nets=3, n_itrees=50, subsample_size=128, random_state=42)
        model.fit(train)

        # Normal test data from the same distribution
        normal_test = rng.normal(loc=0.0, scale=0.5, size=(30, 5))
        normal_scores = model.score(normal_test)

        # Anomalous test data: clearly shifted far from training distribution
        anomalous_test = np.tile(np.array([10.0, 10.0, 10.0, 10.0, 10.0]), (20, 1)) + rng.normal(
            scale=0.1, size=(20, 5)
        )
        anomaly_scores = model.score(anomalous_test)

        mean_normal = float(np.mean(normal_scores))
        mean_anomaly = float(np.mean(anomaly_scores))
        assert mean_anomaly > mean_normal, (
            f"Mean anomaly score {mean_anomaly} should be higher than "
            f"mean normal score {mean_normal}"
        )

    def test_individual_outlier_scores_above_normal_baseline(self):
        rng = np.random.default_rng(200)
        train = rng.normal(loc=1.0, scale=0.3, size=(150, 5))

        model = DeepIsolationForest(n_nets=2, n_itrees=30, subsample_size=100, random_state=7)
        model.fit(train)

        # One normal sample and one extreme outlier
        normal_sample = rng.normal(loc=1.0, scale=0.3, size=(1, 5))
        outlier_sample = np.array([[50.0, -50.0, 50.0, -50.0, 50.0]])

        normal_scores = model.score(normal_sample)
        outlier_scores = model.score(outlier_sample)

        assert outlier_scores[0] > normal_scores[0]
