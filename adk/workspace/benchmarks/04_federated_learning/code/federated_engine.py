"""Orchestrate the full federated learning loop: per-round client selection via straggler simulation, local training dispatch on client models, server-side aggregation, and metric collection (test accuracy, convergence round) over a single experiment run."""
import numpy as np
from model import LogisticModel
from fedavg import FedAvgTrainer
from fedprox import FedProxTrainer
from adaptive_fedprox import AdaptiveFedProxTrainer
from straggler_simulator import select_active_clients
CONVERGENCE_THRESHOLD: float = 0.001
WARMUP_ROUNDS: int = 5
CONVERGENCE_WINDOW: int = 3

def run_experiment(method_name: str, trainer: FedAvgTrainer | FedProxTrainer | AdaptiveFedProxTrainer, client_data: list[tuple[np.ndarray, np.ndarray]], global_test: tuple[np.ndarray, np.ndarray], num_rounds: int, straggler_count: int, seed: int) -> dict:
    """Run a single federated learning experiment for one method over the specified number of communication rounds and return collected metrics.

    The function executes the following loop for each round r in [0, num_rounds):
    1. Call select_active_clients(total_clients, straggler_count, seed, r) to obtain the list of active client indices for this round.
    2. For each active client, retrieve its local data (X_i, y_i) from client_data, construct or reuse a LogisticModel initialized with the global model weights (for FedAvg) or the current global model weights (for FedProx/AdaptiveFedProx), and call LogisticModel.local_train on the client's data with the trainer's learning_rate, local_epochs, and (if applicable) the proximal mu and global model weights as proximal reference.
    3. Collect all trained client models and their sample counts, then call trainer.server_round(client_models, client_samples) (passing global_model as an additional argument for FedProxTrainer) to obtain aggregated global model parameters (W_agg, b_agg).
    4. Update the global model's weights to (W_agg, b_agg).
    5. Evaluate the global model on global_test using LogisticModel.predict and compute test accuracy as the fraction of correctly classified samples.
    6. Record the round index and test accuracy.

    After all rounds, compute convergence_rounds as the first round index at which test accuracy enters a plateau: defined as the smallest round r >= WARMUP_ROUNDS such that |accuracy[r] - mean(accuracy[max(0, r-CONVERGENCE_WINDOW):r+1])| < CONVERGENCE_THRESHOLD for all subsequent rounds up to num_rounds. If no such round exists, set convergence_rounds to num_rounds.

    Returns a dict with exactly the following keys:
    - 'method': str — the method_name passed in (e.g. 'fedavg', 'fedprox', 'adaptive_fedprox').
    - 'accuracies': list[float] — test accuracy at each round, length num_rounds, each value in [0.0, 1.0].
    - 'final_accuracy': float — test accuracy at the last round (round num_rounds - 1).
    - 'convergence_rounds': int — the first round at which accuracy plateaus (see above); equals num_rounds if convergence is never reached.
    - 'mu_history': list[float] — for adaptive_fedprox, the adaptive mu values computed at each round; for fedprox, the fixed mu repeated for each round; for fedavg, a list of 0.0 for each round. Length num_rounds.

    The seed parameter is forwarded to select_active_clients for reproducible straggler selection. Two calls with identical arguments and the same seed produce identical results. The function does not modify client_data or global_test in place. If client_data is empty or global_test is empty, raises ValueError. If num_rounds <= 0, raises ValueError."""
    raise NotImplementedError
