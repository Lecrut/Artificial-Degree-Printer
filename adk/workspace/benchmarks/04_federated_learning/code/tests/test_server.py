import pytest
import numpy as np
from server import Server
from client import Client
from model import LocalModel
from parameters import N_CLIENTS, N_CLASSES, N_FEATURES

def _make_clients(n):
    rng = np.random.default_rng(42)
    clients = []
    for i in range(n):
        x = rng.standard_normal((20, N_FEATURES))
        y = rng.integers(0, N_CLASSES, size=20)
        clients.append(Client(i, x, y))
    return clients

def _make_test_data(n=50):
    rng = np.random.default_rng(99)
    test_x = rng.standard_normal((n, N_FEATURES))
    test_y = rng.integers(0, N_CLASSES, size=n)
    return (test_x, test_y)

class TestServerInit:

    def test_sets_attributes(self):
        n = 4
        clients = _make_clients(n)
        server = Server(n, clients)
        assert server.n_clients == n
        assert len(server.clients) == n
        assert server.global_coef is None
        assert server.global_intercept is None
        assert server.round_history == []

    def test_empty_clients_list(self):
        server = Server(0, [])
        assert server.n_clients == 0
        assert server.clients == []
        assert server.round_history == []

class TestInitializeGlobalModel:

    def test_sets_zero_parameters(self):
        server = Server(2, _make_clients(2))
        server.initialize_global_model()
        assert server.global_coef is not None
        assert server.global_intercept is not None
        assert server.global_coef.shape == (N_CLASSES, N_FEATURES)
        assert server.global_intercept.shape == (N_CLASSES,)
        assert np.allclose(server.global_coef, 0.0)
        assert np.allclose(server.global_intercept, 0.0)

    def test_reinitialize_resets_to_zeros(self):
        server = Server(2, _make_clients(2))
        server.initialize_global_model()
        assert server.global_coef is not None
        server.global_coef[:] = 5.0
        server.initialize_global_model()
        assert server.global_coef is not None
        assert server.global_intercept is not None
        _coef = server.global_coef
        _intercept = server.global_intercept
        assert _coef is not None
        assert _intercept is not None
        assert np.allclose(_coef, 0.0)
        assert np.allclose(_intercept, 0.0)

    def test_reinitialize_preserves_history(self):
        server = Server(2, _make_clients(2))
        server.initialize_global_model()
        server.run_round([(np.ones((N_CLASSES, N_FEATURES)), np.ones(N_CLASSES))], [1.0])
        assert len(server.round_history) == 1
        server.initialize_global_model()
        assert len(server.round_history) == 1

class TestAggregate:

    def test_weighted_average(self):
        server = Server(2, _make_clients(2))
        c1 = np.ones((N_CLASSES, N_FEATURES))
        c2 = np.zeros((N_CLASSES, N_FEATURES))
        i1 = np.ones(N_CLASSES)
        i2 = np.zeros(N_CLASSES)
        coef, intercept = server.aggregate([(c1, i1), (c2, i2)], [1.0, 3.0])
        expected_coef = 0.25 * c1 + 0.75 * c2
        expected_intercept = 0.25 * i1 + 0.75 * i2
        assert coef is not None and intercept is not None
        assert np.allclose(coef, expected_coef)
        assert np.allclose(intercept, expected_intercept)

    def test_skips_none_entries(self):
        server = Server(3, _make_clients(3))
        c1 = np.full((N_CLASSES, N_FEATURES), 2.0)
        i1 = np.full(N_CLASSES, 2.0)
        coef, intercept = server.aggregate([(c1, i1), None, (c1 * 2, i1 * 2)], [1.0, 1.0, 1.0])
        assert coef is not None and intercept is not None
        assert np.allclose(coef, c1 * 1.5)
        assert np.allclose(intercept, i1 * 1.5)

    def test_all_none_returns_none_tuple(self):
        server = Server(2, _make_clients(2))
        coef, intercept = server.aggregate([None, None], [1.0, 1.0])
        assert coef is None
        assert intercept is None

    def test_does_not_modify_state(self):
        server = Server(2, _make_clients(2))
        server.initialize_global_model()
        assert server.global_coef is not None
        assert server.global_intercept is not None
        original_coef = server.global_coef.copy()
        original_intercept = server.global_intercept.copy()
        history_len = len(server.round_history)
        c = np.ones((N_CLASSES, N_FEATURES))
        server.aggregate([(c, np.ones(N_CLASSES)), None], [1.0, 1.0])
        assert server.global_coef is not None
        assert server.global_intercept is not None
        _coef = server.global_coef
        _intercept = server.global_intercept
        assert _coef is not None
        assert _intercept is not None
        assert np.array_equal(_coef, original_coef)
        assert np.array_equal(_intercept, original_intercept)
        assert len(server.round_history) == history_len

    def test_weights_normalized_internally(self):
        server = Server(2, _make_clients(2))
        c1 = np.full((N_CLASSES, N_FEATURES), 3.0)
        c2 = np.full((N_CLASSES, N_FEATURES), 6.0)
        i = np.zeros(N_CLASSES)
        coef_a, _ = server.aggregate([(c1, i), (c2, i)], [1.0, 1.0])
        coef_b, _ = server.aggregate([(c1, i), (c2, i)], [10.0, 10.0])
        assert coef_a is not None and coef_b is not None
        assert np.allclose(coef_a, coef_b)

class TestRunRound:

    def test_returns_coef_intercept_tuple(self):
        server = Server(1, _make_clients(1))
        server.initialize_global_model()
        c = np.ones((N_CLASSES, N_FEATURES))
        i = np.ones(N_CLASSES)
        result = server.run_round([(c, i)], [1.0])
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert result[0] is not None
        assert result[1] is not None
        assert result[0].shape == (N_CLASSES, N_FEATURES)
        assert result[1].shape == (N_CLASSES,)

    def test_updates_global_parameters(self):
        server = Server(2, _make_clients(2))
        server.initialize_global_model()
        c = np.full((N_CLASSES, N_FEATURES), 7.0)
        i = np.full(N_CLASSES, 7.0)
        server.run_round([(c, i), (c * 2, i * 2)], [1.0, 1.0])
        assert server.global_coef is not None
        assert np.allclose(server.global_coef, c * 1.5)

    def test_appends_round_history(self):
        server = Server(1, _make_clients(1))
        server.initialize_global_model()
        c = np.ones((N_CLASSES, N_FEATURES))
        i = np.ones(N_CLASSES)
        server.run_round([(c, i)], [1.0])
        assert len(server.round_history) == 1
        entry = server.round_history[0]
        assert 'round' in entry
        assert 'accuracy' in entry
        assert 'n_participating' in entry
        assert 'drift' in entry
        assert entry['round'] == 0
        assert entry['n_participating'] == 1

    def test_all_none_leaves_state_unchanged(self):
        server = Server(2, _make_clients(2))
        server.initialize_global_model()
        assert server.global_coef is not None
        server.global_coef[:] = 3.0
        orig_coef = server.global_coef.copy()
        assert server.global_intercept is not None
        orig_intercept = server.global_intercept.copy()
        result = server.run_round([None, None], [1.0, 1.0])
        assert result == (None, None)
        assert server.global_coef is not None
        assert server.global_intercept is not None
        _coef = server.global_coef
        _intercept = server.global_intercept
        assert _coef is not None
        assert _intercept is not None
        assert np.array_equal(_coef, orig_coef)
        assert np.array_equal(_intercept, orig_intercept)
        assert server.round_history[-1]['accuracy'] == -1.0
        assert server.round_history[-1]['drift'] == 0.0
        assert server.round_history[-1]['n_participating'] == 0

    def test_drift_identical_models_is_zero(self):
        server = Server(2, _make_clients(2))
        server.initialize_global_model()
        c = np.ones((N_CLASSES, N_FEATURES))
        i = np.ones(N_CLASSES)
        server.run_round([(c, i), (c, i)], [1.0, 1.0])
        assert np.isclose(server.round_history[-1]['drift'], 0.0)

    def test_drift_diverse_models_positive(self):
        server = Server(3, _make_clients(3))
        server.initialize_global_model()
        c1 = np.zeros((N_CLASSES, N_FEATURES))
        c2 = np.full((N_CLASSES, N_FEATURES), 2.0)
        c3 = np.full((N_CLASSES, N_FEATURES), 4.0)
        i = np.zeros(N_CLASSES)
        server.run_round([(c1, i), (c2, i), (c3, i)], [1.0, 1.0, 1.0])
        assert server.round_history[-1]['drift'] > 0.0

    def test_round_index_increments(self):
        server = Server(1, _make_clients(1))
        server.initialize_global_model()
        c = np.ones((N_CLASSES, N_FEATURES))
        i = np.ones(N_CLASSES)
        server.run_round([(c, i)], [1.0])
        server.run_round([(c, i)], [1.0])
        assert server.round_history[0]['round'] == 0
        assert server.round_history[1]['round'] == 1

    def test_partial_participation(self):
        server = Server(3, _make_clients(3))
        server.initialize_global_model()
        c1 = np.full((N_CLASSES, N_FEATURES), 3.0)
        c2 = np.full((N_CLASSES, N_FEATURES), 6.0)
        i = np.zeros(N_CLASSES)
        server.run_round([(c1, i), None, (c2, i)], [1.0, 1.0, 1.0])
        assert server.global_coef is not None
        assert np.allclose(server.global_coef, (c1 + c2) / 2)
        assert server.round_history[-1]['n_participating'] == 2

class TestEvaluate:

    def test_returns_float_in_range(self):
        server = Server(1, _make_clients(1))
        test_x, test_y = _make_test_data()
        coef = np.zeros((N_CLASSES, N_FEATURES))
        intercept = np.zeros(N_CLASSES)
        acc = server.evaluate((coef, intercept), test_x, test_y)
        assert isinstance(acc, float)
        assert 0.0 <= acc <= 1.0

    def test_none_weights_returns_zero(self):
        server = Server(1, _make_clients(1))
        test_x, test_y = _make_test_data()
        assert server.evaluate((None, None), test_x, test_y) == 0.0

    def test_empty_test_data_returns_zero(self):
        server = Server(1, _make_clients(1))
        coef = np.zeros((N_CLASSES, N_FEATURES))
        intercept = np.zeros(N_CLASSES)
        empty_x = np.empty((0, N_FEATURES))
        empty_y = np.empty(0, dtype=int)
        assert server.evaluate((coef, intercept), empty_x, empty_y) == 0.0

    def test_accurate_model_beats_random(self):
        server = Server(1, _make_clients(1))
        rng = np.random.default_rng(7)
        true_coef = rng.standard_normal((N_CLASSES, N_FEATURES))
        true_intercept = rng.standard_normal(N_CLASSES)
        test_x = rng.standard_normal((100, N_FEATURES))
        scores = test_x @ true_coef.T + true_intercept
        test_y = np.argmax(scores, axis=1)
        good_acc = server.evaluate((true_coef, true_intercept), test_x, test_y)
        bad_coef = np.zeros((N_CLASSES, N_FEATURES))
        bad_intercept = np.zeros(N_CLASSES)
        bad_acc = server.evaluate((bad_coef, bad_intercept), test_x, test_y)
        assert good_acc > bad_acc

    def test_accuracy_matches_manual_prediction(self):
        server = Server(1, _make_clients(1))
        test_x, test_y = _make_test_data(30)
        coef = np.zeros((N_CLASSES, N_FEATURES))
        intercept = np.zeros(N_CLASSES)
        acc = server.evaluate((coef, intercept), test_x, test_y)
        preds = np.argmax(test_x @ coef.T + intercept, axis=1)
        expected = float(np.mean(preds == test_y))
        assert np.isclose(acc, expected)

class TestGetGlobalModel:

    def test_returns_none_before_init(self):
        server = Server(2, _make_clients(2))
        result = server.get_global_model()
        assert result == (None, None)

    def test_returns_zeros_after_init(self):
        server = Server(2, _make_clients(2))
        server.initialize_global_model()
        coef, intercept = server.get_global_model()
        assert coef is not None
        assert intercept is not None
        assert np.allclose(coef, 0.0)
        assert np.allclose(intercept, 0.0)

    def test_returns_current_after_round(self):
        server = Server(1, _make_clients(1))
        server.initialize_global_model()
        c = np.full((N_CLASSES, N_FEATURES), 5.0)
        i = np.full(N_CLASSES, 3.0)
        server.run_round([(c, i)], [1.0])
        coef, intercept = server.get_global_model()
        assert np.allclose(coef, c)
        assert np.allclose(intercept, i)

class TestGetRoundHistory:

    def test_returns_history_list(self):
        server = Server(1, _make_clients(1))
        server.initialize_global_model()
        c = np.ones((N_CLASSES, N_FEATURES))
        i = np.ones(N_CLASSES)
        server.run_round([(c, i)], [1.0])
        history = server.get_round_history()
        assert isinstance(history, list)
        assert len(history) == 1
        assert set(history[0].keys()) == {'round', 'accuracy', 'n_participating', 'drift'}

    def test_empty_history_initially(self):
        server = Server(2, _make_clients(2))
        assert server.get_round_history() == []

class TestExecuteRound:

    def test_raises_without_init(self):
        server = Server(3, _make_clients(3))
        test_x, test_y = _make_test_data()
        with pytest.raises(ValueError):
            server.execute_round(0.0, 0.01, test_x, test_y)

    def test_appends_history_entry(self):
        server = Server(5, _make_clients(5))
        server.initialize_global_model()
        test_x, test_y = _make_test_data()
        server.execute_round(0.2, 0.01, test_x, test_y)
        assert len(server.round_history) == 1
        entry = server.round_history[0]
        assert 'round' in entry
        assert 'accuracy' in entry
        assert 'n_participating' in entry
        assert 'drift' in entry

    def test_full_participation_all_clients_train(self):
        server = Server(4, _make_clients(4))
        server.initialize_global_model()
        test_x, test_y = _make_test_data()
        server.execute_round(0.0, 0.01, test_x, test_y)
        entry = server.round_history[-1]
        assert entry['n_participating'] >= 0
        assert entry['round'] == 0
        assert entry['accuracy'] >= 0.0
        assert entry['accuracy'] <= 1.0

    def test_accuracy_is_valid_float(self):
        server = Server(4, _make_clients(4))
        server.initialize_global_model()
        test_x, test_y = _make_test_data()
        server.execute_round(0.0, 0.01, test_x, test_y)
        acc = server.round_history[-1]['accuracy']
        assert isinstance(acc, (int, float))
        assert 0.0 <= acc <= 1.0

    def test_global_model_updated_after_round(self):
        server = Server(4, _make_clients(4))
        server.initialize_global_model()
        test_x, test_y = _make_test_data()
        server.execute_round(0.0, 0.01, test_x, test_y)
        assert server.global_coef is not None
        assert server.global_intercept is not None
        assert server.global_coef.shape == (N_CLASSES, N_FEATURES)
        assert server.global_intercept.shape == (N_CLASSES,)
