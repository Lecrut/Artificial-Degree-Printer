"""Implements FedAvg and FedProx federated learning strategies with per-round client orchestration, straggler simulation, sample-weighted aggregation of weights and bias, and per-round accuracy and loss tracking."""
import numpy as np
from model import LogisticModel
from data import simulate_stragglers
from params import N_ROUNDS, LEARNING_RATE, LOCAL_EPOCHS, PROX_MUT, STRAGGLER_RATE

DEFAULT_SEED: int = 42
N_CLIENTS: int = 10


def _cross_entropy_loss(model: LogisticModel, X: np.ndarray, y: np.ndarray) -> float:
    """Computes mean cross-entropy loss of *model* on *(X, y)* using stable softmax."""
    logits = X @ model.weights + model.bias
    logits_stable = logits - np.max(logits, axis=1, keepdims=True)
    exp_logits = np.exp(logits_stable)
    probs = exp_logits / np.sum(exp_logits, axis=1, keepdims=True)
    n = X.shape[0]
    return float(-np.mean(np.log(probs[np.arange(n), y] + 1e-12)))


def _run_federated(
    X_clients: list[np.ndarray],
    y_clients: list[np.ndarray],
    X_test: np.ndarray,
    y_test: np.ndarray,
    n_rounds: int,
    lr: float,
    local_epochs: int,
    straggler_rate: float,
    seed: int,
    prox_mut: float = 0.0,
) -> dict:
    """Shared federated training loop for both FedAvg (prox_mut=0.0) and FedProx (prox_mut>0)."""
    if n_rounds == 0:
        return {
            'per_round_accuracies': [],
            'per_round_losses': [],
            'final_test_accuracy': 0.0,
            'final_test_loss': 0.0,
        }

    rng = np.random.default_rng(seed)
    n_clients = len(X_clients)
    n_features = X_clients[0].shape[1]
    n_classes = int(np.max(np.concatenate(y_clients))) + 1

    global_model = LogisticModel(n_features, n_classes, rng=rng)
    client_indices = list(range(n_clients))

    per_round_accuracies: list[float] = []
    per_round_losses: list[float] = []

    for round_idx in range(n_rounds):
        active_clients = simulate_stragglers(
            client_indices, straggler_rate, seed + round_idx
        )

        if len(active_clients) == 0:
            acc = global_model.accuracy(X_test, y_test)
            per_round_accuracies.append(acc)
            per_round_losses.append(0.0)
            continue

        total_samples = sum(len(X_clients[i]) for i in active_clients)
        new_weights = np.zeros_like(global_model.weights)
        new_bias = np.zeros_like(global_model.bias)
        round_losses: list[float] = []

        for idx in active_clients:
            if X_clients[idx].shape[0] == 0:
                continue

            local_model = LogisticModel(n_features, n_classes, rng=rng)
            local_model.weights = global_model.weights.copy()
            local_model.bias = global_model.bias.copy()

            init_weights: tuple[np.ndarray, np.ndarray] | None = None
            if prox_mut > 0.0:
                init_weights = (
                    global_model.weights.copy(),
                    global_model.bias.copy(),
                )

            result = local_model.train_local(
                X_clients[idx],
                y_clients[idx],
                lr,
                local_epochs,
                init_weights=init_weights,
                prox_mut=prox_mut,
            )

            n_k = result['n_samples']
            new_weights += result['weights'] * n_k
            new_bias += result['bias'] * n_k
            round_losses.append(result['loss'])

        if total_samples > 0 and len(round_losses) > 0:
            global_model.weights = new_weights / total_samples
            global_model.bias = new_bias / total_samples

        acc = global_model.accuracy(X_test, y_test)
        per_round_accuracies.append(acc)

        if len(round_losses) > 0:
            mean_train_loss = float(np.mean(round_losses))
        else:
            mean_train_loss = 0.0
        per_round_losses.append(mean_train_loss)

    final_test_loss = _cross_entropy_loss(global_model, X_test, y_test)

    return {
        'per_round_accuracies': per_round_accuracies,
        'per_round_losses': per_round_losses,
        'final_test_accuracy': per_round_accuracies[-1],
        'final_test_loss': final_test_loss,
    }


def fed_avg(
    X_clients: list[np.ndarray],
    y_clients: list[np.ndarray],
    X_test: np.ndarray,
    y_test: np.ndarray,
    n_rounds: int = N_ROUNDS,
    lr: float = LEARNING_RATE,
    local_epochs: int = LOCAL_EPOCHS,
    straggler_rate: float = STRAGGLER_RATE,
    seed: int = DEFAULT_SEED,
) -> dict:
    """Simulates the FedAvg federated learning protocol over *n_rounds* communication rounds.

    Each round selects active clients via simulate_stragglers, trains each locally
    with prox_mut=0.0, aggregates weights and bias as a sample-count-weighted average,
    and records per-round test accuracy and mean training loss.

    Args:
        X_clients: Per-client training feature arrays.
        y_clients: Per-client training label arrays.
        X_test: Test feature array for evaluation.
        y_test: Test label array for evaluation.
        n_rounds: Number of communication rounds.
        lr: Learning rate for local training.
        local_epochs: Number of local gradient-descent epochs.
        straggler_rate: Fraction of clients dropping out per round.
        seed: Random seed for determinism.

    Returns:
        Dict with keys 'per_round_accuracies', 'per_round_losses',
        'final_test_accuracy', 'final_test_loss'.
    """
    return _run_federated(
        X_clients, y_clients, X_test, y_test,
        n_rounds, lr, local_epochs, straggler_rate, seed,
        prox_mut=0.0,
    )


def fed_prox(
    X_clients: list[np.ndarray],
    y_clients: list[np.ndarray],
    X_test: np.ndarray,
    y_test: np.ndarray,
    n_rounds: int = N_ROUNDS,
    lr: float = LEARNING_RATE,
    local_epochs: int = LOCAL_EPOCHS,
    prox_mut: float = PROX_MUT,
    straggler_rate: float = STRAGGLER_RATE,
    seed: int = DEFAULT_SEED,
) -> dict:
    """Simulates the FedProx federated learning protocol over *n_rounds* communication rounds.

    Each round selects active clients via simulate_stragglers, trains each locally
    with prox_mut regularization toward the global model, aggregates weights and bias
    as a sample-count-weighted average, and records per-round test accuracy and
    mean training loss.

    Args:
        X_clients: Per-client training feature arrays.
        y_clients: Per-client training label arrays.
        X_test: Test feature array for evaluation.
        y_test: Test label array for evaluation.
        n_rounds: Number of communication rounds.
        lr: Learning rate for local training.
        local_epochs: Number of local gradient-descent epochs.
        prox_mut: Proximal regularisation strength.
        straggler_rate: Fraction of clients dropping out per round.
        seed: Random seed for determinism.

    Returns:
        Dict with keys 'per_round_accuracies', 'per_round_losses',
        'final_test_accuracy', 'final_test_loss'.
    """
    return _run_federated(
        X_clients, y_clients, X_test, y_test,
        n_rounds, lr, local_epochs, straggler_rate, seed,
        prox_mut=prox_mut,
    )
