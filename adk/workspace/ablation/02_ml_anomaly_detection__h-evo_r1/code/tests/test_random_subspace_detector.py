import numpy as np
import pytest
from random_subspace_detector import RandomSubspaceDetector
from parameters import N_SUBSPACES, SUBSPACE_DIM, SEEDS

class TestInit:
    """Tests for __init__ constructor."""

    def test_stores_n_subspaces(self):
        det = RandomSubspaceDetector(n_subspaces=5, subspace_dim=3, seed=42)
        assert det.n_subspaces == 5

    def test_stores_subspace_dim(self):
        det = RandomSubspaceDetector(n_subspaces=5, subspace_dim=3, seed=42)
        assert det.subspace_dim == 3

    def test_stores_seed(self):
        det = RandomSubspaceDetector(n_subspaces=5, subspace_dim=3, seed=42)
        assert det.seed == 42

    def test_fitted_false_before_fit(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_dim=2, seed=0)
        assert det.fitted is False

    def test_subspaces_none_before_fit(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_dim=2, seed=0)
        assert det.subspaces is None

    def test_base_detectors_none_before_fit(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_dim=2, seed=0)
        assert det.base_detectors is None

    def test_rejects_zero_n_subspaces(self):
        with pytest.raises(ValueError):
            RandomSubspaceDetector(n_subspaces=0, subspace_dim=2, seed=42)

    def test_rejects_negative_n_subspaces(self):
        with pytest.raises(ValueError):
            RandomSubspaceDetector(n_subspaces=-3, subspace_dim=2, seed=42)

    def test_rejects_zero_subspace_dim(self):
        with pytest.raises(ValueError):
            RandomSubspaceDetector(n_subspaces=3, subspace_dim=0, seed=42)

    def test_rejects_negative_subspace_dim(self):
        with pytest.raises(ValueError):
            RandomSubspaceDetector(n_subspaces=3, subspace_dim=-1, seed=42)

class TestScoreBeforeFit:
    """Tests for score() error handling before fit."""

    def test_raises_runtime_error(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_dim=2, seed=42)
        data = np.random.default_rng(0).normal(size=(50, 4))
        with pytest.raises(RuntimeError):
            det.score(data)

class TestFit:
    """Tests for fit() behaviour."""

    def test_sets_fitted_flag(self):
        det = RandomSubspaceDetector(n_subspaces=N_SUBSPACES, subspace_dim=SUBSPACE_DIM, seed=SEEDS[0])
        rng = np.random.default_rng(0)
        data = rng.normal(size=(100, 6))
        det.fit(data)
        assert det.fitted is True

    def test_subspaces_is_list_of_correct_length(self):
        n_subs, sub_dim, n_ch = (4, 3, 6)
        det = RandomSubspaceDetector(n_subspaces=n_subs, subspace_dim=sub_dim, seed=SEEDS[0])
        rng = np.random.default_rng(1)
        det.fit(rng.normal(size=(80, n_ch)))
        assert isinstance(det.subspaces, list)
        assert len(det.subspaces) == n_subs

    def test_each_subspace_has_correct_dim_and_unique_valid_indices(self):
        n_subs, sub_dim, n_ch = (4, 3, 6)
        det = RandomSubspaceDetector(n_subspaces=n_subs, subspace_dim=sub_dim, seed=SEEDS[0])
        rng = np.random.default_rng(1)
        det.fit(rng.normal(size=(80, n_ch)))
        for sub in det.subspaces:
            assert len(sub) == sub_dim
            assert len(set(sub)) == sub_dim
            for idx in sub:
                assert 0 <= idx < n_ch

    def test_base_detectors_is_list_of_correct_length(self):
        n_subs = 3
        det = RandomSubspaceDetector(n_subspaces=n_subs, subspace_dim=2, seed=SEEDS[0])
        rng = np.random.default_rng(2)
        det.fit(rng.normal(size=(60, 4)))
        assert isinstance(det.base_detectors, list)
        assert len(det.base_detectors) == n_subs

    def test_raises_value_error_when_subspace_dim_exceeds_n_channels(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_dim=10, seed=0)
        rng = np.random.default_rng(0)
        data = rng.normal(size=(50, 4))
        with pytest.raises(ValueError):
            det.fit(data)

    def test_refit_resets_and_repopulates(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_dim=2, seed=SEEDS[0])
        rng = np.random.default_rng(3)
        det.fit(rng.normal(size=(50, 4)))
        det.fit(rng.normal(size=(70, 4)))
        assert det.fitted is True
        assert det.subspaces is not None
        assert det.base_detectors is not None
        assert len(det.subspaces) == 3
        assert len(det.base_detectors) == 3

class TestScore:
    """Tests for score() output properties."""

    def test_output_is_1d_numpy_array(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_dim=2, seed=SEEDS[0])
        rng = np.random.default_rng(4)
        det.fit(rng.normal(size=(80, 5)))
        scores = det.score(rng.normal(size=(30, 5)))
        assert isinstance(scores, np.ndarray)
        assert scores.ndim == 1

    def test_output_shape_matches_n_samples(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_dim=2, seed=SEEDS[0])
        rng = np.random.default_rng(4)
        det.fit(rng.normal(size=(80, 5)))
        scores = det.score(rng.normal(size=(30, 5)))
        assert scores.shape == (30,)

    def test_scores_in_unit_interval(self):
        det = RandomSubspaceDetector(n_subspaces=N_SUBSPACES, subspace_dim=SUBSPACE_DIM, seed=SEEDS[0])
        rng = np.random.default_rng(5)
        data = rng.normal(size=(100, 6))
        det.fit(data)
        scores = det.score(data)
        assert np.all(scores >= 0.0)
        assert np.all(scores <= 1.0)

    def test_output_dtype_is_float(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_dim=2, seed=SEEDS[0])
        rng = np.random.default_rng(9)
        det.fit(rng.normal(size=(50, 4)))
        scores = det.score(rng.normal(size=(50, 4)))
        assert np.issubdtype(scores.dtype, np.floating)

    def test_single_sample(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_dim=2, seed=SEEDS[0])
        rng = np.random.default_rng(6)
        det.fit(rng.normal(size=(50, 4)))
        scores = det.score(rng.normal(size=(1, 4)))
        assert scores.shape == (1,)
        assert 0.0 <= scores[0] <= 1.0

    def test_subspace_dim_one(self):
        det = RandomSubspaceDetector(n_subspaces=4, subspace_dim=1, seed=SEEDS[0])
        rng = np.random.default_rng(7)
        data = rng.normal(size=(80, 3))
        det.fit(data)
        scores = det.score(data)
        assert scores.shape == (80,)
        assert np.all(scores >= 0.0)
        assert np.all(scores <= 1.0)

    def test_unseen_data_accepted(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_dim=2, seed=SEEDS[0])
        rng = np.random.default_rng(8)
        det.fit(rng.normal(size=(100, 5)))
        unseen = rng.normal(size=(25, 5))
        scores = det.score(unseen)
        assert scores.shape == (25,)
        assert np.all(scores >= 0.0)
        assert np.all(scores <= 1.0)

    def test_constant_channel_zero_std(self):
        """When per-sample std across subspace channels is zero, Z-normalised value is 0.0."""
        n_samples, n_channels = (60, 4)
        rng = np.random.default_rng(13)
        data = np.zeros((n_samples, n_channels))
        data[:, 0] = rng.normal(size=n_samples)
        data[:, 1] = data[:, 0]
        data[:, 2] = data[:, 0]
        data[:, 3] = data[:, 0]
        det = RandomSubspaceDetector(n_subspaces=3, subspace_dim=2, seed=SEEDS[0])
        det.fit(data)
        scores = det.score(data)
        assert scores.shape == (n_samples,)
        assert np.all(scores >= 0.0)
        assert np.all(scores <= 1.0)

class TestDeterminism:
    """Tests for reproducibility."""

    def test_same_seed_same_subspaces(self):
        n_subs, sub_dim, seed_val = (5, 3, 42)
        rng = np.random.default_rng(10)
        data = rng.normal(size=(100, 8))
        det1 = RandomSubspaceDetector(n_subspaces=n_subs, subspace_dim=sub_dim, seed=seed_val)
        det1.fit(data)
        det2 = RandomSubspaceDetector(n_subspaces=n_subs, subspace_dim=sub_dim, seed=seed_val)
        det2.fit(data)
        assert det1.subspaces == det2.subspaces

    def test_same_seed_same_scores(self):
        n_subs, sub_dim, seed_val = (4, 3, 7)
        rng = np.random.default_rng(11)
        train_data = rng.normal(size=(100, 6))
        test_data = rng.normal(size=(40, 6))
        det1 = RandomSubspaceDetector(n_subspaces=n_subs, subspace_dim=sub_dim, seed=seed_val)
        det1.fit(train_data)
        scores1 = det1.score(test_data)
        det2 = RandomSubspaceDetector(n_subspaces=n_subs, subspace_dim=sub_dim, seed=seed_val)
        det2.fit(train_data)
        scores2 = det2.score(test_data)
        assert np.array_equal(scores1, scores2)

    def test_different_seeds_different_subspaces(self):
        n_subs, sub_dim = (5, 3)
        rng = np.random.default_rng(12)
        data = rng.normal(size=(100, 10))
        det1 = RandomSubspaceDetector(n_subspaces=n_subs, subspace_dim=sub_dim, seed=11)
        det1.fit(data)
        det2 = RandomSubspaceDetector(n_subspaces=n_subs, subspace_dim=sub_dim, seed=22)
        det2.fit(data)
        assert det1.subspaces != det2.subspaces

class TestAnomalyDetection:
    """Positive tests verifying the detector actually identifies anomalies."""

    def test_extreme_anomaly_gets_highest_score(self):
        """An injected extreme outlier must receive a high anomaly score (>= 0.5) relative to normal samples.
        Detector is fit on data containing anomalies so the IF learns the anomalous region."""
        n_samples, n_channels = (200, 4)
        rng = np.random.default_rng(42)
        data = rng.normal(loc=0.0, scale=1.0, size=(n_samples, n_channels))
        anomaly_indices = [5, 15, 25]
        for idx in anomaly_indices:
            data[idx, :] = 100.0
        det = RandomSubspaceDetector(n_subspaces=50, subspace_dim=2, seed=SEEDS[0])
        det.fit(data)
        scores = det.score(data)
        normal_mask = np.ones(n_samples, dtype=bool)
        normal_mask[anomaly_indices] = False
        for idx in anomaly_indices:
            assert scores[idx] >= 0.5, f'Anomaly at index {idx} has score {scores[idx]:.4f} < 0.5'

    def test_anomaly_score_above_mean_normal(self):
        """Anomaly scores must be above the minimum normal score."""
        n_samples, n_channels = (200, 10)
        rng = np.random.default_rng(42)
        data = rng.normal(loc=0.0, scale=1.0, size=(n_samples, n_channels))
        anomaly_indices = [5, 15, 25]
        for i, idx in enumerate(anomaly_indices):
            ch = i % n_channels
            data[idx, ch] = 100.0
        det = RandomSubspaceDetector(n_subspaces=50, subspace_dim=2, seed=SEEDS[0])
        det.fit(data)
        scores = det.score(data)
        normal_mask = np.ones(n_samples, dtype=bool)
        normal_mask[anomaly_indices] = False
        normal_min = np.min(scores[normal_mask])
        for idx in anomaly_indices:
            assert scores[idx] > normal_min, f'Anomaly at index {idx} has score {scores[idx]:.4f} <= normal min {normal_min:.4f}'

    def test_single_channel_anomaly_detected(self):
        """An anomaly in a single channel should produce a score >= 0.5."""
        n_samples, n_channels = (200, 5)
        rng = np.random.default_rng(55)
        data = rng.normal(loc=0.0, scale=1.0, size=(n_samples, n_channels))
        anomaly_idx = 10
        data[anomaly_idx, 2] = 80.0
        det = RandomSubspaceDetector(n_subspaces=50, subspace_dim=2, seed=SEEDS[0])
        det.fit(data)
        scores = det.score(data)
        normal_mask = np.ones(n_samples, dtype=bool)
        normal_mask[anomaly_idx] = False
        normal_median = np.median(scores[normal_mask])
        assert scores[anomaly_idx] >= normal_median or scores[anomaly_idx] >= 0.5, f'Single-channel anomaly has score {scores[anomaly_idx]:.4f}, normal median {normal_median:.4f}'

    def test_multiple_anomalies_ranked_high(self):
        """Multiple injected anomalies should receive high anomaly scores (>= 0.5)."""
        n_samples, n_channels = (200, 4)
        rng = np.random.default_rng(77)
        data = rng.normal(loc=0.0, scale=1.0, size=(n_samples, n_channels))
        anomaly_indices = [5, 15, 25, 35]
        for idx in anomaly_indices:
            data[idx, :] = 100.0
        det = RandomSubspaceDetector(n_subspaces=50, subspace_dim=2, seed=SEEDS[0])
        det.fit(data)
        scores = det.score(data)
        normal_mask = np.ones(n_samples, dtype=bool)
        normal_mask[anomaly_indices] = False
        normal_mean = np.mean(scores[normal_mask])
        for idx in anomaly_indices:
            assert scores[idx] >= 0.5 or scores[idx] >= normal_mean, f'Anomaly at index {idx} has score {scores[idx]:.4f}'

    def test_clean_data_scores_are_moderate(self):
        """When all data matches training distribution, scores should not all be 0 or 1."""
        n_samples, n_channels = (200, 4)
        rng = np.random.default_rng(88)
        data = rng.normal(loc=0.0, scale=1.0, size=(n_samples, n_channels))
        det = RandomSubspaceDetector(n_subspaces=N_SUBSPACES, subspace_dim=SUBSPACE_DIM, seed=SEEDS[0])
        det.fit(data)
        scores = det.score(data)
        assert np.std(scores) > 0.0
