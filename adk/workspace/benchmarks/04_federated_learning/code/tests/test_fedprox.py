import pytest
import torch

from fedprox import fedprox_local_train, fedprox_aggregate
from logistic_model import LogisticRegressionModel


def _make_simple_data(seed=0, n=20, n_features=3):
    g = torch.Generator().manual_seed(seed)
    X = torch.randn(n, n_features, generator=g)
    y = torch.randint(0, 2, (n,), generator=g)
    return X, y


def _make_weights(n_features=3, n_classes=2):
    """Build client_weights by loading a LogisticRegressionModel's state.

    The interface says client_weights are 'loaded into a working
    LogisticRegressionModel before training begins', so we create the model
    first and extract its state_dict to guarantee matching parameter shapes.
    """
    model = LogisticRegressionModel(n_features=n_features, n_classes=n_classes)
    return {k: v.clone() for k, v in model.model.state_dict().items()}


# --- fedprox_local_train tests ---


class TestFedproxLocalTrain:
    def test_returns_dict_with_required_keys(self):
        X, y = _make_simple_data()
        cw = _make_weights()
        gw = _make_weights()
        result = fedprox_local_train(X, y, cw, gw, mu=0.1, lr=0.01, epochs=2, seed=42)
        assert isinstance(result, dict)
        assert "weights" in result
        assert "n_samples" in result

    def test_n_samples_matches_input_shape(self):
        X, y = _make_simple_data(n=15)
        cw = _make_weights()
        gw = _make_weights()
        result = fedprox_local_train(X, y, cw, gw, mu=0.1, lr=0.01, epochs=1, seed=7)
        assert result["n_samples"] == 15

    def test_empty_input_returns_copy(self):
        X = torch.empty(0, 3)
        y = torch.empty(0, dtype=torch.long)
        cw = _make_weights()
        gw = _make_weights()
        result = fedprox_local_train(X, y, cw, gw, mu=0.1, lr=0.01, epochs=5, seed=1)
        assert result["n_samples"] == 0
        assert torch.equal(result["weights"]["weight"], cw["weight"])
        assert torch.equal(result["weights"]["bias"], cw["bias"])

    def test_determinism_same_seed(self):
        X, y = _make_simple_data()
        cw = _make_weights()
        gw = _make_weights()
        r1 = fedprox_local_train(X, y, cw, gw, mu=0.1, lr=0.01, epochs=3, seed=99)
        r2 = fedprox_local_train(X, y, cw, gw, mu=0.1, lr=0.01, epochs=3, seed=99)
        for key in cw:
            assert torch.allclose(r1["weights"][key], r2["weights"][key])

    def test_proximal_term_pulls_toward_global(self):
        """With large mu and client_weights far from global_weights, result is closer to global."""
        X, y = _make_simple_data(n=30, seed=5)
        n_features = 3
        n_classes = 2
        # Start client far from global
        cw = {"weight": torch.ones(n_classes, n_features) * 5.0,
              "bias": torch.ones(n_classes) * 5.0}
        gw = {"weight": torch.zeros(n_classes, n_features),
              "bias": torch.zeros(n_classes)}
        # Small mu
        result_low = fedprox_local_train(X, y, cw, gw, mu=0.001, lr=0.1, epochs=5, seed=1)
        # Large mu
        result_high = fedprox_local_train(X, y, cw, gw, mu=10.0, lr=0.1, epochs=5, seed=1)
        # With large mu, weights should remain closer to global
        dist_low = sum((result_low["weights"][k] - gw[k]).abs().sum().item() for k in gw)
        dist_high = sum((result_high["weights"][k] - gw[k]).abs().sum().item() for k in gw)
        assert dist_high < dist_low

    def test_weights_are_changed_after_training(self):
        """Training should modify weights (not return the same values)."""
        X, y = _make_simple_data(n=30, seed=3)
        cw = _make_weights()
        gw = _make_weights()
        original_w = cw["weight"].clone()
        result = fedprox_local_train(X, y, cw, gw, mu=0.01, lr=0.1, epochs=5, seed=10)
        assert not torch.allclose(result["weights"]["weight"], original_w)


# --- fedprox_aggregate tests ---


class TestFedProxAggregate:
    def test_empty_input_returns_empty_dict(self):
        result = fedprox_aggregate([], [])
        assert result == {}

    def test_weighted_average_single_client(self):
        """With one client, result equals that client's weights."""
        w = {"weight": torch.tensor([1.0, 2.0]), "bias": torch.tensor([0.5])}
        result = fedprox_aggregate([w], [10])
        assert torch.allclose(result["weight"], w["weight"])
        assert torch.allclose(result["bias"], w["bias"])

    def test_weighted_average_two_clients(self):
        """Weighted average with 2 clients respects proportions."""
        w1 = {"weight": torch.tensor([1.0, 0.0]), "bias": torch.tensor([0.0])}
        w2 = {"weight": torch.tensor([0.0, 1.0]), "bias": torch.tensor([1.0])}
        # 1 client with 3 samples, 2 clients with 1 sample => weights 3/4, 1/4
        result = fedprox_aggregate([w1, w2], [3, 1])
        expected_w = (3.0 / 4.0) * w1["weight"] + (1.0 / 4.0) * w2["weight"]
        expected_b = (3.0 / 4.0) * w1["bias"] + (1.0 / 4.0) * w2["bias"]
        assert torch.allclose(result["weight"], expected_w)
        assert torch.allclose(result["bias"], expected_b)

    def test_all_zero_counts_returns_unweighted_average(self):
        """When all counts are zero, falls back to uniform average."""
        w1 = {"weight": torch.tensor([2.0, 4.0]), "bias": torch.tensor([1.0])}
        w2 = {"weight": torch.tensor([0.0, 2.0]), "bias": torch.tensor([3.0])}
        result = fedprox_aggregate([w1, w2], [0, 0])
        expected_w = (w1["weight"] + w2["weight"]) / 2.0
        expected_b = (w1["bias"] + w2["bias"]) / 2.0
        assert torch.allclose(result["weight"], expected_w)
        assert torch.allclose(result["bias"], expected_b)

    def test_length_mismatch_raises_value_error(self):
        w1 = {"weight": torch.tensor([1.0]), "bias": torch.tensor([0.0])}
        w2 = {"weight": torch.tensor([2.0]), "bias": torch.tensor([1.0])}
        with pytest.raises(ValueError):
            fedprox_aggregate([w1, w2], [5])

    def test_aggregate_preserves_keys(self):
        w1 = {"weight": torch.tensor([1.0, 2.0]), "bias": torch.tensor([0.5])}
        w2 = {"weight": torch.tensor([3.0, 4.0]), "bias": torch.tensor([1.5])}
        result = fedprox_aggregate([w1, w2], [5, 5])
        assert set(result.keys()) == {"weight", "bias"}

    def test_three_clients_proportional_weights(self):
        """Verify aggregation over 3 clients with different sample counts."""
        w1 = {"weight": torch.tensor([10.0, 0.0]), "bias": torch.tensor([1.0])}
        w2 = {"weight": torch.tensor([0.0, 10.0]), "bias": torch.tensor([2.0])}
        w3 = {"weight": torch.tensor([5.0, 5.0]), "bias": torch.tensor([3.0])}
        counts = [1, 2, 7]
        total = sum(counts)
        result = fedprox_aggregate([w1, w2, w3], counts)
        expected_w = (1.0 / total) * w1["weight"] + (2.0 / total) * w2["weight"] + (7.0 / total) * w3["weight"]
        expected_b = (1.0 / total) * w1["bias"] + (2.0 / total) * w2["bias"] + (7.0 / total) * w3["bias"]
        assert torch.allclose(result["weight"], expected_w)
        assert torch.allclose(result["bias"], expected_b)
