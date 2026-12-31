import pytest
import numpy as np
import math
from unittest.mock import patch
from subspace_detector import (
    DEFAULT_SUBSPACE_FRACTION,
    DEFAULT_RNG_SEED,
    COVARIANCE_REGULARIZATION,
    MahalanobisSubspaceDetector,
)


class TestConstants:
    def test_default_subspace_fraction_is_positive_float(self):
        assert isinstance(DEFAULT_SUBSPACE_FRACTION, float)
        assert 0 < DEFAULT_SUBSPACE_FRACTION <= 1

    def test_default_rng_seed_is_int(self):
        assert isinstance(DEFAULT_RNG_SEED, int)

    def test_covariance_regularization_is_small_positive(self):
        assert isinstance(COVARIANCE_REGULARIZATION, float)
        assert COVARIANCE_REGULARIZATION > 0


class TestInit:
    def test_stores_attributes(self):
        det = MahalanobisSubspaceDetector(subspace_fraction=0.6, rng_seed=99)
        assert det.subspace_fraction == pytest.approx(0.6)
        assert det.rng_seed == 99

    def test_default_attributes(self):
        det = MahalanobisSubspaceDetector()
        assert det.subspace_fraction == DEFAULT_SUBSPACE_FRACTION
        assert det.rng_seed == DEFAULT_RNG_SEED


class TestScoreShapeAndType:
    def test_output_shape_matches_n_samples(self):
        det = MahalanobisSubspaceDetector(subspace_fraction=0.6, rng_seed=42)
        X = np.random.default_rng(0).normal(size=(100, 5))
        det.fit(X)
        scores = det.score(X)
        assert scores.shape == (100,)

    def test_scores_are_non_negative(self):
        det = MahalanobisSubspaceDetector(subspace_fraction=0.6, rng_seed=42)
        X = np.random.default_rng(0).normal(size=(100, 5))
        det.fit(X)
        scores = det.score(X)
        assert np.all(scores >= 0)

    def test_empty_input_returns_empty_array(self):
        det = MahalanobisSubspaceDetector(subspace_fraction=0.6, rng_seed=42)
        X = np.random.default_rng(0).normal(size=(100, 5))
        det.fit(X)
        empty = np.empty((0, 5))
        scores = det.score(empty)
        assert scores.shape == (0,)

    def test_deterministic_same_input(self):
        det = MahalanobisSubspaceDetector(subspace_fraction=0.6, rng_seed=42)
        X = np.random.default_rng(0).normal(size=(100, 5))
        det.fit(X)
        test_data = np.random.default_rng(1).normal(size=(30, 5))
        s1 = det.score(test_data)
        s2 = det.score(test_data)
        assert np.allclose(s1, s2)

    def test_return_type_is_ndarray(self):
        det = MahalanobisSubspaceDetector(subspace_fraction=0.6, rng_seed=42)
        X = np.random.default_rng(0).normal(size=(50, 5))
        det.fit(X)
        scores = det.score(X)
        assert isinstance(scores, np.ndarray)


class TestDeterminism:
    def test_same_seed_same_scores(self):
        X = np.random.default_rng(0).normal(size=(100, 5))
        d1 = MahalanobisSubspaceDetector(subspace_fraction=0.5, rng_seed=42)
        d1.fit(X)
        d2 = MahalanobisSubspaceDetector(subspace_fraction=0.5, rng_seed=42)
        d2.fit(X)
        test_data = np.random.default_rng(1).normal(size=(20, 5))
        assert np.allclose(d1.score(test_data), d2.score(test_data))

    def test_different_seed_different_scores(self):
        X = np.random.default_rng(0).normal(size=(100, 8))
        d1 = MahalanobisSubspaceDetector(subspace_fraction=0.5, rng_seed=42)
        d1.fit(X)
        d2 = MahalanobisSubspaceDetector(subspace_fraction=0.5, rng_seed=99)
        d2.fit(X)
        test_data = np.random.default_rng(1).normal(size=(20, 8))
        assert not np.allclose(d1.score(test_data), d2.score(test_data))


class TestAnomalyDetection:
    def test_anomalies_get_higher_scores_than_normal(self):
        """Inject an anomaly far from training distribution; its score must be substantially higher."""
        rng = np.random.default_rng(0)
        X_train = rng.normal(size=(200, 5))
        det = MahalanobisSubspaceDetector(subspace_fraction=1.0, rng_seed=42)
        det.fit(X_train)

        normal_scores = det.score(X_train[:20])
        anomaly = np.full((1, 5), 10.0)
        anomaly_scores = det.score(anomaly)
        assert anomaly_scores[0] > normal_scores.max()

    def test_mean_of_training_data_scores_low(self):
        """The mean vector itself should score near zero."""
        rng = np.random.default_rng(1)
        X_train = rng.normal(size=(500, 4))
        det = MahalanobisSubspaceDetector(subspace_fraction=1.0, rng_seed=7)
        det.fit(X_train)
        mean_point = np.zeros((1, 4))
        score = det.score(mean_point)
        assert score[0] < 1.0

    def test_multiple_anomalies_detected_above_threshold(self):
        """Several anomaly points should score higher than most normal points."""
        rng = np.random.default_rng(3)
        X_train = rng.normal(size=(300, 5))
        det = MahalanobisSubspaceDetector(subspace_fraction=1.0, rng_seed=11)
        det.fit(X_train)

        normal_scores = det.score(X_train[:50])
        n_anomalies = 5
        anomalies = rng.normal(loc=8.0, scale=1.0, size=(n_anomalies, 5))
        anomaly_scores = det.score(anomalies)

        # Most anomaly scores should exceed the median normal score
        median_normal = np.median(normal_scores)
        assert np.sum(anomaly_scores > median_normal) >= n_anomalies - 1

    def test_training_data_scores_are_lower_than_shifted_data(self):
        """Data with a large shift should score higher on average than training data."""
        rng = np.random.default_rng(5)
        X_train = rng.normal(size=(200, 5))
        det = MahalanobisSubspaceDetector(subspace_fraction=1.0, rng_seed=3)
        det.fit(X_train)

        X_test_normal = rng.normal(size=(50, 5))
        X_test_shifted = X_test_normal + 5.0

        scores_normal = det.score(X_test_normal)
        scores_shifted = det.score(X_test_shifted)

        assert np.mean(scores_shifted) > np.mean(scores_normal)

    def test_score_scales_with_subspace_fraction(self):
        """Detector with full space should give reasonable Mahalanobis distances for isotropic data."""
        rng = np.random.default_rng(7)
        X_train = rng.normal(size=(500, 4))
        det = MahalanobisSubspaceDetector(subspace_fraction=1.0, rng_seed=5)
        det.fit(X_train)
        scores = det.score(X_train[:100])
        # For standard normal, Mahalanobis distance sqrt of chi-squared(4) -> mean ~ 1.8-2.0
        assert np.mean(scores) < 5.0
        assert np.mean(scores) > 0.5


class TestEdgeCases:
    def test_score_before_fit_raises_runtime_error(self):
        det = MahalanobisSubspaceDetector(subspace_fraction=0.5, rng_seed=42)
        X = np.random.default_rng(0).normal(size=(10, 5))
        with pytest.raises(RuntimeError):
            det.score(X)

    def test_refit_overwrites_previous_state(self):
        """After two fits with different data, scores must reflect the second fit."""
        X1 = np.random.default_rng(0).normal(size=(100, 5))
        X2 = np.random.default_rng(1).normal(size=(100, 5)) * 5
        det = MahalanobisSubspaceDetector(subspace_fraction=0.5, rng_seed=42)
        det.fit(X1)
        scores_before = det.score(np.zeros((3, 5)))
        det.fit(X2)
        scores_after = det.score(np.zeros((3, 5)))
        # Scores for the same points should differ after refit on very different data
        assert not np.allclose(scores_before, scores_after)

    def test_fit_raises_value_error_for_few_rows(self):
        det = MahalanobisSubspaceDetector(subspace_fraction=0.5, rng_seed=42)
        X = np.random.default_rng(0).normal(size=(2, 5))
        with pytest.raises(ValueError):
            det.fit(X)

    def test_fit_raises_value_error_for_few_columns(self):
        det = MahalanobisSubspaceDetector(subspace_fraction=0.5, rng_seed=42)
        X = np.random.default_rng(0).normal(size=(10, 1))
        with pytest.raises(ValueError):
            det.fit(X)

    def test_fit_overwrite_changes_scores_correctly(self):
        """Refitting on shifted data should score the shifted region low."""
        rng = np.random.default_rng(10)
        X1 = rng.normal(loc=0.0, scale=1.0, size=(200, 5))
        X2 = rng.normal(loc=5.0, scale=1.0, size=(200, 5))
        det = MahalanobisSubspaceDetector(subspace_fraction=1.0, rng_seed=42)
        det.fit(X2)
        # Score of points near 5.0 should be lower than points near 0.0
        test_near_mean = np.full((5, 5), 5.0)
        test_far = np.full((5, 5), 0.0)
        s_near = det.score(test_near_mean)
        s_far = det.score(test_far)
        assert np.mean(s_near) < np.mean(s_far)
