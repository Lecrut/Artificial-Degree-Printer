"""Implement AdaFedProx, the proposed adaptive variant of FedProx that adjusts the proximal parameter mu each round based on measured client drift relative to a threshold, as a self-contained training loop handling client selection and per-round metric logging internally."""
import numpy as np
from model import LogisticRegression
from data import sample_stragglers
from parameters import DRIFT_THRESHOLD, MU_ADAPT_RATE

def compute_client_drift(local_weights: list, global_weights: list) -> float:
    """Compute the absolute L2 distance between local and global flat weight vectors to measure client drift from the server's global model.

    Returns a non-negative float equal to ||local_weights - global_weights||_2.
    Returns 0.0 when the two vectors are identical.
    """
    local = np.array(local_weights, dtype=np.float64)
    global_ = np.array(global_weights, dtype=np.float64)
    return float(np.linalg.norm(local - global_))

def adapt_mu(current_mu: float, drift: float, threshold: float, rate: float, mu_init: float, max_mu: float) -> float:
    """Update the proximal regularization parameter using an additive proportional rule centred on mu_init.

    delta = rate * (drift - threshold), new_mu = clamp(current_mu + delta, 0.0, max_mu).
    Returns a float in [0.0, max_mu].
    """
    delta: float = rate * (drift - threshold)
    new_mu: float = current_mu + delta
    return float(max(0.0, min(max_mu, new_mu)))

def train_adaptive_fedprox(data: tuple, n_clients: int, rounds: int, lr: float, local_epochs: int, batch_size: int, fraction: float, mu_init: float, threshold: float, adapt_rate: float, max_mu: float, straggler_rate: float, rng: np.random.Generator) -> dict:
    """Run the full AdaFedProx federated training loop.

    data is the four-element tuple (train_X, train_y, test_X, test_y) from generate_synthetic_data.
    Returns a dict with keys: 'rounds', 'mu', 'drift', 'round_accuracies', 'global_weights'.
    """
    train_X, train_y, test_X, test_y = data
    n_features: int = train_X[0].shape[1]
    n_classes: int = int(np.max(train_y)) + 1
    global_weights: list = [0.0] * (n_features * n_classes + n_classes)
    mu: float = mu_init
    rounds_list: list[int] = []
    mu_list: list[float] = []
    drift_list: list[float] = []
    accuracy_list: list[float] = []
    for round_idx in range(rounds):
        rounds_list.append(round_idx)
        mu_list.append(mu)
        seed: int = int(rng.integers(0, 2 ** 31))
        participants: list[int] = sample_stragglers(n_clients, fraction, straggler_rate, seed)
        local_weights_list: list[list] = []
        for i in participants:
            model: LogisticRegression = LogisticRegression(n_features, n_classes)
            model.set_weights(global_weights)
            model.local_train(train_X[i], train_y[i], global_weights, mu, lr, local_epochs, batch_size, rng)
            local_weights_list.append(model.copy_weights())
        if len(participants) > 0:
            avg_drift: float = float(np.mean([compute_client_drift(lw, global_weights) for lw in local_weights_list]))
            mu = adapt_mu(mu, avg_drift, threshold, adapt_rate, mu_init, max_mu)
            total_samples: int = sum((len(train_X[i]) for i in participants))
            new_weights: list = [0.0] * (n_features * n_classes + n_classes)
            for i, lw in zip(participants, local_weights_list):
                weight_i: float = len(train_X[i]) / total_samples
                new_weights = [w + weight_i * v for w, v in zip(new_weights, lw)]
            global_weights = new_weights
        else:
            avg_drift = 0.0
        drift_list.append(avg_drift)
        eval_model: LogisticRegression = LogisticRegression(n_features, n_classes)
        eval_model.set_weights(global_weights)
        accuracies: list[float] = []
        for i in range(n_clients):
            preds: list = eval_model.predict(test_X[i])
            y_i: list = list(test_y[i])
            correct: int = sum((1 for p, y_true in zip(preds, y_i) if p == y_true))
            accuracies.append(correct / len(y_i))
        accuracy_list.append(float(np.mean(accuracies)))
    return {'rounds': rounds_list, 'mu': mu_list, 'drift': drift_list, 'round_accuracies': accuracy_list, 'global_weights': global_weights}
