"""Provides local model training functions (FedAvg and FedProx variants) for a softmax regression model, plus evaluation helpers (accuracy and cross-entropy loss) used in each round of the federated simulation."""
import numpy as np
from academic_blueprint.parameters import LEARNING_RATE, LOCAL_EPOCHS, BATCH_SIZE
EPSILON: float = 1e-12
DEFAULT_SEED: int = 42

def train_local_fedavg(X: np.ndarray, y: np.ndarray, global_weights: np.ndarray, n_epochs: int=LOCAL_EPOCHS, lr: float=LEARNING_RATE, batch_size: int=BATCH_SIZE, seed: int=DEFAULT_SEED) -> np.ndarray:
    """Performs local training on client data using the FedAvg objective (pure cross-entropy loss on local data, no proximal term). Starts from global_weights (a 1-D array of shape (n_features * n_classes + n_classes,) encoding concatenated weight matrix W of shape (n_features, n_classes) followed by bias vector b of shape (n_classes,)). Trains for n_epochs full passes over the local dataset using mini-batch stochastic gradient descent with batch_size samples per minibatch and learning rate lr. A numpy Generator is seeded with seed so that two calls with the same inputs and seed produce identical results. Returns the updated weights as a 1-D ndarray of the same shape as global_weights. Edge cases: if X is empty, returns global_weights unchanged; y must be integer class labels in [0, n_classes)."""
    if X.shape[0] == 0:
        return global_weights.copy()
    n_samples, n_features = X.shape
    n_classes = int(y.max()) + 1
    W, b = _unpack_weights(global_weights.copy(), n_features, n_classes)
    rng = np.random.default_rng(seed)
    for _ in range(n_epochs):
        indices = rng.permutation(n_samples)
        for start in range(0, n_samples, batch_size):
            batch_idx = indices[start:start + batch_size]
            grad_W, grad_b = _compute_cross_entropy_grad(X[batch_idx], y[batch_idx], W, b)
            W -= lr * grad_W
            b -= lr * grad_b
    return np.concatenate([W.ravel(), b])

def train_local_fedprox(X: np.ndarray, y: np.ndarray, global_weights: np.ndarray, mu: float, n_epochs: int=LOCAL_EPOCHS, lr: float=LEARNING_RATE, batch_size: int=BATCH_SIZE, seed: int=DEFAULT_SEED) -> np.ndarray:
    """Performs local training on client data using the FedProx objective: cross-entropy loss on local data plus a proximal regularization term (mu/2) * ||w - global_weights||^2, which penalizes deviation from the server model. The global_weights argument serves both as the initialization point and as the reference point for the proximal term. Training uses mini-batch SGD with batch_size samples per minibatch and learning rate lr for n_epochs full passes. A numpy Generator is seeded with seed so that two calls with the same inputs and seed produce identical results. Returns the updated weights as a 1-D ndarray of the same shape as global_weights. When mu=0 this is mathematically equivalent to train_local_fedavg. Edge cases: if X is empty, returns global_weights unchanged."""
    if X.shape[0] == 0:
        return global_weights.copy()
    n_samples, n_features = X.shape
    n_classes = int(y.max()) + 1
    W, b = _unpack_weights(global_weights.copy(), n_features, n_classes)
    W_ref, b_ref = _unpack_weights(global_weights, n_features, n_classes)
    rng = np.random.default_rng(seed)
    for _ in range(n_epochs):
        indices = rng.permutation(n_samples)
        for start in range(0, n_samples, batch_size):
            batch_idx = indices[start:start + batch_size]
            grad_W, grad_b = _compute_cross_entropy_grad(X[batch_idx], y[batch_idx], W, b)
            grad_W += mu * (W - W_ref)
            grad_b += mu * (b - b_ref)
            W -= lr * grad_W
            b -= lr * grad_b
    return np.concatenate([W.ravel(), b])

def predict_accuracy(weights: np.ndarray, X: np.ndarray, y: np.ndarray) -> float:
    """Evaluates the softmax classification accuracy of the model defined by weights on dataset X with true labels y. The weights array (shape (n_features * n_classes + n_classes,)) is reshaped into W (n_features, n_classes) and b (n_classes,). For each sample the predicted class is the argmax of X @ W + b (vectorized over all samples). Returns the fraction of correctly classified samples as a float in [0.0, 1.0]. Edge cases: if X is empty, returns 0.0."""
    if X.shape[0] == 0:
        return 0.0
    n_features = X.shape[1]
    n_classes = int((len(weights) + 1) / (n_features + 1))
    W, b = _unpack_weights(weights, n_features, n_classes)
    logits = X @ W + b
    predictions = np.argmax(logits, axis=1)
    return float(np.mean(predictions == y))

def compute_loss(weights: np.ndarray, X: np.ndarray, y: np.ndarray) -> float:
    """Computes the mean cross-entropy (log-loss) of the softmax model defined by weights on dataset X with true labels y. The weights array is reshaped identically to predict_accuracy. Softmax probabilities are computed with a numerically stable log-sum-exp (subtracting row-wise max before exponentiation). Adds EPSILON to clip probabilities before taking the logarithm to avoid log(0). Returns the mean cross-entropy loss as a non-negative float; lower is better. Edge cases: if X is empty, returns 0.0."""
    if X.shape[0] == 0:
        return 0.0
    n_features = X.shape[1]
    n_classes = int((len(weights) + 1) / (n_features + 1))
    W, b = _unpack_weights(weights, n_features, n_classes)
    logits = X @ W + b
    n_samples = X.shape[0]
    shifted = logits - logits.max(axis=1, keepdims=True)
    log_sum_exp = np.log(np.exp(shifted).sum(axis=1, keepdims=True))
    log_probs = shifted - log_sum_exp
    loss = -np.mean(log_probs[np.arange(n_samples), y])
    return float(loss)

def _softmax(logits: np.ndarray) -> np.ndarray:
    """Computes numerically stable softmax probabilities row-wise."""
    shifted = logits - logits.max(axis=1, keepdims=True)
    exp_shifted = np.exp(shifted)
    return exp_shifted / exp_shifted.sum(axis=1, keepdims=True)

def _unpack_weights(weights: np.ndarray, n_features: int, n_classes: int) -> tuple[np.ndarray, np.ndarray]:
    """Splits a flat weight vector into weight matrix W and bias vector b."""
    W = weights[:n_features * n_classes].reshape(n_features, n_classes)
    b = weights[n_features * n_classes:n_features * n_classes + n_classes].reshape(n_classes)
    return (W, b)

def _compute_cross_entropy_grad(X_batch: np.ndarray, y_batch: np.ndarray, W: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Computes gradients of mean cross-entropy loss w.r.t. W and b for a minibatch."""
    n = X_batch.shape[0]
    logits = X_batch @ W + b
    probs = _softmax(logits)
    one_hot = np.zeros_like(probs)
    one_hot[np.arange(n), y_batch] = 1.0
    diff = probs - one_hot
    grad_W = X_batch.T @ diff / n
    grad_b = diff.mean(axis=0)
    return (grad_W, grad_b)
