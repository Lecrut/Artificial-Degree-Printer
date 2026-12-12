import numpy as np
import pytest
from random_subspace_detector import RandomSubspaceDetector
from parameters import N_CHANNELS, N_SUBSPACES, SUBSPACE_FRACTION, ISOLATION_N_ESTIMATORS, RANDOM_SEED_BASE, SIGNAL_LENGTH, Z_THRESHOLD

def _make_normal_data(length: int=SIGNAL_LENGTH, channels: int=N_CHANNELS) -> np.ndarray:
    """Generate a simple reproducible normal signal array."""
    rng = np.random.default_rng(RANDOM_SEED_BASE)
    return rng.standard_normal((length, channels))

def _make_data_with_anomaly(length: int=SIGNAL_LENGTH, channels: int=N_CHANNELS) -> np.ndarray:
    """Generate data with a clear anomaly injected in the middle third."""
    rng = np.random.default_rng(RANDOM_SEED_BASE)
    data = rng.standard_normal((length, channels))
    start = length // 3
    end = 2 * length // 3
    data[start:end, :] += 10.0
    return data

class TestRandomSubspaceDetectorInit:
    """Tests for __init__ behaviour and attribute storage."""

    def test_default_construction(self):
        det = RandomSubspaceDetector()
        assert isinstance(det.n_subspaces, int)
        assert isinstance(det.subspace_fraction, float)
        assert isinstance(det.aggregation, str)

    def test_custom_construction_stores_attributes(self):
        det = RandomSubspaceDetector(n_subspaces=5, subspace_fraction=0.5, aggregation='mean')
        assert det.n_subspaces == 5
        assert det.subspace_fraction == 0.5
        assert det.aggregation == 'mean'

    def test_n_subspaces_zero_raises(self):
        with pytest.raises(ValueError):
            RandomSubspaceDetector(n_subspaces=0)

    def test_negative_n_subspaces_raises(self):
        with pytest.raises(ValueError):
            RandomSubspaceDetector(n_subspaces=-1)

    def test_subspace_fraction_zero_raises(self):
        with pytest.raises(ValueError):
            RandomSubspaceDetector(subspace_fraction=0.0)

    def test_subspace_fraction_negative_raises(self):
        with pytest.raises(ValueError):
            RandomSubspaceDetector(subspace_fraction=-0.5)

    def test_subspace_fraction_above_one_raises(self):
        with pytest.raises(ValueError):
            RandomSubspaceDetector(subspace_fraction=1.5)

    def test_invalid_aggregation_raises(self):
        with pytest.raises(ValueError):
            RandomSubspaceDetector(aggregation='unknown')

    def test_valid_aggregation_majority(self):
        det = RandomSubspaceDetector(aggregation='majority')
        assert det.aggregation == 'majority'

    def test_valid_aggregation_mean(self):
        det = RandomSubspaceDetector(aggregation='mean')
        assert det.aggregation == 'mean'

class TestDetect:
    """Tests for the detect method."""

    def test_detect_returns_list_of_ints(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_fraction=0.5)
        data = _make_normal_data()
        result = det.detect(data)
        assert isinstance(result, list)
        assert all((isinstance(v, int) for v in result))

    def test_detect_correct_length(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_fraction=0.5)
        data = _make_normal_data()
        result = det.detect(data)
        assert len(result) == SIGNAL_LENGTH

    def test_detect_binary_values_only(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_fraction=0.5)
        data = _make_data_with_anomaly()
        result = det.detect(data)
        assert all((v in (0, 1) for v in result))

    def test_detect_finds_anomaly_region(self):
        """With a strong injected anomaly, the detector should flag at least some
        of the anomalous time points."""
        det = RandomSubspaceDetector(n_subspaces=5, subspace_fraction=0.5, aggregation='majority')
        data = _make_data_with_anomaly()
        result = det.detect(data)
        start = SIGNAL_LENGTH // 3
        end = 2 * SIGNAL_LENGTH // 3
        anomaly_region = result[start:end]
        assert sum(anomaly_region) > 0, 'Detector should flag some points in the anomaly region'

    def test_detect_deterministic(self):
        """Same data and detector state must yield identical output."""
        data = _make_normal_data()
        det1 = RandomSubspaceDetector(n_subspaces=3, subspace_fraction=0.5)
        det2 = RandomSubspaceDetector(n_subspaces=3, subspace_fraction=0.5)
        assert det1.detect(data) == det2.detect(data)

    def test_detect_mean_aggregation(self):
        """Test detect with mean aggregation strategy."""
        det = RandomSubspaceDetector(n_subspaces=3, subspace_fraction=0.5, aggregation='mean')
        data = _make_data_with_anomaly()
        result = det.detect(data, threshold=Z_THRESHOLD)
        assert isinstance(result, list)
        assert all((v in (0, 1) for v in result))
        assert len(result) == SIGNAL_LENGTH

    def test_detect_mean_aggregation_flags_anomaly(self):
        """Mean aggregation should also detect injected anomalies.

        With a very strong anomaly (+10 per channel) the averaged raw scores
        should exceed any reasonable threshold, even with only 5 subspaces.
        """
        det = RandomSubspaceDetector(n_subspaces=5, subspace_fraction=0.5, aggregation='mean')
        data = _make_data_with_anomaly()
        result = det.detect(data, threshold=0.0)
        start = SIGNAL_LENGTH // 3
        end = 2 * SIGNAL_LENGTH // 3
        anomaly_region = result[start:end]
        assert sum(anomaly_region) > 0, 'Mean aggregation should detect anomaly region'

class TestScore:
    """Tests for the score method."""

    def test_score_returns_list_of_floats(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_fraction=0.5)
        data = _make_normal_data()
        result = det.score(data)
        assert isinstance(result, list)
        assert all((isinstance(v, float) for v in result))

    def test_score_correct_length(self):
        det = RandomSubspaceDetector(n_subspaces=3, subspace_fraction=0.5)
        data = _make_normal_data()
        result = det.score(data)
        assert len(result) == SIGNAL_LENGTH

    def test_score_higher_for_anomalous_region(self):
        """Anomaly scores in the injected anomaly region should be higher
        than in a normal region."""
        det = RandomSubspaceDetector(n_subspaces=5, subspace_fraction=0.5)
        data = _make_data_with_anomaly()
        result = det.score(data)
        start = SIGNAL_LENGTH // 3
        end = 2 * SIGNAL_LENGTH // 3
        anomaly_scores = result[start:end]
        normal_scores = result[:start] + result[end:]
        assert np.mean(anomaly_scores) > np.mean(normal_scores), 'Scores in anomaly region should be higher than normal region'

    def test_score_deterministic(self):
        """Same data and detector state must yield identical scores."""
        data = _make_normal_data()
        det1 = RandomSubspaceDetector(n_subspaces=3, subspace_fraction=0.5)
        det2 = RandomSubspaceDetector(n_subspaces=3, subspace_fraction=0.5)
        assert det1.score(data) == det2.score(data)

    def test_score_always_mean_based(self):
        """score() should produce the same output regardless of aggregation
        strategy set at init (always mean-based)."""
        data = _make_normal_data()
        det_majority = RandomSubspaceDetector(n_subspaces=3, subspace_fraction=0.5, aggregation='majority')
        det_mean = RandomSubspaceDetector(n_subspaces=3, subspace_fraction=0.5, aggregation='mean')
        assert det_majority.score(data) == det_mean.score(data)
