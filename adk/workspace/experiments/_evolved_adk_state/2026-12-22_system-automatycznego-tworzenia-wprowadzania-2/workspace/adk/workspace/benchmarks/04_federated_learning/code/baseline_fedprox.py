"""Implement the standard FedProx algorithm with a fixed proximal parameter mu as a self-contained training loop that penalizes deviation from the global model during local updates, handling client selection and per-round metric logging internally."""
import numpy as np
from model import LogisticRegression
from data import sample_stragglers


def train_fedprox(data: tuple, n_clients: int, rounds: int, lr: float, local_epochs: int, batch_size: int, fraction: float, mu: float, straggler_rate: float, rng: np.random.Generator) -> dict:
    """Run the FedProx training loop for the given number of rounds with a fixed proximal regularisation parameter mu."""
    train_X, train_y, test_X, test_y = data

    n_features = train_X[0].shape[1]
    n_classes = int(max(np.max(y) for y in train_y)) + 1

    server = LogisticRegression(n_features, n_classes)
    global_weights = server.copy_weights()

    round_accuracies: list[float] = []
    client_indices: list[list[int]] = []

    for _round in range(rounds):
        seed = int(rng.integers(0, 2**31))
        participating = sample_stragglers(n_clients, fraction, straggler_rate, seed)
        client_indices.append(sorted(participating))

        if participating:
            collected_weights: list[list[float]] = []
            sizes: list[int] = []

            for i in participating:
                client_model = LogisticRegression(n_features, n_classes)
                client_model.set_weights(global_weights)
                client_model.local_train(
                    X=list(train_X[i]),
                    y=list(train_y[i]),
                    w_global=global_weights,
                    mu=mu,
                    lr=lr,
                    epochs=local_epochs,
                    batch_size=batch_size,
                    rng=rng,
                )
                collected_weights.append(client_model.copy_weights())
                sizes.append(len(train_X[i]))

            total_size = sum(sizes)
            flat_length = len(collected_weights[0])
            aggregated = [0.0] * flat_length
            for weights, size in zip(collected_weights, sizes):
                w = size / total_size
                for j in range(flat_length):
                    aggregated[j] += w * weights[j]

            global_weights = aggregated
            server.set_weights(global_weights)

        eval_model = LogisticRegression(n_features, n_classes)
        eval_model.set_weights(global_weights)
        accs: list[float] = []
        for i in range(n_clients):
            preds = eval_model.predict(list(test_X[i]))
            true_labels = list(test_y[i])
            correct = sum(1 for p, t in zip(preds, true_labels) if p == t)
            accs.append(correct / len(true_labels) if len(true_labels) > 0 else 0.0)
        round_accuracies.append(float(np.mean(accs)) if accs else 0.0)

    return {
        "round_accuracies": round_accuracies,
        "client_indices": client_indices,
        "final_test_accuracy": round_accuracies[-1] if round_accuracies else 0.0,
        "global_weights": list(global_weights),
    }
