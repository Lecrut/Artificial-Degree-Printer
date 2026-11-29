import numpy as np
import pytest
from ensemble_rsd import RSDetector


class TestRSDetectorInit:
    """Tests for RSDetector.__init__ and its immediate state."""

    def test_init_creates_instance(self):
        """Test that __init__ creates a valid instance of RSDetector."""
        detector = RSDetector(subspace_dim=5, n_estimators=10)
        assert isinstance(detector, RSDetector)

    def test_init_requires_params(self):
        """Test that calling without required parameters raises TypeError."""
        with pytest.raises(TypeError):
            RSDetector()
        with pytest.raises(TypeError):
            RSDetector(subspace_dim=5)
        with pytest.raises(TypeError):
            RSDetector(n_estimators=10)


class TestRSDetectorFit:
    """Tests for RSDetector.fit."""

    def test_fit_requires_single_arg(self):
        """Test that fit requires X_train."""
        detector = RSDetector(subspace_dim=3, n_estimators=5)
        with pytest.raises(TypeError):
            detector.fit()

    def test_fit_sets_internal_state_shape(self):
        """Test that fit updates internal state shapes via predict availability.
        Before fit, predict should raise an AttributeError or similar if stats are not initialized.
        After fit, predict should work and return correct shape.
        Note: We check the *effect* of fit (availability of prediction) rather than private attributes
        to adhere strictly to the interface contract which doesn't guarantee public access to _means_/_stds_.
        """
        X_train = np.random.randn(10, 6)
        detector = RSDetector(subspace_dim=4, n_estimators=5)

        # Verify that predict raises before fit (internal state not ready)
        with pytest.raises(AttributeError):
            detector.predict_scores(np.random.randn(2, 6))

        detector.fit(X_train)

        # After fit, predict should work
        X_test = np.random.randn(5, 6)
        scores = detector.predict_scores(X_test)
        assert scores.shape == (5,)

    def test_fit_on_clean_data_stds_non_negative_behavior(self):
        """Test that fitted standard deviations are non-negative by checking predict output on clean data.
        If stds were invalid (e.g. zero or negative leading to division issues), 
        we might see NaNs or Infs.
        """
        X_train = np.random.randn(100, 6)
        detector = RSDetector(subspace_dim=3, n_estimators=5)

        detector.fit(X_train)

        X_test = np.random.randn(2, 6)
        scores = detector.predict_scores(X_test)

        assert not np.any(np.isnan(scores))
        assert not np.any(np.isinf(scores))


class TestRSDetectorPredict:
    """Tests for RSDetector.predict_scores."""

    def test_predict_output_shape(self):
        """Test that predict_scores returns a 1D array of shape (n_samples,) for the given X_test."""
        X_train = np.random.randn(50, 6)
        detector = RSDetector(subspace_dim=4, n_estimators=5)
        detector.fit(X_train)

        X_test = np.random.randn(20, 6)
        scores = detector.predict_scores(X_test)

        assert isinstance(scores, np.ndarray)
        assert scores.shape == (20,)

    def test_predict_non_negative(self):
        """Test that all anomaly scores are non-negative."""
        X_train = np.random.randn(50, 6)
        detector = RSDetector(subspace_dim=4, n_estimators=5)
        detector.fit(X_train)

        X_test = np.random.randn(20, 6)
        scores = detector.predict_scores(X_test)

        assert np.all(scores >= -1e-9)  # Allow small float precision errors

    def test_predict_deterministic(self):
        """Test that predict_scores is deterministic for the same fitted model."""
        X_train = np.random.randn(50, 6)
        X_test = np.random.randn(20, 6)

        detector = RSDetector(subspace_dim=4, n_estimators=5)
        detector.fit(X_train)

        scores1 = detector.predict_scores(X_test)
        scores2 = detector.predict_scores(X_test)

        assert np.array_equal(scores1, scores2)

    def test_predict_requires_single_arg(self):
        """Test that predict_scores requires X_test."""
        detector = RSDetector(subspace_dim=3, n_estimators=5)
        with pytest.raises(TypeError):
            detector.predict_scores()

    def test_predict_on_unfitted_raises(self):
        """Test behavior if predict_scores is called before fit.
        Usually this raises an error (AttributeError) because internal stats are not initialized.
        """
        detector = RSDetector(subspace_dim=3, n_estimators=5)
        X_test = np.random.randn(2, 6)

        with pytest.raises(AttributeError):
            detector.predict_scores(X_test)


class TestRSDetectorIntegration:
    """Tests verifying behavior of the ensemble logic."""

    def test_known_outlier_detected(self):
        """Test that a clear outlier receives a higher score than inliers.
        This is a positive test: a 'neutral' implementation (e.g. returning zeros) would fail this.
        """
        np.random.seed(42)
        # Create training data with mean 0, std 1
        X_train = np.random.randn(100, 6)

        detector = RSDetector(subspace_dim=3, n_estimators=5)
        detector.fit(X_train)

        # Create test set: 10 inliers from same distribution, 1 massive outlier
        X_test_inliers = np.random.randn(10, 6) * 0.5
        X_outlier = np.ones((1, 6)) * 10.0  # Very far from mean 0

        X_test = np.vstack([X_test_inliers, X_outlier])
        scores = detector.predict_scores(X_test)

        # The outlier should have a higher score than the mean of inliers
        assert scores[-1] > np.mean(scores[:-1])

    def test_consistent_scores_for_same_input(self):
        """Test that the same input always yields the same score."""
        X_train = np.random.randn(50, 6)
        detector = RSDetector(subspace_dim=4, n_estimators=5)
        detector.fit(X_train)

        X_test = np.random.randn(5, 6)
        s1 = detector.predict_scores(X_test)
        s2 = detector.predict_scores(X_test)

        assert np.array_equal(s1, s2)