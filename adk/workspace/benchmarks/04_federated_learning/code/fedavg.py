"""Implements the FedAvg algorithm: server broadcasts weights, selected clients train locally with no proximal term (mu=0), server averages results, simulating stragglers."""
import numpy as np
import numpy.typing as npt
from academic_blueprint import N_FEATURES, N_CLASSES, ROUNDS, LEARNING_RATE, LOCAL_EPOCHS, BATCH_SIZE
from local_trainer import train_local
from server import aggregate, select_participants, compute_mean_gradient_norm, compute_weight_variance

def run_fedavg(client_data: list, straggler_prob: float, seed: int) -> dict:
    """Runs the FedAvg federated learning algorithm for ROUNDS communication rounds over clients whose data is provided in client_data. Each element of client_data is a dict with keys 'X' (numpy float64 array of shape (n_i, N_FEATURES), the local features) and 'y' (numpy int64 array of shape (n_i,), local integer class labels in [0, N_CLASSES-1]), as produced by data_generator.generate_clients. The algorithm proceeds as follows for each round: (1) call server.select_participants with len(client_data), straggler_prob, and a seed derived deterministically from the input seed and the round index (e.g. seed + round_index) to obtain the list of participating client indices; (2) for each participating client, call local_trainer.train_local with that client's X, y, the current global weight matrix (initially zeros of shape (N_FEATURES, N_CLASSES)), mu=0.0, lr=LEARNING_RATE, local_epochs=LOCAL_EPOCHS, batch_size=BATCH_SIZE, and a per-client seed derived deterministically from the input seed, round index, and client index; (3) call server.aggregate on the returned weight arrays and sample counts to obtain the new global weights; (4) record the loss per round as the mean of the losses returned by participating clients; (5) compute and store the inter-round weight delta and weight variance using server functions. Two calls with identical arguments (same client_data, straggler_prob, seed) produce identical outputs. If no clients participate in a round, the global weights remain unchanged and the round loss is recorded as float('inf'). The return value is a dict with exactly the following keys: 'rounds' — a list of ROUNDS floats, each being the mean training loss across participating clients in that round (float('inf') if no client participated), ordered by round index from 0 to ROUNDS-1; 'final_loss' — a float equal to the last finite loss found by scanning rounds in reverse order (float('inf') if all rounds are inf); 'mean_gradient_norm' — a non-negative float equal to the result of server.compute_mean_gradient_norm on the full list of inter-round weight deltas (shape (N_FEATURES, N_CLASSES) each), computed over all rounds after the first; 'weight_variances' — a list of ROUNDS floats, each element being the result of server.compute_weight_variance between the global weights after round t and round t-1; the first element (round 0) is 0.0 since there is no prior global state. Edge cases: if client_data is empty, returns a dict with rounds=[inf]*ROUNDS, final_loss=inf, mean_gradient_norm=0.0, weight_variances=[0.0]*ROUNDS. If straggler_prob=1.0 all clients drop out every round and the same degenerate result occurs."""
    if len(client_data) == 0:
        return {'rounds': [float('inf')] * ROUNDS, 'final_loss': float('inf'), 'mean_gradient_norm': 0.0, 'weight_variances': [0.0] * ROUNDS}
    global_weights = np.zeros((N_FEATURES, N_CLASSES), dtype=np.float64)
    rounds: list = []
    weight_variances: list = []
    weight_updates: list = []
    prev_weights: np.ndarray | None = None
    for round_idx in range(ROUNDS):
        participants = select_participants(len(client_data), straggler_prob, seed + round_idx)
        if not participants:
            rounds.append(float('inf'))
            weight_variances.append(0.0)
            if prev_weights is None:
                prev_weights = global_weights.copy()
            continue
        models: list = []
        sample_counts: list = []
        losses: list = []
        for client_idx in participants:
            client = client_data[client_idx]
            X: npt.NDArray[np.float64] = client['X']
            y: npt.NDArray[np.int64] = client['y']
            client_seed = seed * 1000003 + round_idx * 10007 + client_idx
            new_weights, loss = train_local(X, y, global_weights, 0.0, LEARNING_RATE, LOCAL_EPOCHS, BATCH_SIZE, client_seed)
            models.append(new_weights)
            sample_counts.append(len(X))
            losses.append(loss)
        global_weights = aggregate(models, sample_counts)
        round_loss = float(np.mean(losses)) if losses else float('inf')
        rounds.append(round_loss)
        if prev_weights is None:
            weight_variances.append(0.0)
        else:
            weight_variances.append(compute_weight_variance(global_weights, prev_weights))
            weight_updates.append(global_weights - prev_weights)
        prev_weights = global_weights.copy()
    mean_gradient_norm = compute_mean_gradient_norm(weight_updates)
    final_loss = next((x for x in reversed(rounds) if x < float('inf')), float('inf'))
    return {'rounds': rounds, 'final_loss': final_loss, 'mean_gradient_norm': mean_gradient_norm, 'weight_variances': weight_variances}
