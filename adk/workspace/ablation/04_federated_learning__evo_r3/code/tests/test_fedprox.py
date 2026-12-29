import pytest
import numpy as np
from model import LogisticRegression
from fedprox import train_fedprox
from parameters import DRIFT_THRESHOLD, MU_ADJUSTMENT_FACTOR, MU_MAX, CONVERGENCE_THRESHOLD

def _make_model(n_features: int=4, n_classes: int=3) -> LogisticRegression:
    """Return a fresh LogisticRegression with deterministic initial weights."""
    np.random.seed(0)
    return LogisticRegression(n_features, n_classes)

def _make_client_data(n_clients: int, n_samples_per_client: int=40, n_features: int=4, n_classes: int=3) -> dict:
    """Build a client_data dict matching the FedProx interface schema:
    {int_client_index: {'X': ndarray, 'y': ndarray}}
    """
    rng = np.random.default_rng(7)
    class_means = np.eye(n_classes, n_features) * 3.0
    clients: dict = {}
    for cid in range(n_clients):
        n = n_samples_per_client
        y = np.tile(np.arange(n_classes), n // n_classes + 1)[:n]
        X = class_means[y] + rng.normal(0.0, 0.4, size=(n, n_features))
        clients[cid] = {'X': X, 'y': y}
    return clients

def _make_test_data(n_samples: int=60, n_features: int=4, n_classes: int=3) -> dict:
    rng = np.random.default_rng(123)
    class_means = np.eye(n_classes, n_features) * 3.0
    y = np.tile(np.arange(n_classes), n_samples // n_classes + 1)[:n_samples]
    X = class_means[y] + rng.normal(0.0, 0.4, size=(n_samples, n_features))
    return {'X': X, 'y': y}

class TestReturnSchema:
    """Verify the exact keys and types of the dict returned by train_fedprox."""

    def test_returns_expected_keys(self) -> None:
        model = _make_model()
        client_data = _make_client_data(3)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        result = train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=5, active_clients=list(client_data.keys()), lr=0.01, mu=0.01, local_epochs=2, batch_size=16, rng=rng)
        expected_keys = {'global_accuracies', 'global_losses', 'mu_history', 'drift_history', 'convergence_round'}
        assert set(result.keys()) == expected_keys

    def test_accuracies_are_floats_in_zero_one(self) -> None:
        model = _make_model()
        client_data = _make_client_data(3)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        result = train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=5, active_clients=list(client_data.keys()), lr=0.01, mu=0.01, local_epochs=2, batch_size=16, rng=rng)
        accs = result['global_accuracies']
        assert isinstance(accs, list)
        assert len(accs) == 5
        for a in accs:
            assert isinstance(a, float)
            assert 0.0 <= a <= 1.0

    def test_losses_are_non_negative_floats(self) -> None:
        model = _make_model()
        client_data = _make_client_data(3)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        result = train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=5, active_clients=list(client_data.keys()), lr=0.01, mu=0.01, local_epochs=2, batch_size=16, rng=rng)
        losses = result['global_losses']
        assert isinstance(losses, list)
        assert len(losses) == 5
        for l in losses:
            assert isinstance(l, float)
            assert l >= 0.0

    def test_mu_history_length_and_non_negative(self) -> None:
        model = _make_model()
        client_data = _make_client_data(3)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        result = train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=6, active_clients=list(client_data.keys()), lr=0.01, mu=0.01, local_epochs=2, batch_size=16, rng=rng)
        mu_hist = result['mu_history']
        assert len(mu_hist) == 6
        for m in mu_hist:
            assert m >= 0.0

    def test_drift_history_length_and_non_negative(self) -> None:
        model = _make_model()
        client_data = _make_client_data(3)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        result = train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=6, active_clients=list(client_data.keys()), lr=0.01, mu=0.01, local_epochs=2, batch_size=16, rng=rng)
        drift_hist = result['drift_history']
        assert len(drift_hist) == 6
        for d in drift_hist:
            assert isinstance(d, float)
            assert d >= 0.0

    def test_convergence_round_is_int_or_negative(self) -> None:
        model = _make_model()
        client_data = _make_client_data(3)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        result = train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=8, active_clients=list(client_data.keys()), lr=0.01, mu=0.01, local_epochs=2, batch_size=16, rng=rng)
        cr = result['convergence_round']
        assert isinstance(cr, int)
        assert cr == -1 or 0 <= cr <= 7

class TestZeroRounds:

    def test_zero_rounds_returns_empty_lists(self) -> None:
        model = _make_model()
        client_data = _make_client_data(2)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        result = train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=0, active_clients=list(client_data.keys()), lr=0.01, mu=0.01, local_epochs=2, batch_size=16, rng=rng)
        assert result['global_accuracies'] == []
        assert result['global_losses'] == []
        assert result['mu_history'] == []
        assert result['drift_history'] == []
        assert result['convergence_round'] == -1

class TestModelUpdatedInPlace:

    def test_weights_change_after_training(self) -> None:
        model = _make_model()
        W_before = model.W.copy()
        b_before = model.b.copy()
        client_data = _make_client_data(3)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=3, active_clients=list(client_data.keys()), lr=0.05, mu=0.01, local_epochs=3, batch_size=16, rng=rng)
        assert not np.array_equal(model.W, W_before), 'global_model.W must be updated in-place'
        assert not np.array_equal(model.b, b_before), 'global_model.b must be updated in-place'

    def test_weight_shapes_preserved(self) -> None:
        n_features, n_classes = (4, 3)
        model = _make_model(n_features, n_classes)
        client_data = _make_client_data(2)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=3, active_clients=list(client_data.keys()), lr=0.01, mu=0.01, local_epochs=2, batch_size=16, rng=rng)
        assert model.W.shape == (n_classes, n_features)
        assert model.b.shape == (n_classes,)

class TestModelImproves:
    """On clearly separable synthetic data, FedProx must raise accuracy
    above the initial (near-random) level."""

    def test_accuracy_increases(self) -> None:
        model = _make_model(n_features=4, n_classes=3)
        test_data = _make_test_data(n_samples=90, n_features=4, n_classes=3)
        initial_acc = model.accuracy(test_data['X'], test_data['y'])
        client_data = _make_client_data(n_clients=3, n_samples_per_client=60, n_features=4, n_classes=3)
        rng = np.random.default_rng(42)
        train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=20, active_clients=list(client_data.keys()), lr=0.05, mu=0.01, local_epochs=5, batch_size=16, rng=rng)
        final_acc = model.accuracy(test_data['X'], test_data['y'])
        assert final_acc > initial_acc + 0.05, f'Expected accuracy to improve by >0.05, initial={initial_acc:.3f}, final={final_acc:.3f}'

    def test_global_loss_decreases(self) -> None:
        """On separable data the global test loss must decrease after training."""
        model = _make_model(n_features=4, n_classes=3)
        test_data = _make_test_data(n_samples=90, n_features=4, n_classes=3)
        initial_loss = model.loss(test_data['X'], test_data['y'])
        client_data = _make_client_data(n_clients=3, n_samples_per_client=60, n_features=4, n_classes=3)
        rng = np.random.default_rng(42)
        train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=20, active_clients=list(client_data.keys()), lr=0.05, mu=0.01, local_epochs=5, batch_size=16, rng=rng)
        final_loss = model.loss(test_data['X'], test_data['y'])
        assert final_loss < initial_loss, f'Expected loss to decrease, initial={initial_loss:.4f}, final={final_loss:.4f}'

class TestDeterminism:

    def test_same_rng_state_gives_same_result(self) -> None:
        client_data = _make_client_data(3)
        test_data = _make_test_data()
        model1 = _make_model()
        rng1 = np.random.default_rng(99)
        result1 = train_fedprox(global_model=model1, client_data=client_data, test_data=test_data, num_rounds=5, active_clients=list(client_data.keys()), lr=0.01, mu=0.01, local_epochs=2, batch_size=16, rng=rng1)
        model2 = _make_model()
        rng2 = np.random.default_rng(99)
        result2 = train_fedprox(global_model=model2, client_data=client_data, test_data=test_data, num_rounds=5, active_clients=list(client_data.keys()), lr=0.01, mu=0.01, local_epochs=2, batch_size=16, rng=rng2)
        assert result1['global_accuracies'] == result2['global_accuracies']
        assert result1['global_losses'] == result2['global_losses']
        assert result1['mu_history'] == result2['mu_history']
        assert result1['drift_history'] == result2['drift_history']
        assert result1['convergence_round'] == result2['convergence_round']

class TestEmptyActiveClients:

    def test_empty_active_clients_returns_valid_result(self) -> None:
        model = _make_model()
        client_data = _make_client_data(3)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        result = train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=3, active_clients=[], lr=0.01, mu=0.01, local_epochs=2, batch_size=16, rng=rng)
        assert len(result['global_accuracies']) == 3
        assert len(result['global_losses']) == 3
        assert len(result['mu_history']) == 3
        assert len(result['drift_history']) == 3
        assert isinstance(result['convergence_round'], int)

    def test_empty_active_clients_does_not_change_model(self) -> None:
        model = _make_model()
        W_before = model.W.copy()
        b_before = model.b.copy()
        client_data = _make_client_data(3)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=3, active_clients=[], lr=0.01, mu=0.01, local_epochs=2, batch_size=16, rng=rng)
        assert np.array_equal(model.W, W_before)
        assert np.array_equal(model.b, b_before)

class TestMuClamping:

    def test_mu_stays_within_bounds(self) -> None:
        model = _make_model()
        client_data = _make_client_data(3)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        result = train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=10, active_clients=list(client_data.keys()), lr=0.01, mu=MU_MAX * 0.9, local_epochs=2, batch_size=16, rng=rng)
        for m in result['mu_history']:
            assert 0.0 <= m <= MU_MAX + 1e-09, f'mu={m} is outside [0, MU_MAX={MU_MAX}]'

    def test_mu_never_negative_with_many_rounds(self) -> None:
        """With many rounds, repeated division could drive mu toward zero
        but it must never go below 0."""
        model = _make_model()
        client_data = _make_client_data(3)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        result = train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=15, active_clients=list(client_data.keys()), lr=0.01, mu=0.001, local_epochs=2, batch_size=16, rng=rng)
        for m in result['mu_history']:
            assert m >= 0.0

    def test_mu_increases_when_drift_high(self) -> None:
        """When client data is highly heterogeneous (drift > DRIFT_THRESHOLD),
        mu should increase from its initial value."""
        model = _make_model()
        rng = np.random.default_rng(7)
        class_means = np.eye(3, 4) * 3.0
        clients: dict = {}
        y0 = np.zeros(30, dtype=int)
        X0 = class_means[y0] + rng.normal(0.0, 0.3, size=(30, 4))
        clients[0] = {'X': X0, 'y': y0}
        y1 = np.ones(30, dtype=int)
        X1 = class_means[y1] + rng.normal(0.0, 0.3, size=(30, 4))
        clients[1] = {'X': X1, 'y': y1}
        y2 = np.full(30, 2, dtype=int)
        X2 = class_means[y2] + rng.normal(0.0, 0.3, size=(30, 4))
        clients[2] = {'X': X2, 'y': y2}
        test_data = _make_test_data()
        rng_train = np.random.default_rng(42)
        initial_mu = 0.05
        result = train_fedprox(global_model=model, client_data=clients, test_data=test_data, num_rounds=5, active_clients=[0, 1, 2], lr=0.01, mu=initial_mu, local_epochs=3, batch_size=16, rng=rng_train)
        max_drift = max(result['drift_history'])
        assert max_drift > DRIFT_THRESHOLD, f'Expected max drift {max_drift} > DRIFT_THRESHOLD {DRIFT_THRESHOLD} for highly heterogeneous clients'
        if result['drift_history'][0] > DRIFT_THRESHOLD:
            assert result['mu_history'][1] >= result['mu_history'][0], 'mu should increase when drift > DRIFT_THRESHOLD'

    def test_mu_decreases_when_drift_low(self) -> None:
        """With a single active client the inter-client drift is always 0
        (no other client to compare against), so mu should decrease from
        its initial value via repeated division by (1 + MU_ADJUSTMENT_FACTOR)."""
        model = _make_model()
        client_data = _make_client_data(3)
        test_data = _make_test_data()
        rng_train = np.random.default_rng(42)
        result = train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=5, active_clients=[0], lr=0.01, mu=0.5, local_epochs=2, batch_size=16, rng=rng_train)
        assert result['mu_history'][-1] < result['mu_history'][0], f"mu should decrease when drift < DRIFT_THRESHOLD, got {result['mu_history']}"

class TestConvergenceRound:

    def test_convergence_round_matches_accuracies(self) -> None:
        """The reported convergence_round should be the first 0-based round
        where accuracy >= CONVERGENCE_THRESHOLD, or -1 if never reached."""
        model = _make_model()
        client_data = _make_client_data(3, n_samples_per_client=60)
        test_data = _make_test_data(n_samples=90)
        rng = np.random.default_rng(42)
        result = train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=20, active_clients=list(client_data.keys()), lr=0.05, mu=0.01, local_epochs=5, batch_size=16, rng=rng)
        accs = result['global_accuracies']
        cr = result['convergence_round']
        if cr == -1:
            assert all((a < CONVERGENCE_THRESHOLD for a in accs)), f'convergence_round is -1 but some accuracy >= {CONVERGENCE_THRESHOLD}: {accs}'
        else:
            assert accs[cr] >= CONVERGENCE_THRESHOLD, f'accuracy at convergence_round {cr} is {accs[cr]} < {CONVERGENCE_THRESHOLD}'
            for i in range(cr):
                assert accs[i] < CONVERGENCE_THRESHOLD, f'accuracy at round {i} is {accs[i]} >= {CONVERGENCE_THRESHOLD} but convergence_round is {cr}'

class TestSingleClient:

    def test_works_with_one_client(self) -> None:
        model = _make_model()
        client_data = _make_client_data(1, n_samples_per_client=50)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        result = train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=5, active_clients=list(client_data.keys()), lr=0.05, mu=0.01, local_epochs=3, batch_size=16, rng=rng)
        assert len(result['global_accuracies']) == 5
        assert all((0.0 <= a <= 1.0 for a in result['global_accuracies']))
        assert result['convergence_round'] == -1 or isinstance(result['convergence_round'], int)

    def test_single_client_drift_is_zero(self) -> None:
        """With only one active client, the inter-client drift must be 0
        because there is no other client to compare against."""
        model = _make_model()
        client_data = _make_client_data(1, n_samples_per_client=50)
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        result = train_fedprox(global_model=model, client_data=client_data, test_data=test_data, num_rounds=3, active_clients=[0], lr=0.01, mu=0.1, local_epochs=2, batch_size=16, rng=rng)
        assert all(d == 0.0 for d in result['drift_history']), f"drift should be 0.0 for single client, got {result['drift_history']}"

class TestAggregationWeighting:

    def test_imbalanced_clients_weighted_by_samples(self) -> None:
        """With one client having many more samples, the aggregated model
        should be closer to that client's local model."""
        model = _make_model()
        rng_data = np.random.default_rng(7)
        class_means = np.eye(3, 4) * 3.0
        y0 = np.zeros(10, dtype=int)
        X0 = class_means[y0] + rng_data.normal(0.0, 0.3, size=(10, 4))
        y1 = np.ones(100, dtype=int)
        X1 = class_means[y1] + rng_data.normal(0.0, 0.3, size=(100, 4))
        clients = {0: {'X': X0, 'y': y0}, 1: {'X': X1, 'y': y1}}
        test_data = _make_test_data()
        rng = np.random.default_rng(42)
        train_fedprox(global_model=model, client_data=clients, test_data=test_data, num_rounds=10, active_clients=[0, 1], lr=0.05, mu=0.001, local_epochs=3, batch_size=10, rng=rng)
        preds = model.predict(test_data['X'])
        class1_count = np.sum(preds == 1)
        total = len(preds)
        assert class1_count / total > 0.3, f'Expected model to favor class 1 (more samples), got {class1_count}/{total} class-1 predictions'
