"""Unit tests for the Client class in client.py."""
import pytest
import numpy as np
from client import Client
from parameters import LOCAL_EPOCHS, LOCAL_BATCH_SIZE, LEARNING_RATE, REGULARIZATION_C, RANDOM_SEED, N_FEATURES, N_CLASSES, N_SAMPLES

@pytest.fixture
def sample_data():
    """Create a small but separable dataset for deterministic testing."""
    rng = np.random.default_rng(RANDOM_SEED)
    x = rng.normal(size=(50, N_FEATURES))
    y = (x[:, 0] > 0).astype(int)
    return (x, y)

@pytest.fixture
def multi_class_data():
    """Create a multi-class dataset for testing coefficient shapes."""
    rng = np.random.default_rng(RANDOM_SEED)
    x = rng.normal(size=(100, N_FEATURES))
    y = np.zeros(100, dtype=int)
    y[x[:, 0] > 1.0] = 1
    y[x[:, 0] < -1.0] = 2
    return (x, y)

@pytest.fixture
def client(sample_data):
    """Create a Client instance with sample data."""
    x, y = sample_data
    return Client(client_id=0, x=x, y=y)

class TestClientInit:
    """Tests for Client.__init__ behavior."""

    def test_init_stores_client_id(self, sample_data):
        """Client stores the provided client_id correctly."""
        x, y = sample_data
        client = Client(client_id=42, x=x, y=y)
        assert client.client_id == 42

    def test_init_stores_data(self, sample_data):
        """Client stores the provided data arrays and is ready for training."""
        x, y = sample_data
        client = Client(client_id=0, x=x, y=y)
        assert client.local_model is not None
        n_classes = 2
        global_coef = np.zeros((n_classes, N_FEATURES))
        global_intercept = np.zeros(n_classes)
        coef, intercept = client.train_local(global_coef=global_coef, global_intercept=global_intercept, mu=0.0)
        assert coef is not None
        assert not np.allclose(coef, 0)

    def test_init_creates_local_model(self, sample_data):
        """Client creates a local_model attribute on initialization."""
        x, y = sample_data
        client = Client(client_id=0, x=x, y=y)
        assert client.local_model is not None

class TestGetUpdatedModel:
    """Tests for Client.get_updated_model behavior."""

    def test_returns_none_none_when_untrained(self, client):
        """Returns (None, None) when the model has never been trained or set."""
        result = client.get_updated_model()
        assert result[0] is None
        assert result[1] is None

class TestTrainLocal:
    """Tests for Client.train_local behavior."""

    def test_returns_valid_coefficients_after_training(self, sample_data):
        """After training, train_local returns coefficient arrays of correct shape."""
        x, y = sample_data
        test_client = Client(client_id=0, x=x, y=y)
        n_classes = 2
        global_coef = np.zeros((n_classes, N_FEATURES))
        global_intercept = np.zeros(n_classes)
        coef, intercept = test_client.train_local(global_coef=global_coef, global_intercept=global_intercept, mu=0.0)
        assert coef is not None
        assert intercept is not None
        assert isinstance(coef, np.ndarray)
        assert isinstance(intercept, np.ndarray)

    def test_coefficient_shape_matches_data(self, sample_data):
        """Coefficient shape should match the output of sklearn's LogisticRegression.

        For binary classification (2 labels), sklearn uses OvR internally and
        produces coef of shape (1, n_features) and intercept of shape (1,).
        For multi-class (3+ labels), coef is (n_classes, n_features) and
        intercept is (n_classes,).
        """
        x, y = sample_data
        test_client = Client(client_id=0, x=x, y=y)
        n_classes = len(np.unique(y))
        global_coef = np.zeros((n_classes, N_FEATURES))
        global_intercept = np.zeros(n_classes)
        coef, intercept = test_client.train_local(global_coef=global_coef, global_intercept=global_intercept, mu=0.0)
        if n_classes == 2:
            expected_rows = 1
        else:
            expected_rows = n_classes
        assert coef.shape[0] == expected_rows
        assert coef.shape[1] == N_FEATURES
        assert len(coef.shape) == 2

    def test_intercept_length_matches_classes(self, sample_data):
        """Intercept should be 1D with length matching sklearn's LogisticRegression output.

        For binary classification, sklearn produces intercept of shape (1,).
        For multi-class (3+ labels), intercept is (n_classes,).
        """
        x, y = sample_data
        test_client = Client(client_id=0, x=x, y=y)
        n_classes = len(np.unique(y))
        global_coef = np.zeros((n_classes, N_FEATURES))
        global_intercept = np.zeros(n_classes)
        coef, intercept = test_client.train_local(global_coef=global_coef, global_intercept=global_intercept, mu=0.0)
        assert len(intercept.shape) == 1
        if n_classes == 2:
            expected_len = 1
        else:
            expected_len = n_classes
        assert len(intercept) == expected_len

    def test_training_improves_model(self, client):
        """Training should produce a model with different weights than initial global."""
        n_classes = 2
        global_coef = np.zeros((n_classes, N_FEATURES))
        global_intercept = np.zeros(n_classes)
        coef, intercept = client.train_local(global_coef=global_coef, global_intercept=global_intercept, mu=0.0)
        assert not np.allclose(coef, 0)

    def test_train_with_nonzero_mu(self, sample_data):
        """Client can train with proximal regularization (mu > 0)."""
        x, y = sample_data
        test_client = Client(client_id=0, x=x, y=y)
        n_classes = 2
        global_coef = np.zeros((n_classes, N_FEATURES))
        global_intercept = np.zeros(n_classes)
        coef, intercept = test_client.train_local(global_coef=global_coef, global_intercept=global_intercept, mu=0.1)
        assert coef is not None
        assert intercept is not None
        assert not np.allclose(coef, 0)

    def test_train_with_empty_data_returns_none(self, sample_data):
        """Client with empty data returns (None, None) from train_local."""
        x, y = sample_data
        empty_client = Client(client_id=0, x=np.empty((0, N_FEATURES)), y=np.array([]))
        n_classes = 2
        global_coef = np.zeros((n_classes, N_FEATURES))
        global_intercept = np.zeros(n_classes)
        coef, intercept = empty_client.train_local(global_coef=global_coef, global_intercept=global_intercept, mu=0.0)
        assert coef is None
        assert intercept is None

    def test_multiple_trains_produce_different_models(self, sample_data):
        """Multiple training calls with different global models and mu > 0 yield different results
        and the interpolation is correctly applied: (1-mu)*trained + mu*global."""
        x, y = sample_data
        test_client = Client(client_id=0, x=x, y=y)
        n_classes = len(np.unique(y))
        mu = 0.3
        global_coef1 = np.zeros((n_classes, N_FEATURES))
        global_intercept1 = np.zeros(n_classes)
        coef1, intercept1 = test_client.train_local(global_coef=global_coef1, global_intercept=global_intercept1, mu=mu)
        global_coef2 = np.ones((n_classes, N_FEATURES)) * 0.5
        global_intercept2 = np.ones(n_classes) * 0.1
        coef2, intercept2 = test_client.train_local(global_coef=global_coef2, global_intercept=global_intercept2, mu=mu)
        assert not np.array_equal(coef1, coef2)
        assert not np.array_equal(intercept1, intercept2)
        gc0 = np.zeros((n_classes, N_FEATURES))
        gi0 = np.zeros(n_classes)
        coef_mu0, intercept_mu0 = test_client.train_local(global_coef=gc0, global_intercept=gi0, mu=0.0)
        assert not np.array_equal(coef_mu0, coef1)
        assert not np.array_equal(intercept_mu0, intercept1)
        gc1 = np.full((n_classes, N_FEATURES), 0.42)
        gi1 = np.full(n_classes, 0.13)
        coef_mu1, intercept_mu1 = test_client.train_local(global_coef=gc1, global_intercept=gi1, mu=1.0)
        assert np.allclose(coef_mu1, gc1, atol=1e-10)
        assert np.allclose(intercept_mu1, gi1, atol=1e-10)
        trained_coef = (coef1 - mu * global_coef1) / (1 - mu)
        trained_intercept = (intercept1 - mu * global_intercept1) / (1 - mu)
        coef_trained_check, _ = test_client.train_local(global_coef=global_coef1, global_intercept=global_intercept1, mu=0.0)
        assert np.allclose(trained_coef, coef_trained_check, atol=1e-10)
        assert np.allclose(trained_intercept, intercept_mu0, atol=1e-10)

    def test_proximal_reduces_drift(self, sample_data):
        """FedProx proximal term (mu>0) should pull the result closer to global
        compared to mu=0 (FedAvg)."""
        x, y = sample_data
        test_client = Client(client_id=0, x=x, y=y)
        n_classes = len(np.unique(y))
        global_coef = np.full((n_classes, N_FEATURES), 0.25)
        global_intercept = np.full(n_classes, 0.1)
        coef_avg, intercept_avg = test_client.train_local(global_coef=global_coef, global_intercept=global_intercept, mu=0.0)
        coef_prox, intercept_prox = test_client.train_local(global_coef=global_coef, global_intercept=global_intercept, mu=0.5)
        dist_avg_to_global = np.linalg.norm(coef_avg - global_coef)
        dist_prox_to_global = np.linalg.norm(coef_prox - global_coef)
        assert dist_prox_to_global < dist_avg_to_global
        dist_int_avg = np.linalg.norm(intercept_avg - global_intercept)
        dist_int_prox = np.linalg.norm(intercept_prox - global_intercept)
        assert dist_int_prox < dist_int_avg

    def test_multiclass_coefficient_shape(self, multi_class_data):
        """For multi-class data, coefficient shape is [n_classes, n_features] and intercept is [n_classes]."""
        x, y = multi_class_data
        test_client = Client(client_id=0, x=x, y=y)
        n_classes = len(np.unique(y))
        assert n_classes == 3
        global_coef = np.zeros((n_classes, N_FEATURES))
        global_intercept = np.zeros(n_classes)
        coef, intercept = test_client.train_local(global_coef=global_coef, global_intercept=global_intercept, mu=0.0)
        assert coef.shape == (n_classes, N_FEATURES)
        assert intercept.shape == (n_classes,)
