"""Implements a lightweight multi-class logistic regression model with support for local training and evaluation using NumPy."""
import numpy as np

class LogisticRegression:
    """A multi-class logistic regression model using one-hot encoding for the softmax output."""
    n_features: int

    def __init__(self, n_features: int) -> None:
        """Initializes the model with the number of input features."""
        self.n_features = n_features

    def predict(self, X: np.ndarray, weights: np.ndarray, bias: np.ndarray) -> np.ndarray:
        """Computes the predicted class labels for input features. X is a 2D array of shape (n_samples, n_features), weights is 2D (n_classes, n_features), and bias is 1D (n_classes,). Returns a 1D array of integers in [0, n_classes). Deterministic."""
        logits = X @ weights.T + bias
        return np.argmax(logits, axis=1)

    def fit(self, X: np.ndarray, y: np.ndarray, weights: np.ndarray, bias: np.ndarray, lr: float, n_epochs: int, batch_size: int, seed: int) -> tuple:
        """Performs local training via mini-batch gradient descent. X is (n_samples, n_features), y is 1D integer labels, weights is 2D (n_classes, n_features), bias is 1D (n_classes,). Uses the seed for shuffling mini-batches to ensure determinism. Returns a tuple of the updated weights and bias arrays. Two calls with the same inputs and seed return the same result."""
        n_samples, _ = X.shape
        n_classes = weights.shape[0]
        rng = np.random.default_rng(seed)
        for _ in range(n_epochs):
            perm = rng.permutation(n_samples)
            for i in range(0, n_samples, batch_size):
                batch_idx = perm[i:i + batch_size]
                X_batch = X[batch_idx]
                y_batch = y[batch_idx]
                logits = X_batch @ weights.T + bias
                logits -= np.max(logits, axis=1, keepdims=True)
                probs = np.exp(logits)
                probs /= probs.sum(axis=1, keepdims=True)
                y_one_hot = np.zeros_like(probs)
                y_one_hot[np.arange(len(y_batch)), y_batch] = 1.0
                grad_logits = (probs - y_one_hot) / len(y_batch)
                grad_weights = grad_logits.T @ X_batch
                grad_bias = grad_logits.sum(axis=0)
                weights -= lr * grad_weights
                bias -= lr * grad_bias
        return (weights, bias)
