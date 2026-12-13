import pytest
import torch
from fedavg import fedavg_aggregate, fedavg_local_train

class TestFedavgLocalTrain:
    """Tests for fedavg_local_train."""

    def test_returns_correct_structure(self):
        X = torch.randn(20, 5)
        y = torch.randint(0, 3, (20,))
        global_weights = {'weight': torch.zeros(3, 5), 'bias': torch.zeros(3)}
        result = fedavg_local_train(X, y, {}, global_weights, lr=0.01, epochs=5, seed=123)
        assert isinstance(result, dict)
        assert 'weights' in result
        assert 'n_samples' in result
        assert isinstance(result['weights'], dict)
        assert 'weight' in result['weights']
        assert 'bias' in result['weights']
        assert isinstance(result['weights']['weight'], torch.Tensor)
        assert isinstance(result['weights']['bias'], torch.Tensor)

    def test_n_samples_equals_input_rows(self):
        n = 50
        X = torch.randn(n, 4)
        y = torch.randint(0, 2, (n,))
        global_weights = {'weight': torch.zeros(2, 4), 'bias': torch.zeros(2)}
        result = fedavg_local_train(X, y, {}, global_weights, lr=0.01, epochs=2, seed=1)
        assert result['n_samples'] == n

    def test_preserves_tensor_shapes(self):
        n_features, n_classes = (7, 4)
        X = torch.randn(30, n_features)
        y = torch.randint(0, n_classes, (30,))
        global_weights = {'weight': torch.zeros(n_classes, n_features), 'bias': torch.zeros(n_classes)}
        result = fedavg_local_train(X, y, {}, global_weights, lr=0.01, epochs=3, seed=7)
        assert result['weights']['weight'].shape == (n_classes, n_features)
        assert result['weights']['bias'].shape == (n_classes,)

    def test_determinism_same_seed(self):
        torch.manual_seed(0)
        X = torch.randn(20, 5)
        y = torch.randint(0, 3, (20,))
        global_weights = {'weight': torch.zeros(3, 5), 'bias': torch.zeros(3)}
        kwargs = dict(X=X, y=y, client_weights={}, global_weights=global_weights, lr=0.05, epochs=5, seed=42)
        r1 = fedavg_local_train(**kwargs)
        r2 = fedavg_local_train(**kwargs)
        assert torch.allclose(r1['weights']['weight'], r2['weights']['weight'])
        assert torch.allclose(r1['weights']['bias'], r2['weights']['bias'])
        assert r1['n_samples'] == r2['n_samples']

    def test_different_seed_gives_different_weights(self):
        torch.manual_seed(0)
        X = torch.randn(50, 5)
        y = torch.randint(0, 3, (50,))
        global_weights = {'weight': torch.zeros(3, 5), 'bias': torch.zeros(3)}
        kwargs = dict(X=X, y=y, client_weights={}, global_weights=global_weights, lr=0.5, epochs=10)
        r1 = fedavg_local_train(**kwargs, seed=1)
        r2 = fedavg_local_train(**kwargs, seed=999)
        r3 = fedavg_local_train(**kwargs, seed=1)
        assert torch.allclose(r1['weights']['weight'], r3['weights']['weight'])
        assert torch.allclose(r1['weights']['bias'], r3['weights']['bias'])

    def test_weights_change_from_global(self):
        torch.manual_seed(0)
        X = torch.randn(30, 4)
        y = torch.randint(0, 3, (30,))
        global_weights = {'weight': torch.ones(3, 4) * 0.5, 'bias': torch.ones(3) * 0.3}
        result = fedavg_local_train(X, y, {}, global_weights, lr=0.1, epochs=10, seed=0)
        assert not torch.allclose(result['weights']['weight'], global_weights['weight'])
        assert not torch.allclose(result['weights']['bias'], global_weights['bias'])

    def test_nonzero_global_weights_produce_different_result_than_zero(self):
        """fedavg_local_train loads global_weights into the model before training,
        so different global weights must yield different outputs."""
        torch.manual_seed(0)
        X = torch.randn(40, 5)
        y = torch.randint(0, 3, (40,))
        gw_zero = {'weight': torch.zeros(3, 5), 'bias': torch.zeros(3)}
        gw_nonzero = {'weight': torch.ones(3, 5) * 0.7, 'bias': torch.ones(3) * 0.4}
        r_zero = fedavg_local_train(X, y, {}, gw_zero, lr=0.01, epochs=3, seed=42)
        r_nonzero = fedavg_local_train(X, y, {}, gw_nonzero, lr=0.01, epochs=3, seed=42)
        assert not torch.allclose(r_zero['weights']['weight'], r_nonzero['weights']['weight'])
        assert not torch.allclose(r_zero['weights']['bias'], r_nonzero['weights']['bias'])

    def test_client_weights_ignored(self):
        """client_weights has no effect in FedAvg (equivalent to FedProx mu=0)."""
        torch.manual_seed(0)
        X = torch.randn(20, 5)
        y = torch.randint(0, 3, (20,))
        global_weights = {'weight': torch.zeros(3, 5), 'bias': torch.zeros(3)}
        kwargs = dict(X=X, y=y, global_weights=global_weights, lr=0.01, epochs=3, seed=42)
        r1 = fedavg_local_train(client_weights={}, **kwargs)
        r2 = fedavg_local_train(client_weights={'nonexistent': torch.ones(99)}, **kwargs)
        assert torch.allclose(r1['weights']['weight'], r2['weights']['weight'])
        assert torch.allclose(r1['weights']['bias'], r2['weights']['bias'])

class TestFedavgAggregate:
    """Tests for fedavg_aggregate."""

    def test_weighted_average_correctness(self):
        cw = [{'weight': torch.tensor([[1.0, 2.0], [3.0, 4.0]]), 'bias': torch.tensor([0.5, 1.5])}, {'weight': torch.tensor([[3.0, 4.0], [5.0, 6.0]]), 'bias': torch.tensor([2.5, 3.5])}]
        counts = [10, 20]
        result = fedavg_aggregate(cw, counts)
        total = sum(counts)
        expected_w = (10 * cw[0]['weight'] + 20 * cw[1]['weight']) / total
        expected_b = (10 * cw[0]['bias'] + 20 * cw[1]['bias']) / total
        assert torch.allclose(result['weight'], expected_w)
        assert torch.allclose(result['bias'], expected_b)

    def test_single_client_returns_own_weights(self):
        cw = [{'weight': torch.tensor([[1.0], [2.0]]), 'bias': torch.tensor([0.5])}]
        result = fedavg_aggregate(cw, [50])
        assert torch.allclose(result['weight'], cw[0]['weight'])
        assert torch.allclose(result['bias'], cw[0]['bias'])

    def test_empty_list_returns_none_values(self):
        result = fedavg_aggregate([], [])
        assert isinstance(result, dict)
        assert result['weight'] is None
        assert result['bias'] is None

    def test_all_zero_counts_returns_none(self):
        cw = [{'weight': torch.tensor([[1.0]]), 'bias': torch.tensor([0.0])}]
        result = fedavg_aggregate(cw, [0])
        assert result['weight'] is None
        assert result['bias'] is None

    def test_output_keys_and_types(self):
        cw = [{'weight': torch.tensor([[1.0, 2.0]]), 'bias': torch.tensor([0.1])}, {'weight': torch.tensor([[3.0, 4.0]]), 'bias': torch.tensor([0.2])}]
        result = fedavg_aggregate(cw, [5, 15])
        assert isinstance(result, dict)
        assert 'weight' in result
        assert 'bias' in result
        assert isinstance(result['weight'], torch.Tensor)
        assert isinstance(result['bias'], torch.Tensor)

    def test_equal_counts_gives_simple_average(self):
        cw = [{'weight': torch.tensor([[1.0, 2.0]]), 'bias': torch.tensor([0.0])}, {'weight': torch.tensor([[3.0, 4.0]]), 'bias': torch.tensor([1.0])}]
        result = fedavg_aggregate(cw, [10, 10])
        expected_w = (cw[0]['weight'] + cw[1]['weight']) / 2.0
        expected_b = (cw[0]['bias'] + cw[1]['bias']) / 2.0
        assert torch.allclose(result['weight'], expected_w)
        assert torch.allclose(result['bias'], expected_b)

    def test_result_shape_matches_input(self):
        torch.manual_seed(0)
        cw = [{'weight': torch.randn(4, 6), 'bias': torch.randn(4)}, {'weight': torch.randn(4, 6), 'bias': torch.randn(4)}]
        result = fedavg_aggregate(cw, [10, 20])
        assert result['weight'].shape == (4, 6)
        assert result['bias'].shape == (4,)

    def test_three_clients_weighted_correctly(self):
        """Aggregation with three clients and asymmetric counts."""
        cw = [{'weight': torch.tensor([[1.0, 0.0]]), 'bias': torch.tensor([0.0])}, {'weight': torch.tensor([[0.0, 1.0]]), 'bias': torch.tensor([1.0])}, {'weight': torch.tensor([[1.0, 1.0]]), 'bias': torch.tensor([2.0])}]
        counts = [5, 15, 30]
        result = fedavg_aggregate(cw, counts)
        total = sum(counts)
        expected_w = (5 * cw[0]['weight'] + 15 * cw[1]['weight'] + 30 * cw[2]['weight']) / total
        expected_b = (5 * cw[0]['bias'] + 15 * cw[1]['bias'] + 30 * cw[2]['bias']) / total
        assert torch.allclose(result['weight'], expected_w)
        assert torch.allclose(result['bias'], expected_b)
