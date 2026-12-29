"""Orchestrates the federated learning simulation loop for FedAvg (mu=0) and FedProx with fixed mu, managing client selection, straggler simulation, local training, aggregation, and per-round test accuracy tracking."""
import numpy as np
import fl_parameters
from local_model import LogisticModel, train_local
from server import select_clients, select_stragglers, aggregate

def run_federation(mu_value: float, client_data: list[tuple[np.ndarray, np.ndarray]], X_test: np.ndarray, y_test: np.ndarray, seed: int) -> dict[str, list[float] | np.ndarray | str]:
    """Runs one complete federated learning simulation for N_ROUNDS communication rounds using either FedAvg (mu_value==0) or FedProx with a fixed mu_value > 0."""
    rng = np.random.default_rng(seed)
    global_model = LogisticModel()
    n_clients = len(client_data)
    accuracies: list[float] = []

    for _round in range(fl_parameters.N_ROUNDS):
        active_clients = select_clients(n_clients, fl_parameters.CLIENT_FRACTION, rng)
        stragglers = set(select_stragglers(active_clients, fl_parameters.STRAGGLER_FRACTION, rng))
        successful_clients = [c for c in active_clients if c not in stragglers]

        if successful_clients:
            global_weights = global_model.weights.copy()
            client_weights_list: list[np.ndarray] = []
            client_sizes: list[int] = []
            for idx in successful_clients:
                X_c, y_c = client_data[idx]
                model_i = LogisticModel(weights=global_weights.copy())
                updated_weights = train_local(
                    model_i, X_c, y_c, fl_parameters.LOCAL_EPOCHS, fl_parameters.LOCAL_LR,
                    global_weights=global_weights, mu=mu_value
                )
                client_weights_list.append(updated_weights)
                client_sizes.append(len(X_c))
            aggregated = aggregate(client_weights_list, client_sizes)
            global_model.weights = aggregated

        predictions = global_model.predict(X_test)
        accuracies.append(float(np.mean(predictions == y_test)))

    method = "fedavg" if mu_value == 0 else "fedprox_fixed"
    return {"method": method, "test_accuracies": accuracies, "final_weights": global_model.weights.copy()}
