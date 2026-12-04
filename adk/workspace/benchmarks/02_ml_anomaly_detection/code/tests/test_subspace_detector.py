import numpy as np
import pytest
from src.subspace_detector import SubspaceEnsemble

class TestSubspaceEnsembleInit:
    """Tests for SubspaceEnsemble initialization."""

    def test_init_attributes(self):
        """Test that initialization sets the correct attributes."""
        n_subspaces = 3
        subspace_dims = [2, 3, 4]
        seed = 42
        ensemble = SubspaceEnsemble(n_subspaces=n_subspaces, subspace_dims=subspace_dims, seed=seed)
        assert ensemble.n_subspaces == n_subspaces
        assert ensemble.subspace_dims == subspace_dims
        assert ensemble.seed == seed
        assert hasattr(ensemble, 'detectors')

    def test_init_stores_parameters_correctly(self):
        """Test that parameters are stored exactly as provided."""
        n_subspaces = 5
        subspace_dims = [1, 2, 3, 4, 5]
        seed = 123
        ensemble = SubspaceEnsemble(n_subspaces=n_subspaces, subspace_dims=subspace_dims, seed=seed)
        assert ensemble.n_subspaces == 5
        assert ensemble.subspace_dims == [1, 2, 3, 4, 5]
        assert ensemble.seed == 123

class TestSubspaceEnsembleFit:
    """Tests for SubspaceEnsemble.fit method."""

    def test_fit_with_valid_data(self):
        """Test that fit can be called with valid data without errors."""
        np.random.seed(42)
        n_samples = 100
        n_features = 5
        data = np.random.randn(n_samples, n_features)
        ensemble = SubspaceEnsemble(n_subspaces=2, subspace_dims=[2, 3], seed=42)
        ensemble.fit(data)
        assert hasattr(ensemble, 'detectors')
        assert isinstance(ensemble.detectors, list)

    def test_fit_data_shape_validation(self):
        """Test that fit works with data of valid shape."""
        np.random.seed(0)
        data = np.random.randn(50, 4)
        ensemble = SubspaceEnsemble(n_subspaces=3, subspace_dims=[2, 2, 3], seed=0)
        ensemble.fit(data)
        assert ensemble.detectors is not None

class TestSubspaceEnsemblePredict:
    """Tests for SubspaceEnsemble.predict method."""

    def test_predict_returns_list_of_correct_length(self):
        """Test that predict returns a list with length equal to n_samples."""
        np.random.seed(42)
        n_samples = 100
        n_features = 5
        data = np.random.randn(n_samples, n_features)
        ensemble = SubspaceEnsemble(n_subspaces=3, subspace_dims=[2, 3, 4], seed=42)
        ensemble.fit(data)
        predictions = ensemble.predict(data)
        assert isinstance(predictions, list)
        assert len(predictions) == n_samples

    def test_predict_returns_binary_labels(self):
        """Test that predict returns only 0 or 1 values."""
        np.random.seed(0)
        data = np.random.randn(50, 4)
        ensemble = SubspaceEnsemble(n_subspaces=2, subspace_dims=[2, 2], seed=0)
        ensemble.fit(data)
        predictions = ensemble.predict(data)
        for label in predictions:
            assert label in [0, 1], f'Expected 0 or 1, got {label}'

    def test_predict_detects_anomaly(self):
        """Test that predict can detect a clear anomaly."""
        np.random.seed(42)
        n_samples = 100
        n_features = 3
        data = np.random.randn(n_samples, n_features) * 0.5
        anomaly_idx = 50
        data[anomaly_idx] = np.array([10.0, 10.0, 10.0])
        ensemble = SubspaceEnsemble(n_subspaces=3, subspace_dims=[2, 2, 3], seed=42)
        ensemble.fit(data)
        predictions = ensemble.predict(data)
        assert predictions[anomaly_idx] == 1, 'Clear anomaly was not detected'

    def test_predict_no_false_positives_on_clean_data(self):
        """Test that predict does not flag many false positives on clean data."""
        np.random.seed(123)
        n_samples = 200
        n_features = 4
        data = np.random.randn(n_samples, n_features) * 0.1
        ensemble = SubspaceEnsemble(n_subspaces=3, subspace_dims=[2, 2, 3], seed=123)
        ensemble.fit(data)
        predictions = ensemble.predict(data)
        n_false_positives = sum(predictions)
        assert n_false_positives < n_samples * 0.1, f'Too many false positives: {n_false_positives}'

    def test_predict_with_multiple_anomalies(self):
        """Test that predict detects multiple injected anomalies."""
        np.random.seed(0)
        n_samples = 100
        n_features = 4
        data = np.random.randn(n_samples, n_features) * 0.5
        anomaly_indices = [10, 25, 70, 90]
        for idx in anomaly_indices:
            data[idx] = np.array([8.0, 8.0, 8.0, 8.0])
        ensemble = SubspaceEnsemble(n_subspaces=3, subspace_dims=[2, 2, 3], seed=0)
        ensemble.fit(data)
        predictions = ensemble.predict(data)
        for idx in anomaly_indices:
            assert predictions[idx] == 1, f'Anomaly at index {idx} was not detected'

    def test_predict_reproducibility_with_same_seed(self):
        """Test that predictions are reproducible with the same seed."""
        np.random.seed(42)
        data = np.random.randn(50, 3)
        ensemble1 = SubspaceEnsemble(n_subspaces=2, subspace_dims=[2, 2], seed=42)
        ensemble1.fit(data)
        pred1 = ensemble1.predict(data)
        ensemble2 = SubspaceEnsemble(n_subspaces=2, subspace_dims=[2, 2], seed=42)
        ensemble2.fit(data)
        pred2 = ensemble2.predict(data)
        assert pred1 == pred2, 'Predictions should be reproducible with same seed'

class TestSubspaceEnsembleIntegration:
    """Integration tests for SubspaceEnsemble."""

    def test_full_pipeline_with_parameters(self):
        """Test the full fit-predict pipeline using parameters from src.parameters."""
        from src.parameters import N_SAMPLES, N_FEATURES, N_SUBSPACES, SUBSPACE_DIMS, N_SEEDS
        np.random.seed(N_SEEDS)
        data = np.random.randn(N_SAMPLES, N_FEATURES)
        aligned_dims = (SUBSPACE_DIMS * N_SUBSPACES)[:N_SUBSPACES]
        ensemble = SubspaceEnsemble(n_subspaces=N_SUBSPACES, subspace_dims=aligned_dims, seed=N_SEEDS)
        ensemble.fit(data)
        predictions = ensemble.predict(data)
        assert len(predictions) == N_SAMPLES
        assert all((p in [0, 1] for p in predictions))

    def test_anomaly_detection_with_injected_anomaly(self):
        """Test that the ensemble detects injected anomalies with known ground truth."""
        np.random.seed(0)
        n_samples = 200
        n_features = 5
        data = np.random.randn(n_samples, n_features) * 0.5
        anomaly_positions = [50, 100, 150]
        for pos in anomaly_positions:
            data[pos] = np.array([10.0, -10.0, 10.0, -10.0, 10.0])
        ensemble = SubspaceEnsemble(n_subspaces=3, subspace_dims=[2, 3, 4], seed=0)
        ensemble.fit(data)
        predictions = ensemble.predict(data)
        detected = sum((1 for pos in anomaly_positions if predictions[pos] == 1))
        assert detected >= 2, f'Only {detected} out of {len(anomaly_positions)} anomalies detected'
