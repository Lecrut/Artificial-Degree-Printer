import numpy as np
import pytest
from local_model import (
    LogisticModel,
    train_local,
    DEFAULT_LOCAL_EPOCHS,
    DEFAULT_LOCAL_LR,
    WEIGHTS_ROWS,
    WEIGHTS_COLS,
)
from fl_parameters import N_FEATURES


def _make_model():
    return LogisticModel(weights=np.zeros((WEIGHTS_ROWS, WEIGHTS_COLS)))


class TestConstants:
    def test_default_local_epochs_is_positive(self):
        assert DEFAULT_LOCAL_EPOCHS > 0

    def test_default_local_lr_is_positive(self):
        assert DEFAULT_LOCAL_LR > 0.0


class TestLogisticModelInit:
    def test_init_none_creates_zeros(self):
        model = _make_model()
        assert model.weights.shape == (WEIGHTS_ROWS, WEIGHTS_COLS)
        assert np.all(model.weights == 0.0)

    def test_init_provided_weights(self):
        w = np.ones((WEIGHTS_ROWS, WEIGHTS_COLS))
        model = LogisticModel(weights=w)
        assert model.weights.shape == (WEIGHTS_ROWS, WEIGHTS_COLS)
        assert np.array_equal(model.weights, w)

    def test_init_copies_weights(self):
        w = np.zeros((WEIGHTS_ROWS, WEIGHTS_COLS))
        model = LogisticModel(weights=w)
        w[0, 0] = 99.0
        assert model.weights[0, 0] != 99.0

    def test_init_dtype_float64(self):
        model = _make_model()
        assert model.weights.dtype == np.float64


class TestForward:
    def test_forward_shape(self):
        model = _make_model()
        X = np.random.default_rng(0).standard_normal((10, N_FEATURES))
        logits = model.forward(X)
        assert logits.shape == (10, WEIGHTS_COLS)

    def test_forward_zeros_returns_zeros(self):
        model = _make_model()
        X = np.arange(1.0, N_FEATURES + 1.0, dtype=np.float64).reshape(1, N_FEATURES)
        logits = model.forward(X)
        assert np.allclose(logits, 0.0)

    def test_forward_bias_row_used(self):
        w = np.zeros((WEIGHTS_ROWS, WEIGHTS_COLS))
        w[-1, 0] = 5.0
        model = LogisticModel(weights=w)
        X = np.zeros((1, N_FEATURES))
        logits = model.forward(X)
        assert logits[0, 0] == pytest.approx(5.0)
        assert logits[0, 1] == pytest.approx(0.0)

    def test_forward_empty_X(self):
        model = _make_model()
        X = np.empty((0, N_FEATURES))
        logits = model.forward(X)
        assert logits.shape == (0, WEIGHTS_COLS)

    def test_forward_nonzero_weights(self):
        w = np.zeros((WEIGHTS_ROWS, WEIGHTS_COLS))
        w[0, 0] = 2.0
        model = LogisticModel(weights=w)
        X = np.zeros((1, N_FEATURES))
        X[0, 0] = 1.0
        logits = model.forward(X)
        assert logits[0, 0] == pytest.approx(2.0)


class TestPredict:
    def test_predict_shape(self):
        model = _make_model()
        X = np.random.default_rng(1).standard_normal((7, N_FEATURES))
        preds = model.predict(X)
        assert preds.shape == (7,)

    def test_predict_values_in_range(self):
        model = _make_model()
        X = np.random.default_rng(2).standard_normal((15, N_FEATURES))
        preds = model.predict(X)
        assert np.all(preds >= 0)
        assert np.all(preds < WEIGHTS_COLS)

    def test_predict_zeros_returns_zeros(self):
        model = _make_model()
        X = np.random.default_rng(3).standard_normal((5, N_FEATURES))
        preds = model.predict(X)
        assert np.all(preds == 0)

    def test_predict_bias_favors_class(self):
        w = np.zeros((WEIGHTS_ROWS, WEIGHTS_COLS))
        w[-1, 2] = 10.0
        model = LogisticModel(weights=w)
        X = np.random.default_rng(4).standard_normal((6, N_FEATURES))
        preds = model.predict(X)
        assert np.all(preds == 2)

    def test_predict_ties_lowest_index(self):
        w = np.zeros((WEIGHTS_ROWS, WEIGHTS_COLS))
        w[-1, 0] = 1.0
        w[-1, 1] = 1.0
        model = LogisticModel(weights=w)
        X = np.zeros((3, N_FEATURES))
        preds = model.predict(X)
        assert np.all(preds == 0)


class TestLoss:
    def test_loss_empty_returns_zero(self):
        model = _make_model()
        X = np.empty((0, N_FEATURES))
        y = np.empty(0, dtype=int)
        assert model.loss(X, y) == 0.0

    def test_loss_positive(self):
        model = _make_model()
        rng = np.random.default_rng(5)
        X = rng.standard_normal((10, N_FEATURES))
        y = rng.integers(0, 3, size=10)
        assert model.loss(X, y) > 0.0

    def test_loss_nonzero_weights_higher(self):
        w = np.zeros((WEIGHTS_ROWS, WEIGHTS_COLS))
        w[0, 0] = 10.0
        w[0, 1] = -10.0
        model_correct = LogisticModel(weights=w)
        model_zeros = _make_model()
        rng = np.random.default_rng(6)
        X = rng.standard_normal((20, N_FEATURES))
        y = rng.integers(0, 3, size=20)
        assert model_correct.loss(X, y) > model_zeros.loss(X, y)

    def test_loss_explicit_weights_arg(self):
        model = _make_model()
        w_alt = np.ones((WEIGHTS_ROWS, WEIGHTS_COLS))
        rng = np.random.default_rng(7)
        X = rng.standard_normal((10, N_FEATURES))
        y = rng.integers(0, 3, size=10)
        loss_alt = model.loss(X, y, weights=w_alt)
        assert isinstance(loss_alt, float)
        assert loss_alt > 0.0


class TestTrainLocal:
    def test_train_local_updates_weights(self):
        model = _make_model()
        rng = np.random.default_rng(8)
        X = rng.standard_normal((30, N_FEATURES))
        y = rng.integers(0, 3, size=30)
        original = model.weights.copy()
        result = train_local(model, X, y, local_epochs=5, lr=0.1)
        assert not np.array_equal(result, original)

    def test_train_local_returns_shape(self):
        model = _make_model()
        rng = np.random.default_rng(9)
        X = rng.standard_normal((20, N_FEATURES))
        y = rng.integers(0, 3, size=20)
        result = train_local(model, X, y, local_epochs=3, lr=0.01)
        assert result.shape == (WEIGHTS_ROWS, WEIGHTS_COLS)

    def test_train_local_empty_X(self):
        model = _make_model()
        X = np.empty((0, N_FEATURES))
        y = np.empty(0, dtype=int)
        original = model.weights.copy()
        result = train_local(model, X, y)
        assert np.array_equal(result, original)

    def test_train_local_mu_zero_reduces_to_fedavg(self):
        model = _make_model()
        rng = np.random.default_rng(10)
        X = rng.standard_normal((20, N_FEATURES))
        y = rng.integers(0, 3, size=20)
        result_mu0 = train_local(model, X, y, local_epochs=2, lr=0.05, mu=0.0)
        assert not np.all(result_mu0 == 0.0)

    def test_train_local_proximal_term_pulls_toward_global(self):
        rng = np.random.default_rng(11)
        X = rng.standard_normal((20, N_FEATURES))
        y = rng.integers(0, 3, size=20)
        w_global = np.ones((WEIGHTS_ROWS, WEIGHTS_COLS)) * 2.0
        model_mu = _make_model()
        result_prox = train_local(
            model_mu, X, y, local_epochs=5, lr=0.1,
            global_weights=w_global, mu=1.0
        )
        model_no_prox = _make_model()
        result_no_prox = train_local(
            model_no_prox, X, y, local_epochs=5, lr=0.1,
            global_weights=w_global, mu=0.0
        )
        dist_prox = np.linalg.norm(result_prox - w_global)
        dist_no_prox = np.linalg.norm(result_no_prox - w_global)
        assert dist_prox < dist_no_prox

    def test_train_local_updates_model_in_place(self):
        model = _make_model()
        rng = np.random.default_rng(12)
        X = rng.standard_normal((15, N_FEATURES))
        y = rng.integers(0, 3, size=15)
        result = train_local(model, X, y, local_epochs=3, lr=0.05)
        assert np.array_equal(model.weights, result)
