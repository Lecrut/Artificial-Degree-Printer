"""Implement local training for a single client: standard SGD for FedAvg and proximal SGD with a regularisation penalty for FedProx variants on multinomial logistic regression, plus an accuracy-evaluation utility."""
import numpy as np

def local_train_fedavg(weights: np.ndarray, X_client: np.ndarray, y_client: np.ndarray, n_epochs: int, lr: float, seed: int) -> tuple[np.ndarray, float]:
    """Train a multinomial logistic-regression model on local data using standard SGD without any proximal regularisation."""
    if X_client.shape[0] == 0:
        return (weights.copy(), 0.0)
    rng = np.random.default_rng(seed)
    w = weights.copy()
    n_classes = w.shape[1]
    for _ in range(n_epochs):
        indices = rng.permutation(X_client.shape[0])
        for idx in indices:
            x_i = X_client[idx].reshape(1, -1)
            logits = x_i @ w
            probs = _softmax(logits)
            one_hot = np.zeros((1, n_classes))
            one_hot[0, y_client[idx]] = 1.0
            gradient = x_i.T @ (probs - one_hot)
            w -= lr * gradient
    final_loss = _compute_cross_entropy(w, X_client, y_client)
    return (w, final_loss)

def local_train_fedprox(weights: np.ndarray, global_weights: np.ndarray, X_client: np.ndarray, y_client: np.ndarray, n_epochs: int, lr: float, mu: float, seed: int) -> tuple[np.ndarray, float]:
    """Train a multinomial logistic-regression model on local data using proximal SGD, which adds a quadratic penalty (mu/2)*||w - w_global||_F^2 to the cross-entropy loss, pulling local updates toward the global model."""
    if X_client.shape[0] == 0:
        return (weights.copy(), 0.0)
    rng = np.random.default_rng(seed)
    w = weights.copy()
    n_classes = w.shape[1]
    for _ in range(n_epochs):
        indices = rng.permutation(X_client.shape[0])
        for idx in indices:
            x_i = X_client[idx].reshape(1, -1)
            logits = x_i @ w
            probs = _softmax(logits)
            one_hot = np.zeros((1, n_classes))
            one_hot[0, y_client[idx]] = 1.0
            ce_gradient = x_i.T @ (probs - one_hot)
            proximal_gradient = mu * (w - global_weights)
            w -= lr * (ce_gradient + proximal_gradient)
    final_loss = _compute_cross_entropy(w, X_client, y_client)
    return (w, final_loss)

def compute_accuracy(weights: np.ndarray, X: np.ndarray, y: np.ndarray) -> float:
    """Compute classification accuracy of a multinomial logistic-regression model.

    weights is a 2-D array of shape (n_features, n_classes); X has shape (n_samples, n_features);
    y is a 1-D integer array of shape (n_samples,) with true class labels in {0, ..., n_classes-1}.
    For each sample the predicted class is the argmax of the softmax logits X[i] @ weights.
    Returns a float in [0, 1] representing the fraction of correctly classified samples.
    If X is empty the function returns 0.0.
    """
    if X.shape[0] == 0:
        return 0.0
    logits = X @ weights
    predicted = np.argmax(logits, axis=1)
    correct = np.sum(predicted == y)
    return float(correct / X.shape[0])

def _softmax(logits: np.ndarray) -> np.ndarray:
    """Compute numerically stable softmax probabilities from logit values."""
    shifted = logits - np.max(logits, axis=-1, keepdims=True)
    exp_vals = np.exp(shifted)
    return exp_vals / np.sum(exp_vals, axis=-1, keepdims=True)

def _compute_cross_entropy(w: np.ndarray, X: np.ndarray, y: np.ndarray) -> float:
    """Compute mean cross-entropy loss over all samples given weight matrix and data."""
    logits = X @ w
    probs = _softmax(logits)
    n_classes = w.shape[1]
    one_hot = np.zeros((X.shape[0], n_classes))
    for i in range(len(y)):
        one_hot[i, y[i]] = 1.0
    eps = 1e-12
    loss = -np.mean(np.sum(one_hot * np.log(probs + eps), axis=1))
    return float(loss)
