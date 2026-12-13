"""Unit tests for logistic_model.LogisticRegressionModel."""
import pytest
import numpy as np
import torch

from logistic_model import LogisticRegressionModel

N_FEATURES = 4
N_CLASSES = 3
N_SAMPLES = 60
EPOCHS = 30
LR = 0.05
SEED = 42


@pytest.fixture
def model():
    return LogisticRegressionModel(n_features=N_FEATURES, n_classes=N_CLASSES)


@pytest.fixture
def linearly_separable_data():
    rng = np.random.default_rng(SEED)
    n_per_class = N_SAMPLES // N_CLASSES
    X_parts = []
    y_parts = []
    for cls in range(N_CLASSES):
        center = np.zeros(N_FEATURES)
        center[cls % N_FEATURES] = 3.0
        X_cls = rng.normal(loc=center, scale=0.5, size=(n_per_class, N_FEATURES))
        X_parts.append(X_cls)
        y_parts.append(np.full(n_per_class, cls, dtype=np.int64))
    X = np.concatenate(X_parts, axis=0)
    y = np.concatenate(y_parts, axis=0)
    return torch.tensor(X, dtype=torch.float32), torch.tensor(y, dtype=torch.long)


class TestInit:

    def test_stores_model_attribute(self, model):
        assert isinstance(model.model, torch.nn.Module)

    def test_model_is_linear_layer(self, model):
        assert isinstance(model.model, torch.nn.Linear)

    def test_model_dimensions(self, model):
        assert model.model.in_features == N_FEATURES
        assert model.model.out_features == N_CLASSES

    def test_init_with_different_dims(self):
        m = LogisticRegressionModel(n_features=10, n_classes=5)
        assert isinstance(m.model, torch.nn.Module)
        assert isinstance(m.model, torch.nn.Linear)
        assert m.model.in_features == 10
        assert m.model.out_features == 5


class TestTrainLocal:

    def test_returns_dict_with_correct_keys(self, model, linearly_separable_data):
        X, y = linearly_separable_data
        result = model.train_local(X, y, epochs=EPOCHS, lr=LR, seed=SEED)
        assert isinstance(result, dict)
        assert 'weights' in result
        assert 'n_samples' in result

    def test_n_samples_equals_input_size(self, model, linearly_separable_data):
        X, y = linearly_separable_data
        result = model.train_local(X, y, epochs=EPOCHS, lr=LR, seed=SEED)
        assert result['n_samples'] == X.shape[0]

    def test_weights_contain_expected_keys(self, model, linearly_separable_data):
        X, y = linearly_separable_data
        result = model.train_local(X, y, epochs=EPOCHS, lr=LR, seed=SEED)
        assert 'weight' in result['weights']
        assert 'bias' in result['weights']

    def test_weights_are_tensors(self, model, linearly_separable_data):
        X, y = linearly_separable_data
        result = model.train_local(X, y, epochs=EPOCHS, lr=LR, seed=SEED)
        for key in result['weights']:
            assert isinstance(result['weights'][key], torch.Tensor)

    def test_determinism_with_same_seed(self, linearly_separable_data):
        X, y = linearly_separable_data
        m1 = LogisticRegressionModel(n_features=N_FEATURES, n_classes=N_CLASSES)
        r1 = m1.train_local(X, y, epochs=EPOCHS, lr=LR, seed=SEED)
        m2 = LogisticRegressionModel(n_features=N_FEATURES, n_classes=N_CLASSES)
        torch.manual_seed(SEED)
        r2 = m2.train_local(X, y, epochs=EPOCHS, lr=LR, seed=SEED)
        for k in r1['weights']:
            assert torch.allclose(r1['weights'][k], r2['weights'][k])

    def test_weights_differ_from_initial(self, model, linearly_separable_data):
        X, y = linearly_separable_data
        init_w = model.model.weight.data.clone()
        result = model.train_local(X, y, epochs=EPOCHS, lr=LR, seed=SEED)
        trained_w = result['weights']['weight']
        assert not torch.allclose(init_w, trained_w)


class TestEvaluate:

    def test_returns_float(self, model, linearly_separable_data):
        X, y = linearly_separable_data
        acc = model.evaluate(X, y)
        assert isinstance(acc, float)

    def test_accuracy_in_range(self, model, linearly_separable_data):
        X, y = linearly_separable_data
        acc = model.evaluate(X, y)
        assert 0.0 <= acc <= 1.0

    def test_empty_input_returns_zero(self, model):
        X = torch.empty(0, N_FEATURES, dtype=torch.float32)
        y = torch.empty(0, dtype=torch.long)
        assert model.evaluate(X, y) == 0.0

    def test_does_not_modify_model(self, model, linearly_separable_data):
        X, y = linearly_separable_data
        w_before = model.model.weight.data.clone()
        model.evaluate(X, y)
        w_after = model.model.weight.data.clone()
        assert torch.equal(w_before, w_after)

    def test_accuracy_improves_after_training(self, model, linearly_separable_data):
        X, y = linearly_separable_data
        acc_before = model.evaluate(X, y)
        model.train_local(X, y, epochs=EPOCHS, lr=LR, seed=SEED)
        acc_after = model.evaluate(X, y)
        assert acc_after > acc_before
