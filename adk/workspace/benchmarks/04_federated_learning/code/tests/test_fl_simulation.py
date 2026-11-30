import numpy as np
import pytest

from fl_simulation import run_federated_rounds
from model import LogisticRegression

DIM_FEATURES = 4
NUM_CLASSES = 3


def _create_synthetic_data(n_clients=5, n_samples_per_client=20, dim_features=DIM_FEATURES, num_classes=NUM_CLASSES, seed=42):
    """Creates a dictionary of synthetic data for federated learning.
    
    The data structure matches the interface: dict[str, tuple[np.ndarray, np.ndarray]]
    where each client is a tuple of (X, y) arrays.
    """
    np.random.seed(seed)
    data = {}
    for i in range(n_clients):
        X = np.random.randn(n_samples_per_client, dim_features)
        y = np.random.randint(0, num_classes, n_samples_per_client)
        # Wrap in tuple to match the (X, y) interface
        data[f"client_{i}"] = (X, y)
    return data


def test_run_federated_rounds_returns_correct_structure():
    """Test that the function returns a dictionary with 'model' and 'history' keys."""
    data = _create_synthetic_data()
    result = run_federated_rounds(
        data=data,
        method="FedAvg",
        rounds=2,
        local_epochs=1,
        lr=0.01,
        mu=0.0,
        straggler_rate=0.0,
        seed=42
    )

    assert isinstance(result, dict)
    assert "model" in result
    assert "history" in result
    assert isinstance(result["model"], LogisticRegression)
    assert isinstance(result["history"], list)


def test_history_shape_and_length():
    """Test that history contains weight matrices of correct shape for each round."""
    dim_features = 4
    num_classes = 3
    n_rounds = 3
    data = _create_synthetic_data(dim_features=dim_features, num_classes=num_classes)

    result = run_federated_rounds(
        data=data,
        method="FedAvg",
        rounds=n_rounds,
        local_epochs=1,
        lr=0.01,
        mu=0.0,
        straggler_rate=0.0,
        seed=42
    )

    history = result["history"]
    assert len(history) == n_rounds

    expected_shape = (dim_features + 1, num_classes)
    for matrix in history:
        assert matrix.shape == expected_shape


def test_straggler_simulation():
    """
    Test that the function completes without error under high straggler rate.
    """
    data = _create_synthetic_data(n_clients=10)

    # Test with high straggler rate
    result = run_federated_rounds(
        data=data,
        method="FedAvg",
        rounds=1,
        local_epochs=1,
        lr=0.01,
        mu=0.0,
        straggler_rate=0.8,
        seed=42
    )
    assert "model" in result


def test_fedprox_mu_effect():
    """
    Test that FedProx with mu > 0 produces valid history shapes.
    """
    data = _create_synthetic_data()

    # Run with mu > 0
    result = run_federated_rounds(
        data=data,
        method="FedProx",
        rounds=2,
        local_epochs=1,
        lr=0.01,
        mu=1.0,
        straggler_rate=0.0,
        seed=42
    )
    assert "model" in result
    assert "history" in result
    assert len(result["history"]) == 2

    for m in result["history"]:
        assert m.shape == (DIM_FEATURES + 1, NUM_CLASSES)


def test_determinism_with_seed():
    """Test that running with the same seed produces the same history."""
    data = _create_synthetic_data(seed=123)

    res1 = run_federated_rounds(
        data=data,
        method="FedAvg",
        rounds=2,
        local_epochs=1,
        lr=0.01,
        mu=0.0,
        straggler_rate=0.2,
        seed=999
    )

    res2 = run_federated_rounds(
        data=data,
        method="FedAvg",
        rounds=2,
        local_epochs=1,
        lr=0.01,
        mu=0.0,
        straggler_rate=0.2,
        seed=999
    )

    for h1, h2 in zip(res1["history"], res2["history"]):
        assert np.allclose(h1, h2)