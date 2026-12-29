"""Implement the FedAvg baseline: local SGD on each active client followed by sample-weighted averaging of model parameters at the server, recording per-round test accuracy and loss for convergence analysis."""
from model import LogisticRegression
import numpy as np

def train_fedavg(global_model: LogisticRegression, client_data: dict, test_data: dict, num_rounds: int, active_clients: list, lr: float, local_epochs: int, batch_size: int, rng: np.random.Generator) -> dict:
    """Run the FedAvg algorithm for num_rounds communication rounds."""
    if num_rounds == 0:
        return {'round_accuracies': [], 'round_losses': 0.0, 'round_train_losses': [], 'active_clients': list(active_clients)}
    round_accuracies: list[float] = []
    round_train_losses: list[float] = []
    for _round in range(num_rounds):
        snap_W = np.copy(global_model.W)
        snap_b = np.copy(global_model.b)
        client_ws: list[np.ndarray] = []
        client_bs: list[np.ndarray] = []
        client_ns: list[int] = []
        train_losses: list[float] = []
        for cid in active_clients:
            global_model.W = np.copy(snap_W)
            global_model.b = np.copy(snap_b)
            X_k = client_data[cid]['X']
            y_k = client_data[cid]['y']
            n_k = len(y_k)
            for epoch in range(local_epochs):
                indices = rng.permutation(n_k)
                for start in range(0, n_k, batch_size):
                    batch_idx = indices[start:start + batch_size]
                    grad = global_model.gradient(X_k[batch_idx], y_k[batch_idx])
                    global_model.W = global_model.W - lr * grad['W']
                    global_model.b = global_model.b - lr * grad['b']
            train_losses.append(global_model.loss(X_k, y_k))
            client_ws.append(np.copy(global_model.W))
            client_bs.append(np.copy(global_model.b))
            client_ns.append(n_k)
        if train_losses:
            round_train_losses.append(float(np.mean(train_losses)))
        else:
            round_train_losses.append(0.0)
        n_total = sum(client_ns)
        if n_total > 0:
            W_global = np.zeros_like(snap_W)
            b_global = np.zeros_like(snap_b)
            for w, b, n in zip(client_ws, client_bs, client_ns):
                weight = n / n_total
                W_global += weight * w
                b_global += weight * b
            global_model.W = W_global
            global_model.b = b_global
        acc = global_model.accuracy(test_data['X'], test_data['y'])
        round_accuracies.append(acc)
    final_loss = float(global_model.loss(test_data['X'], test_data['y']))
    return {'round_accuracies': round_accuracies, 'round_losses': final_loss, 'round_train_losses': round_train_losses, 'active_clients': list(active_clients)}
