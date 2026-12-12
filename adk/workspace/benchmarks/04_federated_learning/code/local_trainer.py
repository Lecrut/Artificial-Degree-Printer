"""Implements local mini-batch SGD training on a client's data for multiclass logistic regression with optional proximal regularization."""
import numpy as np
import numpy.typing as npt
from academic_blueprint import N_FEATURES, N_CLASSES
EPS: float = 1e-08

def train_local(X: npt.NDArray[np.float64], y: npt.NDArray[np.int64], weights: npt.NDArray[np.float64], mu: float, lr: float, local_epochs: int, batch_size: int, seed: int) -> tuple[npt.NDArray[np.float64], float]:
    """Train a multiclass logistic regression model on client data starting from global weights using mini-batch SGD for local_epochs epochs, with optional proximal regularization. Returns a tuple (new_weights, loss) where new_weights is a numpy float64 array of shape (N_FEATURES, N_CLASSES) containing the updated weight matrix (one column per class), and loss is a float representing the mean cross-entropy loss computed on the client's full dataset with the final trained weights (after all epochs), in natural-log units, always >= 0. The loss is computed with the updated weights, not the initial ones. X is a numpy float64 array of shape (n_i, N_FEATURES) where n_i is the number of local samples on this client; y is a numpy int64 array of shape (n_i,) containing integer class indices in [0, N_CLASSES-1] (not one-hot vectors). Consumers extract X and y from each client dict returned by data_generator.generate_clients (e.g. np.stack([s['X'] for s in client_samples]) and np.array([s['y'] for s in client_samples])) and pass the stacked arrays. The weights argument is the global weight matrix of shape (N_FEATURES, N_CLASSES) broadcast by the server and remains constant throughout local training (it is not modified in place). When mu > 0 the local objective includes the proximal term (mu/2)*||w - weights||^2_F, penalising deviation from the broadcast global weights; when mu == 0 the proximal term is disabled and training reduces to standard local SGD (FedAvg behaviour). The client's local samples are processed in random mini-batches of up to batch_size samples; if len(X) < batch_size the full dataset forms a single batch. A dedicated numpy Generator is created from the provided seed for batch shuffling, so two calls with identical arguments (same X, y, weights, mu, lr, local_epochs, batch_size, seed) return identical new_weights and loss. If len(X) == 0 the function returns (weights.copy(), float('inf')). The softmax computation is numerically stable: for each sample the logit vector is shifted by its maximum before exponentiation, preventing overflow for large logit values. Gradients from the proximal term are added to each mini-batch gradient step as mu * (w - weights_init), where weights_init is the global weight matrix passed in the weights argument."""
    n_samples = len(X)
    if n_samples == 0:
        return (weights.copy(), float('inf'))
    weights_init = weights.copy()
    w = weights_init.copy()
    rng = np.random.default_rng(seed)
    for _epoch in range(local_epochs):
        indices = rng.permutation(n_samples)
        for batch_start in range(0, n_samples, batch_size):
            batch_indices = indices[batch_start:batch_start + batch_size]
            X_batch = X[batch_indices]
            y_batch = y[batch_indices]
            batch_sz = len(batch_indices)
            logits = X_batch @ w
            logits = logits - np.max(logits, axis=1, keepdims=True)
            exp_logits = np.exp(logits)
            exp_logits += EPS
            probs = exp_logits / np.sum(exp_logits, axis=1, keepdims=True)
            one_hot = np.zeros((batch_sz, N_CLASSES), dtype=np.float64)
            one_hot[np.arange(batch_sz), y_batch] = 1.0
            grad = X_batch.T @ (probs - one_hot) / batch_sz
            if mu > 0.0:
                grad = grad + mu * (w - weights_init)
            w = w - lr * grad
    logits = X @ w
    logits = logits - np.max(logits, axis=1, keepdims=True)
    exp_logits = np.exp(logits)
    exp_logits += EPS
    probs = exp_logits / np.sum(exp_logits, axis=1, keepdims=True)
    probs_clipped = np.clip(probs[np.arange(n_samples), y], EPS, 1.0)
    loss = float(-np.mean(np.log(probs_clipped)))
    return (w, loss)
