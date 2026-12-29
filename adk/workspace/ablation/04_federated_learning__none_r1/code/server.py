"""Orchestrates federated learning rounds: selects active and straggler clients each round, invokes local training, aggregates weights via sample-weighted averaging, and tracks per-round test accuracy and round-to-round accuracy change for downstream metric computation."""
import numpy as np
from parameters import N_CLIENTS, N_FEATURES, N_CLASSES, N_ROUNDS, LOCAL_EPOCHS, LEARNING_RATE, BATCH_SIZE, MU_VALUE, STRAGGLER_FRACTION
from client import train_local
DEFAULT_N_ROUNDS: int = N_ROUNDS
DEFAULT_LR: float = LEARNING_RATE
DEFAULT_LOCAL_EPOCHS: int = LOCAL_EPOCHS
DEFAULT_BATCH_SIZE: int = BATCH_SIZE
DEFAULT_MU: float = MU_VALUE
DEFAULT_STRAGGLER_FRACTION: float = STRAGGLER_FRACTION

def run_federation(client_data: list, n_rounds: int=DEFAULT_N_ROUNDS, n_clients: int=N_CLIENTS, mu: float=DEFAULT_MU, straggler_fraction: float=DEFAULT_STRAGGLER_FRACTION, lr: float=DEFAULT_LR, local_epochs: int=DEFAULT_LOCAL_EPOCHS, batch_size: int=DEFAULT_BATCH_SIZE, seed: int=0) -> dict:
    """Orchestrates n_rounds of federated learning over n_clients clients and returns per-round metrics plus the final global model."""
    n_features = N_FEATURES
    n_classes = N_CLASSES
    if n_classes == 0:
        n_classes = 0
        for c in client_data:
            labels_c = c['labels']
            if isinstance(labels_c, tuple):
                labels_c = labels_c[1]
            if labels_c is not None and len(labels_c) > 0:
                n_classes = int(np.max(labels_c)) + 1
                break
    if n_classes == 0:
        n_classes = 1
    n_classes = max(n_classes, N_CLASSES)
    global_weights = np.zeros((n_features, n_classes))
    round_accuracies: list[float] = []
    round_accuracy_deltas: list[float] = []
    for t in range(n_rounds):
        rng = np.random.default_rng(seed + t)
        indices = rng.permutation(n_clients)
        n_stragglers = int(straggler_fraction * n_clients)
        straggler_set = set(indices[:n_stragglers].tolist())
        active_weights: list[np.ndarray] = []
        active_samples: list[int] = []
        for i in range(n_clients):
            if i in straggler_set:
                continue
            data_i = client_data[i]['data']
            labels_i = client_data[i]['labels']
            if isinstance(data_i, tuple):
                data_i = data_i[0]
            if isinstance(labels_i, tuple):
                labels_i = labels_i[1]
            if labels_i is None or len(labels_i) == 0:
                active_samples.append(0)
                active_weights.append(np.zeros_like(global_weights))
                continue
            n_cls_local = max(int(np.max(labels_i)) + 1, global_weights.shape[1])
            if n_cls_local > global_weights.shape[1]:
                global_weights = np.hstack([global_weights, np.zeros((global_weights.shape[0], n_cls_local - global_weights.shape[1]))])
            client_seed = seed * 1000 + i
            result = train_local(data_i, labels_i, global_weights, local_epochs, lr, mu, batch_size, client_seed)
            active_weights.append(result['weights'])
            active_samples.append(result['n_samples'])
        total_active_samples = sum(active_samples)
        if total_active_samples > 0:
            new_weights = np.zeros_like(global_weights)
            for w, n in zip(active_weights, active_samples):
                new_weights += n / total_active_samples * w
            global_weights = new_weights
        all_preds: list[np.ndarray] = []
        all_true: list[np.ndarray] = []
        for i in range(n_clients):
            test_data = client_data[i]['test_data']
            test_labels = client_data[i]['test_labels']
            if isinstance(test_data, tuple):
                test_data = test_data[0]
            if isinstance(test_labels, tuple):
                test_labels = test_labels[1]
            if test_data is not None and test_data.shape[0] > 0:
                preds = np.argmax(test_data @ global_weights, axis=1)
                all_preds.append(preds)
                all_true.append(test_labels)
        if all_true:
            concat_preds = np.concatenate(all_preds)
            concat_true = np.concatenate(all_true)
            acc = float(np.sum(concat_preds == concat_true)) / float(len(concat_true))
        else:
            acc = 0.0
        round_accuracies.append(acc)
        if t > 0:
            delta = abs(round_accuracies[t] - round_accuracies[t - 1])
            round_accuracy_deltas.append(delta)
    return {'final_weights': global_weights, 'round_accuracies': round_accuracies, 'round_accuracy_deltas': round_accuracy_deltas}
