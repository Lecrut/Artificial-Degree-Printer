import numpy as np
import pytest
from server import aggregate_models, select_active_clients, evaluate_global, MIN_SAMPLE_WEIGHT
from model import LogisticRegression

N_FEATURES = 5
N_CLASSES = 3


class TestAggregateModels:
    def test_weighted_average_two_clients(self):
        client_data = {
            0: {'X': np.zeros((2, N_FEATURES)), 'y': np.array([0, 1]), 'n_samples': 3},
            1: {'X': np.zeros((3, N_FEATURES)), 'y': np.array([2, 0, 1]), 'n_samples': 1},
        }
        client_models = {
            0: {'W': np.ones((N_CLASSES, N_FEATURES)), 'b': np.array([1.0, 2.0, 3.0])},
            1: {'W': np.zeros((N_CLASSES, N_FEATURES)), 'b': np.array([0.0, 0.0, 0.0])},
        }
        result = aggregate_models(client_models, client_data)
        assert set(result.keys()) == {'W', 'b'}
        expected_W = 0.75 * np.ones((N_CLASSES, N_FEATURES))
        expected_b = np.array([0.75, 1.5, 2.25])
        assert np.allclose(result['W'], expected_W)
        assert np.allclose(result['b'], expected_b)

    def test_equal_weights_simple_average(self):
        client_data = {
            0: {'X': np.zeros((1, N_FEATURES)), 'y': np.array([0]), 'n_samples': 10},
            1: {'X': np.zeros((1, N_FEATURES)), 'y': np.array([0]), 'n_samples': 10},
        }
        w0 = np.full((N_CLASSES, N_FEATURES), 2.0)
        w1 = np.full((N_CLASSES, N_FEATURES), 4.0)
        client_models = {
            0: {'W': w0, 'b': np.zeros(N_CLASSES)},
            1: {'W': w1, 'b': np.full(N_CLASSES, 6.0)},
        }
        result = aggregate_models(client_models, client_data)
        expected_W = np.full((N_CLASSES, N_FEATURES), 3.0)
        expected_b = np.full(N_CLASSES, 3.0)
        assert np.allclose(result['W'], expected_W)
        assert np.allclose(result['b'], expected_b)

    def test_output_shape_matches_input(self):
        client_data = {
            0: {'X': np.zeros((1, N_FEATURES)), 'y': np.array([0]), 'n_samples': 5},
        }
        client_models = {
            0: {'W': np.zeros((N_CLASSES, N_FEATURES)), 'b': np.zeros(N_CLASSES)},
        }
        result = aggregate_models(client_models, client_data)
        assert result['W'].shape == (N_CLASSES, N_FEATURES)
        assert result['b'].shape == (N_CLASSES,)

    def test_raises_on_empty_intersection(self):
        client_models = {
            0: {'W': np.zeros((N_CLASSES, N_FEATURES)), 'b': np.zeros(N_CLASSES)},
        }
        client_data = {
            1: {'X': np.zeros((1, N_FEATURES)), 'y': np.array([0]), 'n_samples': 5},
        }
        with pytest.raises(ValueError):
            aggregate_models(client_models, client_data)

    def test_single_client_returns_its_params(self):
        W = np.random.default_rng(42).standard_normal((N_CLASSES, N_FEATURES))
        b = np.random.default_rng(43).standard_normal(N_CLASSES)
        client_data = {
            0: {'X': np.zeros((1, N_FEATURES)), 'y': np.array([0]), 'n_samples': 10},
        }
        client_models = {
            0: {'W': W, 'b': b},
        }
        result = aggregate_models(client_models, client_data)
        assert np.allclose(result['W'], W)
        assert np.allclose(result['b'], b)


class TestSelectActiveClients:
    def test_zero_fraction_returns_all(self):
        all_clients = [0, 1, 2, 3, 4]
        rng = np.random.default_rng(10)
        result = select_active_clients(all_clients, 0.0, rng)
        assert result == all_clients
        assert result is not all_clients

    def test_full_fraction_returns_empty(self):
        all_clients = [0, 1, 2, 3, 4]
        rng = np.random.default_rng(11)
        result = select_active_clients(all_clients, 1.0, rng)
        assert result == []

    def test_partial_fraction_count(self):
        all_clients = list(range(10))
        rng = np.random.default_rng(12)
        result = select_active_clients(all_clients, 0.2, rng)
        assert len(result) == 8
        assert set(result).issubset(set(all_clients))
        assert len(set(result)) == len(result)

    def test_determinism_same_seed(self):
        all_clients = list(range(10))
        r1 = np.random.default_rng(99)
        r2 = np.random.default_rng(99)
        res1 = select_active_clients(all_clients, 0.3, r1)
        res2 = select_active_clients(all_clients, 0.3, r2)
        assert res1 == res2

    def test_preserves_original_order(self):
        all_clients = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        rng = np.random.default_rng(20)
        result = select_active_clients(all_clients, 0.4, rng)
        expected_order = [c for c in all_clients if c in set(result)]
        assert result == expected_order

    def test_empty_all_clients(self):
        rng = np.random.default_rng(21)
        result = select_active_clients([], 0.5, rng)
        assert result == []


class TestEvaluateGlobal:
    def test_keys_and_types(self):
        rng = np.random.default_rng(42)
        model = LogisticRegression(N_FEATURES, N_CLASSES)
        X_test = rng.standard_normal((50, N_FEATURES))
        y_test = rng.integers(0, N_CLASSES, size=50)
        test_data = {'X': X_test, 'y': y_test}
        result = evaluate_global(model, test_data)
        assert set(result.keys()) == {'accuracy', 'loss'}
        assert isinstance(result['accuracy'], float)
        assert isinstance(result['loss'], float)

    def test_accuracy_range(self):
        rng = np.random.default_rng(43)
        model = LogisticRegression(N_FEATURES, N_CLASSES)
        X_test = rng.standard_normal((100, N_FEATURES))
        y_test = rng.integers(0, N_CLASSES, size=100)
        test_data = {'X': X_test, 'y': y_test}
        result = evaluate_global(model, test_data)
        assert 0.0 <= result['accuracy'] <= 1.0

    def test_loss_nonnegative(self):
        rng = np.random.default_rng(44)
        model = LogisticRegression(N_FEATURES, N_CLASSES)
        X_test = rng.standard_normal((80, N_FEATURES))
        y_test = rng.integers(0, N_CLASSES, size=80)
        test_data = {'X': X_test, 'y': y_test}
        result = evaluate_global(model, test_data)
        assert result['loss'] >= 0.0

    def test_consistency_with_model_methods(self):
        rng = np.random.default_rng(45)
        model = LogisticRegression(N_FEATURES, N_CLASSES)
        X_test = rng.standard_normal((60, N_FEATURES))
        y_test = rng.integers(0, N_CLASSES, size=60)
        test_data = {'X': X_test, 'y': y_test}
        result = evaluate_global(model, test_data)
        assert np.isclose(result['accuracy'], model.accuracy(X_test, y_test))
        assert np.isclose(result['loss'], model.loss(X_test, y_test))

    def test_empty_test_data(self):
        model = LogisticRegression(N_FEATURES, N_CLASSES)
        test_data = {'X': np.empty((0, N_FEATURES)), 'y': np.empty((0,), dtype=int)}
        result = evaluate_global(model, test_data)
        assert result['accuracy'] == 0.0
        assert result['loss'] == float('inf')

    def test_trained_model_beats_untrained(self):
        rng = np.random.default_rng(46)
        n_samples = 200
        X_train = rng.standard_normal((n_samples, N_FEATURES))
        true_W = rng.standard_normal((N_CLASSES, N_FEATURES))
        logits = X_train @ true_W.T
        y_train = np.argmax(logits, axis=1).astype(int)
        X_test = rng.standard_normal((100, N_FEATURES))
        y_test = np.argmax(X_test @ true_W.T, axis=1).astype(int)
        test_data = {'X': X_test, 'y': y_test}
        untrained = LogisticRegression(N_FEATURES, N_CLASSES)
        untrained_result = evaluate_global(untrained, test_data)
        trained = LogisticRegression(N_FEATURES, N_CLASSES)
        trained.W = true_W.copy()
        trained.b = np.zeros(N_CLASSES)
        trained_result = evaluate_global(trained, test_data)
        assert trained_result['accuracy'] > untrained_result['accuracy']
        assert trained_result['loss'] < untrained_result['loss']
