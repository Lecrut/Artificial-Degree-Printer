import numpy as np
import pytest
from model import LocalModel

@pytest.fixture
def model():
    return LocalModel()

@pytest.fixture
def binary_data():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(100, 3))
    y = (x[:, 0] > 0).astype(int)
    return (x, y)

@pytest.fixture
def multiclass_data():
    rng = np.random.default_rng(1)
    x = rng.normal(size=(120, 4))
    y = np.argmax(x[:, :3] + rng.normal(scale=0.3, size=(120, 3)), axis=1).astype(int)
    return (x, y)

@pytest.fixture
def trained_binary(model, binary_data):
    x, y = binary_data
    model.train(x, y)
    return model

@pytest.fixture
def trained_multiclass(model, multiclass_data):
    x, y = multiclass_data
    model.train(x, y)
    return model

def test_initial_model_is_none(model):
    assert model.model is None

def test_get_weights_unfitted_returns_none(model):
    assert model.get_weights() is None

def test_get_parameters_unfitted_returns_none_tuple(model):
    result = model.get_parameters()
    assert result == (None, None)

def test_predict_unfitted_returns_zeros(model):
    x = np.random.default_rng(2).normal(size=(10, 3))
    result = model.predict(x)
    assert isinstance(result, np.ndarray)
    assert result.shape == (10,)
    assert np.all(result == 0)

def test_train_returns_self(model, binary_data):
    x, y = binary_data
    result = model.train(x, y)
    assert result is model

def test_train_sets_model_attribute(model, binary_data):
    x, y = binary_data
    model.train(x, y)
    assert model.model is not None

def test_train_sets_model_to_none_on_single_class(model):
    rng = np.random.default_rng(3)
    x = rng.normal(size=(50, 3))
    y = np.ones(50, dtype=int)
    model.train(x, y)
    assert model.model is None

def test_train_sets_model_to_none_on_empty_data(model):
    x = np.empty((0, 3))
    y = np.empty(0, dtype=int)
    model.train(x, y)
    assert model.model is None

def test_predict_returns_correct_shape(trained_binary, binary_data):
    x, _ = binary_data
    result = trained_binary.predict(x)
    assert isinstance(result, np.ndarray)
    assert result.shape == (len(x),)

def test_predict_improves_over_random(trained_binary, binary_data):
    x, y = binary_data
    predictions = trained_binary.predict(x)
    accuracy = np.mean(predictions == y)
    assert accuracy > 0.85

def test_predict_with_multiclass(trained_multiclass, multiclass_data):
    x, y = multiclass_data
    predictions = trained_multiclass.predict(x)
    assert predictions.shape == (len(x),)
    accuracy = np.mean(predictions == y)
    assert accuracy > 0.85

def test_predict_unfitted_zeros(model):
    x = np.random.default_rng(4).normal(size=(5, 3))
    result = model.predict(x)
    assert np.all(result == 0)

def test_get_weights_returns_2d_array(trained_binary):
    w = trained_binary.get_weights()
    assert isinstance(w, np.ndarray)
    assert w.ndim == 2
    assert w.shape[1] == 3

def test_get_weights_multiclass_shape(trained_multiclass):
    w = trained_multiclass.get_weights()
    assert w.ndim == 2
    assert w.shape[1] == 4

def test_get_weights_none_when_unfitted(model):
    assert model.get_weights() is None

def test_get_parameters_returns_tuple(trained_binary):
    result = trained_binary.get_parameters()
    assert isinstance(result, tuple)
    assert len(result) == 2

def test_get_parameters_coef_shape(trained_binary):
    coef, _ = trained_binary.get_parameters()
    assert isinstance(coef, np.ndarray)
    assert coef.ndim == 2
    assert coef.shape[1] == 3

def test_get_parameters_intercept_shape_binary(trained_binary):
    _, intercept = trained_binary.get_parameters()
    assert isinstance(intercept, np.ndarray)
    assert intercept.ndim == 1

def test_get_parameters_intercept_shape_multiclass(trained_multiclass, multiclass_data):
    _, y = multiclass_data
    n_classes = len(np.unique(y))
    _, intercept = trained_multiclass.get_parameters()
    assert isinstance(intercept, np.ndarray)
    assert intercept.ndim == 1
    assert intercept.shape[0] == n_classes

def test_get_parameters_none_tuple_unfitted(model):
    assert model.get_parameters() == (None, None)

def test_set_parameters_roundtrip(model):
    rng = np.random.default_rng(5)
    coef = rng.normal(size=(2, 3))
    intercept = rng.normal(size=(2,))
    model.set_parameters(coef, intercept)
    retrieved_coef, retrieved_intercept = model.get_parameters()
    assert np.allclose(retrieved_coef, coef)
    assert np.allclose(retrieved_intercept, intercept)

def test_set_parameters_on_fresh_model(model):
    rng = np.random.default_rng(6)
    n_classes, n_features = (3, 4)
    coef = rng.normal(size=(n_classes, n_features))
    intercept = rng.normal(size=(n_classes,))
    model.set_parameters(coef, intercept)
    assert model.model is not None

def test_set_parameters_enables_prediction(model):
    rng = np.random.default_rng(7)
    n_features = 2
    x = rng.normal(size=(20, n_features))
    coef = np.array([[1.0, 2.0], [-1.0, -2.0]])
    intercept = np.array([0.0, 0.0])
    model.set_parameters(coef, intercept)
    result = model.predict(x)
    assert result.shape == (20,)
    scores = x @ coef.T + intercept
    expected_labels = np.argmax(scores, axis=1)
    assert np.array_equal(result, expected_labels)

def test_set_parameters_overwrites_previous(model, binary_data):
    x, y = binary_data
    model.train(x, y)
    rng = np.random.default_rng(8)
    coef = rng.normal(size=(2, 3))
    intercept = rng.normal(size=(2,))
    model.set_parameters(coef, intercept)
    retrieved_coef, retrieved_intercept = model.get_parameters()
    assert np.allclose(retrieved_coef, coef)
    assert np.allclose(retrieved_intercept, intercept)

def test_trained_model_differs_from_zero(trained_binary):
    w = trained_binary.get_weights()
    assert not np.allclose(w, 0)

def test_multiclass_get_parameters_shapes(trained_multiclass, multiclass_data):
    x, y = multiclass_data
    n_classes = len(np.unique(y))
    coef, intercept = trained_multiclass.get_parameters()
    assert coef.shape == (n_classes, x.shape[1])
    assert intercept.shape == (n_classes,)
