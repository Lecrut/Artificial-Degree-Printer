"""Implement the federated server that coordinates training rounds, aggregates client models via weighted averaging, tracks global metrics, and supports both FedAvg and FedProx aggregation logic."""
import numpy as np
from client import Client
from straggler import select_participating_clients
from model import LocalModel
from parameters import N_CLIENTS, N_CLASSES, N_FEATURES, RANDOM_SEED
N_CLIENTS_TOTAL: int = N_CLIENTS

class Server:
    """Orchestrates the federated learning process by holding a global model, coordinating per-round client participation (with optional straggler simulation), triggering local training via Client instances, aggregating returned model parameters through weighted averaging, and evaluating the global model on a held-out test set."""
    global_coef: np.ndarray | None
    global_intercept: np.ndarray | None
    round_history: list
    n_clients: int
    clients: list

    def __init__(self, n_clients: int, clients: list) -> None:
        """Initialize the server with the total number of clients and a list of Client objects (indexed 0 … n_clients-1). Store them internally. Set global_coef and global_intercept to None until the first successful round. Initialize round_history as an empty list."""
        self.n_clients = n_clients
        self.clients = clients
        self.global_coef = None
        self.global_intercept = None
        self.round_history = []
        self._round_counter: int = 0
        self._base_seed: int = RANDOM_SEED + n_clients

    def initialize_global_model(self) -> None:
        """Initialize the global model parameters to zero matrices: global_coef becomes a numpy array of shape [N_CLASSES, N_FEATURES] filled with zeros, and global_intercept becomes a numpy array of shape [N_CLASSES] filled with zeros. This represents the state before any client has trained. Call this once before the first round. Calling it again resets the parameters to zeros but does not clear round_history."""
        self.global_coef = np.zeros((N_CLASSES, N_FEATURES))
        self.global_intercept = np.zeros(N_CLASSES)

    def run_round(self, client_models: list, weights: list) -> tuple:
        """Perform a single federated training round with weighted averaging and drift computation."""
        participating = [(model[0], model[1], w) for model, w in zip(client_models, weights) if model is not None and isinstance(model, tuple) and (len(model) == 2) and (model[0] is not None)]
        n_participating = len(participating)
        if n_participating == 0:
            self.round_history.append({'round': self._round_counter, 'accuracy': -1.0, 'n_participating': 0, 'drift': 0.0})
            self._round_counter += 1
            return (None, None)
        part_weights = np.array([w for _, _, w in participating], dtype=float)
        weight_sum = part_weights.sum()
        if weight_sum <= 0.0:
            normalized = np.ones(n_participating) / n_participating
        else:
            normalized = part_weights / weight_sum
        coef_sum = np.zeros_like(np.asarray(participating[0][0], dtype=float))
        intercept_sum = np.zeros_like(np.asarray(participating[0][1], dtype=float))
        for entry in zip(participating, normalized):
            model_entry, w_norm = entry
            _c, _i, _w = model_entry
            coef_sum += w_norm * np.asarray(_c, dtype=float)
            intercept_sum += w_norm * np.asarray(_i, dtype=float)
        drift = 0.0
        if n_participating >= 2:
            for entry in zip(participating, normalized):
                model_entry, w_norm = entry
                _c, _i, _w = model_entry
                coef_arr = np.asarray(_c, dtype=float)
                drift += w_norm * float(np.sum((coef_arr - coef_sum) ** 2))
            drift = float(np.sqrt(drift))
        self.global_coef = coef_sum
        self.global_intercept = intercept_sum
        self.round_history.append({'round': self._round_counter, 'accuracy': -1.0, 'n_participating': n_participating, 'drift': drift})
        self._round_counter += 1
        return (self.global_coef, self.global_intercept)

    def aggregate(self, client_models: list, weights: list) -> tuple:
        """Compute the weighted-average aggregation of client models without updating the server's global state."""
        participating = [(model[0], model[1], w) for model, w in zip(client_models, weights) if model is not None and isinstance(model, tuple) and (len(model) == 2) and (model[0] is not None)]
        if len(participating) == 0:
            return (None, None)
        part_weights = np.array([w for _, _, w in participating], dtype=float)
        weight_sum = part_weights.sum()
        if weight_sum <= 0.0:
            normalized = np.ones(len(participating)) / len(participating)
        else:
            normalized = part_weights / weight_sum
        coef_sum = np.zeros_like(np.asarray(participating[0][0], dtype=float))
        intercept_sum = np.zeros_like(np.asarray(participating[0][1], dtype=float))
        for entry in zip(participating, normalized):
            model_entry, w_norm = entry
            _c, _i, _w = model_entry
            coef_sum += w_norm * np.asarray(_c, dtype=float)
            intercept_sum += w_norm * np.asarray(_i, dtype=float)
        return (coef_sum, intercept_sum)

    def evaluate(self, global_weights: tuple, test_x: np.ndarray, test_y: np.ndarray) -> float:
        """Evaluate a given set of global model weights on a test dataset. global_weights is a tuple (coef, intercept) where coef is np.ndarray of shape [n_classes, n_features] and intercept is np.ndarray of shape [n_classes]. test_x is a 2D array of shape [n_test, n_features], test_y is a 1D array of shape [n_test] with integer class labels. Constructs a temporary LocalModel, sets the provided parameters via set_parameters, predicts on test_x, and returns the classification accuracy as a float in [0.0, 1.0]. If global_weights is (None, None), returns 0.0. If test_x is empty, returns 0.0."""
        coef, intercept = global_weights
        if coef is None or intercept is None:
            return 0.0
        if test_x.shape[0] == 0:
            return 0.0
        model = LocalModel()
        model.set_parameters(coef, intercept)
        predictions = model.predict(test_x)
        accuracy = float(np.mean(predictions == test_y))
        return accuracy

    def execute_round(self, straggler_fraction: float, mu: float, test_x: np.ndarray, test_y: np.ndarray) -> dict:
        """High-level convenience method that performs one complete federated round: (1) calls select_participating_clients with N_CLIENTS, straggler_fraction, and a seed derived from a counter and an internal base seed (set at construction) to determine which clients participate, (2) calls train_local on each participating Client with the current global_coef, global_intercept, and mu, collecting (coef, intercept) tuples, (3) assigns uniform weights (1/n_clients) to all clients, substituting None for non-participating clients, (4) calls run_round with the collected models and weights, (5) evaluates the aggregated model on (test_x, test_y) and updates the 'accuracy' field of the last round_history entry, (6) returns the dict appended to round_history (same keys as described in __init__). Raises ValueError if global_coef is None (initialize_global_model must be called first)."""
        if self.global_coef is None or self.global_intercept is None:
            raise ValueError('Global model not initialized. Call initialize_global_model() first.')
        seed = self._round_counter + self._base_seed
        participating_indices = select_participating_clients(N_CLIENTS, straggler_fraction, seed)
        participating_set = set(participating_indices)
        client_models: list = []
        for i in range(self.n_clients):
            if i in participating_set:
                model = self.clients[i].train_local(self.global_coef, self.global_intercept, mu)
                client_models.append(model)
            else:
                client_models.append(None)
        uniform_weight = 1.0 / self.n_clients if self.n_clients > 0 else 0.0
        weights = [uniform_weight] * self.n_clients
        run_round_result = self.run_round(client_models, weights)
        accuracy = self.evaluate(run_round_result, test_x, test_y)
        self.round_history[-1]['accuracy'] = accuracy
        return self.round_history[-1]

    def get_global_model(self) -> tuple:
        """Return the current global model parameters as a tuple (coef, intercept). Returns (None, None) if initialize_global_model has not been called or no round has completed successfully. The returned arrays are copies, so mutating them does not affect the server's internal state."""
        if self.global_coef is None or self.global_intercept is None:
            return (None, None)
        return (self.global_coef.copy(), self.global_intercept.copy())

    def get_round_history(self) -> list:
        """Return the full round_history list. Each element is a dict with keys 'round' (int), 'accuracy' (float), 'n_participating' (int), 'drift' (float). The list is ordered by round index ascending. Returns an empty list if no rounds have been executed. The returned list is a shallow copy."""
        return list(self.round_history)
