"""Implement the proposed Adaptive FedProx method that dynamically adjusts the proximal parameter mu based on inter-client gradient divergence, increasing regularization when clients drift apart."""
import numpy as np
from client import Client
from server import Server
from parameters import N_CLIENTS, N_ROUNDS, ADAPTIVE_MU_MIN, ADAPTIVE_MU_MAX, ADAPTIVE_MU_ADAPTATION_RATE

def run_adaptive_fedprox(data_partition: list, test_data: tuple, straggler_fraction: float, seed: int) -> list:
    """Run the complete Adaptive FedProx algorithm over N_ROUNDS rounds and return the per-round history."""
    test_x, test_y = test_data
    clients = [Client(i, x_i, y_i) for i, (x_i, y_i) in enumerate(data_partition)]
    server = Server(N_CLIENTS, clients)
    server.initialize_global_model()
    history = []
    for t in range(N_ROUNDS):
        if t == 0:
            current_mu = ADAPTIVE_MU_MIN
        else:
            previous_drift = history[-1]['drift']
            current_mu = _compute_adaptive_mu(previous_drift, history[-1]['mu'])
        round_dict = server.execute_round(straggler_fraction, current_mu, test_x, test_y)
        round_dict['mu'] = float(current_mu)
        history.append(round_dict)
    return history

def _compute_adaptive_mu(previous_drift: float, current_mu: float) -> float:
    """Compute the adaptive proximal parameter mu for the next round based on the measured client drift and the previous mu value. previous_drift is the drift value from the most recent round (float, non-negative, as recorded in the round history 'drift' key). current_mu is the mu value used in that same round (float, non-negative). The function returns a new mu value clamped to [ADAPTIVE_MU_MIN, ADAPTIVE_MU_MAX] using the formula: raw_mu = current_mu + previous_drift * ADAPTIVE_MU_ADAPTATION_RATE, then mu = min(ADAPTIVE_MU_MAX, max(ADAPTIVE_MU_MIN, raw_mu)). The adaptation rate controls how aggressively mu increases when clients diverge: a higher rate makes mu increase faster when clients diverge, while a lower rate produces a more conservative adaptation. The new mu is computed relative to the previous setting so the adaptation is stateful. When previous_drift is 0.0 (e.g. fewer than two clients participated), raw_mu equals current_mu and the function returns current_mu clamped to [ADAPTIVE_MU_MIN, ADAPTIVE_MU_MAX]. When previous_drift is very large, the result is clamped to ADAPTIVE_MU_MAX. The returned value is always in the closed interval [ADAPTIVE_MU_MIN, ADAPTIVE_MU_MAX]."""
    raw_mu = current_mu + previous_drift * ADAPTIVE_MU_ADAPTATION_RATE
    mu = min(ADAPTIVE_MU_MAX, max(ADAPTIVE_MU_MIN, raw_mu))
    return mu
