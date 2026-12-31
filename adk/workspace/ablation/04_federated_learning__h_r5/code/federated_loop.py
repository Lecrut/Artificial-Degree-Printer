"""Orchestrate the full federated experiment for one method and one Dirichlet alpha level: initialise data partition, run the communication loop calling client training and server aggregation each round, and return per-round accuracy history."""
import parameters
from data_partition import generate_synthetic_data, dirichlet_partition, create_global_test_set
from client_trainer import local_train_fedavg, local_train_fedprox, compute_accuracy
from server import select_clients, apply_stragglers, aggregate
from adaptive_mu import compute_deviation, update_mu
import numpy as np

def run_federated(method: str, alpha: float, rep_seed: int) -> dict:
    """Execute one complete federated-learning run and return method, alpha, final accuracy, and per-round accuracy history."""
    if method not in parameters.METHOD_LEVELS:
        raise ValueError(f"Unknown method '{method}'. Must be one of {parameters.METHOD_LEVELS}")
    overrides: dict[str, int] = getattr(parameters, 'SMOKE_OVERRIDES', {})
    n_clients: int = overrides.get('N_CLIENTS', parameters.N_CLIENTS)
    n_rounds: int = overrides.get('N_ROUNDS', parameters.N_ROUNDS)
    X_all, y_all = generate_synthetic_data(parameters.N_CLASSES, parameters.N_FEATURES, parameters.N_SAMPLES_PER_CLASS, rep_seed)
    X_test, y_test = create_global_test_set(X_all, y_all, parameters.TEST_FRACTION, rep_seed)
    test_rng: np.random.Generator = np.random.default_rng(rep_seed)
    test_mask = np.zeros(len(X_all), dtype=bool)
    for cls in range(parameters.N_CLASSES):
        cls_indices = np.where(y_all == cls)[0]
        n_test = int(np.floor(len(cls_indices) * parameters.TEST_FRACTION))
        if n_test > 0:
            test_mask[test_rng.choice(cls_indices, size=n_test, replace=False)] = True
    X_train = X_all[~test_mask]
    y_train = y_all[~test_mask]
    client_data = dirichlet_partition(X_train, y_train, n_clients, alpha, rep_seed + 1)
    global_weights = np.zeros((parameters.N_FEATURES, parameters.N_CLASSES))
    if method == 'fedavg':
        mu: float = 0.0
    elif method == 'fedprox_fixed':
        mu = parameters.MU_FEDPROX_VALUE
    else:
        mu = parameters.ADAPTIVE_MU_INIT
    accuracy_history: list[float] = []
    for t in range(n_rounds):
        selected = select_clients(n_clients, parameters.FRACTION_SELECTED, rep_seed * 1000003 + t)
        surviving = apply_stragglers(selected, parameters.STRAGGLER_RATE, rep_seed * 1000003 + t + 500000)
        client_models: list[np.ndarray] = []
        client_indices: list[int] = []
        client_sample_counts: list[int] = []
        for ci in surviving:
            X_client: np.ndarray
            y_client: np.ndarray
            X_client, y_client = client_data[ci]
            client_seed: int = rep_seed * 1000003 + t * 10007 + ci
            if method == 'fedavg':
                trained, _ = local_train_fedavg(global_weights.copy(), X_client, y_client, parameters.LOCAL_EPOCHS, parameters.LOCAL_LR, client_seed)
            else:
                trained, _ = local_train_fedprox(global_weights.copy(), global_weights, X_client, y_client, parameters.LOCAL_EPOCHS, parameters.LOCAL_LR, mu, client_seed)
            client_models.append(trained)
            client_indices.append(ci)
            client_sample_counts.append(len(y_client))
        global_weights_before = global_weights.copy()
        global_weights, _ = aggregate(client_models, client_indices, client_data, global_weights_before)
        if method == 'adaptive_fedprox':
            deviation = compute_deviation(global_weights_before, client_models, client_sample_counts)
            mu = update_mu(mu, deviation, parameters.ADAPTIVE_MU_THRESHOLD, parameters.ADAPTIVE_MU_GAMMA, parameters.ADAPTIVE_MU_DECAY, parameters.ADAPTIVE_MU_MIN, parameters.ADAPTIVE_MU_MAX)
        acc = compute_accuracy(global_weights, X_test, y_test)
        accuracy_history.append(acc)
    return {'method': method, 'alpha': alpha, 'final_acc': accuracy_history[-1], 'accuracy_history': accuracy_history}
