import pytest
import numpy as np
from src.random_subspace_ensemble import RandomSubspaceEnsemble
from academic_blueprint.parameters import ENSEMBLE_SIZE, SUBSPACE_RATIO, N_CHANNELS, N_TIMESTEPS

class TestRandomSubspaceEnsemble:

    @pytest.fixture
    def normal_data(self):
        """Generates a list of normal 2D numpy arrays."""
        return [np.random.normal(0, 1, size=(N_TIMESTEPS, N_CHANNELS)) for _ in range(5)]

    def test_init_attributes(self, normal_data):
        """Test that __init__ sets the required attributes correctly."""
        ens = RandomSubspaceEnsemble(normal_data, seed=42)
        assert ens.n_members == ENSEMBLE_SIZE
        assert isinstance(ens.subspace_size, int)
        assert 1 <= ens.subspace_size <= N_CHANNELS
        assert isinstance(ens.threshold, float)
        assert ens.threshold > 0.0

    def test_predict_length(self, normal_data):
        """Test that predict returns a list of 1D numpy arrays with correct length."""
        ens = RandomSubspaceEnsemble(normal_data, seed=42)
        labels = ens.predict(normal_data)
        assert isinstance(labels, list)
        assert len(labels) == len(normal_data)
        for label in labels:
            assert isinstance(label, np.ndarray)
            assert label.ndim == 1
            assert label.shape == (N_TIMESTEPS,)
            assert label.dtype == np.int64 or label.dtype == np.int32

    def test_predict_values_binary(self, normal_data):
        """Test that predict returns only 0s and 1s."""
        ens = RandomSubspaceEnsemble(normal_data, seed=42)
        labels = ens.predict(normal_data)
        for label in labels:
            assert set(np.unique(label).tolist()).issubset({0, 1})

    def test_detects_injected_anomalies(self, normal_data):
        """Test that the ensemble detects injected anomalies more often than on normal data."""
        ens = RandomSubspaceEnsemble(normal_data, seed=42)
        labels_normal = ens.predict(normal_data)
        normal_rate = sum(np.mean(l) for l in labels_normal) / len(labels_normal)

        # Create data with injected anomalies in the second half of the sequence
        data_with_anomalies = []
        for seq in normal_data:
            seq_copy = seq.copy()
            # Inject anomalies in the last 20% of timesteps
            start_idx = int(N_TIMESTEPS * 0.8)
            seq_copy[start_idx:, :] = seq_copy[start_idx:, :] * 10.0
            data_with_anomalies.append(seq_copy)

        labels_anom = ens.predict(data_with_anomalies)
        
        # Calculate anomaly rate in the normal part (first 80%)
        normal_part_anom = [l[:int(N_TIMESTEPS * 0.8)] for l in labels_anom]
        rate_normal_part = sum(np.mean(l) for l in normal_part_anom) / len(normal_part_anom)

        # Calculate anomaly rate in the anomalous part (last 20%)
        anom_part_anom = [l[int(N_TIMESTEPS * 0.8):] for l in labels_anom]
        rate_anom_part = sum(np.mean(l) for l in anom_part_anom) / len(anom_part_anom)

        # The detector should flag the anomalous part more often than the normal part
        assert rate_anom_part > rate_normal_part
        # And it should detect a significant portion of the injected anomalies
        assert rate_anom_part > 0.5

    def test_normal_data_mostly_normal(self, normal_data):
        """Test that normal data is mostly classified as normal."""
        ens = RandomSubspaceEnsemble(normal_data, seed=42)
        labels = ens.predict(normal_data)
        normal_count = sum(np.sum(l == 0) for l in labels)
        total_count = N_TIMESTEPS * len(labels)
        assert normal_count > total_count * 0.5

    def test_deterministic_prediction(self, normal_data):
        """Test that predictions are deterministic for the same input and seed."""
        ens1 = RandomSubspaceEnsemble(normal_data, seed=42)
        ens2 = RandomSubspaceEnsemble(normal_data, seed=42)
        labels1 = ens1.predict(normal_data)
        labels2 = ens2.predict(normal_data)
        for l1, l2 in zip(labels1, labels2):
            assert np.array_equal(l1, l2)
