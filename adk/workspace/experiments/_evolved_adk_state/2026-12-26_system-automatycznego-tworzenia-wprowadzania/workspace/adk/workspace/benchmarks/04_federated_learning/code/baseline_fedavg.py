"""Implement the FedAvg aggregation algorithm as a self-contained training loop where the server averages locally trained weight vectors from participating clients over multiple rounds, handling client selection, straggler simulation, and per-round test accuracy logging internally."""
from model import LogisticRegression
from data import sample_stragglers
import numpy as np

def train_fedavg(data: tuple[list, list, list, list], n_clients: int, rounds: int, lr: float, local_epochs: int, batch_size: int, fraction: float, straggler_rate: float, rng: np.random.Generator) -> dict:
    """Run the FedAvg federated learning algorithm for the specified number of rounds and return a results dictionary containing per-round metrics and the final global model weights.

    FedAvg is the baseline aggregation method (McMahan et al., 2017). In each round the server selects participating clients by calling sample_stragglers with a deterministic per-round seed derived from rng, then simulates straggler dropout via the straggler_rate parameter. Each participating client trains a LogisticRegression model on its local training data for local_epochs using mini-batch gradient descent with learning rate lr and batch_size batch_size, with mu=0 (no proximal regularization). The server computes the new global weight vector as a sample-size-weighted average of the flat weight vectors returned by each participating client. The averaged weights are loaded into a global model via set_weights before computing per-round test accuracy and starting the next round.

    Per-round test accuracy is evaluated by loading the current aggregated global weights into a LogisticRegression model and calling predict on each client's test data (data[2]), then averaging accuracy across all n_clients clients (including those that did not participate this round).

    Parameters:
    - data: a tuple of four lists as returned by generate_synthetic_data: (train_X, train_y, test_X, test_y). Each list has length n_clients. train_X[i] is the feature matrix for client i's training data, train_y[i] is the corresponding labels, and test_X[i], test_y[i] are client i's test data.
    - n_clients: the total number of clients in the federation.
    - rounds: the total number of communication rounds to execute.
    - lr: the learning rate for local mini-batch SGD on each client.
    - local_epochs: the number of local training epochs each selected client performs per round.
    - batch_size: the mini-batch size for local SGD.
    - fraction: the fraction of clients to consider as participation candidates per round (passed to sample_stragglers). Must be in (0, 1].
    - straggler_rate: the probability that each candidate client drops out as a straggler in each round (passed to sample_stragglers). Must be in [0, 1].
    - rng: a numpy random Generator instance. Two calls with the same rng state produce identical results. Used internally for both client selection (via derived per-round seeds) and local mini-batch shuffling.

    Returns a dict with keys:
    - 'round_accuracies': list of floats of length rounds, where each element is the mean test accuracy across all clients after aggregation in that round.
    - 'final_test_accuracy': float, the mean test accuracy across all clients after the final round (equal to round_accuracies[-1] when rounds > 0).
    - 'final_weights': list of floats, the global flat weight vector after the last round in the format produced by LogisticRegression.copy_weights.

    Edge cases:
    - When rounds is 0, returns round_accuracies as an empty list and final_test_accuracy as 0.0.
    - When sample_stragglers returns an empty list for a round (no participants after straggler dropout), the global weights remain unchanged from the previous round; per-round accuracy is still computed.
    - When a client's training data is empty, local_train returns weights unchanged and that client contributes with zero effective weight in the sample-size-weighted average.
    - The initial global model has zero weights (W=0, b=0) as set by LogisticRegression.__init__.
    """
    train_X, train_y, test_X, test_y = data
    if rounds == 0:
        n_features = 0
        n_classes = 0
        for i in range(n_clients):
            if len(train_X[i]) > 0:
                n_features = len(train_X[i][0])
                n_classes = len(set(train_y[i]))
                break
        global_model = LogisticRegression(n_features, n_classes)
        return {'round_accuracies': [], 'final_test_accuracy': 0.0, 'final_weights': global_model.copy_weights()}
    n_features = 0
    n_classes = 0
    for i in range(n_clients):
        if len(train_X[i]) > 0:
            n_features = len(train_X[i][0])
            n_classes = len(set(train_y[i]))
            break
    global_model = LogisticRegression(n_features, n_classes)
    round_accuracies: list[float] = []
    for round_idx in range(rounds):
        round_seed = int(rng.integers(0, 2 ** 31 - 1))
        participants = sample_stragglers(n_clients=n_clients, fraction=fraction, straggler_rate=straggler_rate, seed=round_seed)
        if participants:
            global_flat = global_model.copy_weights()
            weighted_sum = np.zeros(len(global_flat))
            total_samples = 0
            for client_idx in participants:
                local_X = train_X[client_idx]
                local_y = train_y[client_idx]
                n_local = len(local_X)
                if n_local == 0:
                    continue
                local_model = LogisticRegression(n_features, n_classes)
                local_model.set_weights(global_flat)
                local_model.local_train(X=local_X, y=local_y, w_global=global_flat, mu=0.0, lr=lr, epochs=local_epochs, batch_size=batch_size, rng=rng)
                local_flat = local_model.copy_weights()
                weighted_sum += np.array(local_flat) * n_local
                total_samples += n_local
            if total_samples > 0:
                new_global_flat = (weighted_sum / total_samples).tolist()
                global_model.set_weights(new_global_flat)
        accuracies: list[float] = []
        for i in range(n_clients):
            if len(test_X[i]) > 0 and len(test_y[i]) > 0:
                predictions = global_model.predict(test_X[i])
                correct = sum((1 for p, t in zip(predictions, test_y[i]) if p == t))
                accuracy = correct / len(test_y[i])
                accuracies.append(accuracy)
            else:
                accuracies.append(0.0)
        mean_accuracy = sum(accuracies) / len(accuracies) if accuracies else 0.0
        round_accuracies.append(mean_accuracy)
    final_weights = global_model.copy_weights()
    return {'round_accuracies': round_accuracies, 'final_test_accuracy': round_accuracies[-1] if round_accuracies else 0.0, 'final_weights': final_weights}
