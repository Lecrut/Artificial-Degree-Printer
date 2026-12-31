"""Implements a multiclass logistic regression model trained via full-batch gradient descent with optional proximal (FedProx) regularization toward an initial weight vector."""
import numpy as np
from params import INIT_WEIGHT_SCALE
_EPS: float = 1e-12

class LogisticModel:
    """Multiclass logistic regression with softmax output, trainable via local full-batch gradient-descent epochs with optional proximal regularization toward an initial weight vector."""
    weights: np.ndarray
    bias: np.ndarray

    def __init__(self, n_features: int, n_classes: int, rng: np.random.Generator) -> None:
        """Initialises weights (shape (n_features, n_classes)) and bias (shape (n_classes,)) from a standard normal scaled by INIT_WEIGHT_SCALE using the caller-supplied rng."""
        self.weights = rng.normal(0.0, INIT_WEIGHT_SCALE, size=(n_features, n_classes))
        self.bias = rng.normal(0.0, INIT_WEIGHT_SCALE, size=(n_classes,))

    def train_local(self, X: np.ndarray, y: np.ndarray, lr: float, epochs: int, init_weights: tuple[np.ndarray, np.ndarray] | None=None, prox_mut: float=0.0) -> dict:
        """Trains via full-batch gradient descent for *epochs* on data *X* with labels *y*, applying proximal regularization toward *init_weights* when *prox_mut* > 0. Returns dict with keys 'weights', 'bias', 'loss', 'n_samples'."""
        n = X.shape[0]
        if n == 0:
            return {'loss': 0.0, 'n_samples': 0, 'weights': self.weights.copy(), 'bias': self.bias.copy()}
        w_anchor: np.ndarray | None = None
        b_anchor: np.ndarray | None = None
        if prox_mut > 0.0:
            if init_weights is not None:
                w_anchor, b_anchor = init_weights
            else:
                w_anchor, b_anchor = (self.weights.copy(), self.bias.copy())
        for _ in range(epochs):
            logits = X @ self.weights + self.bias
            probs = _softmax(logits)
            labels = np.zeros((n, probs.shape[1]))
            labels[np.arange(n), y] = 1.0
            grad_w = X.T @ (probs - labels) / n
            grad_b = np.mean(probs - labels, axis=0)
            if w_anchor is not None and b_anchor is not None:
                grad_w = grad_w + prox_mut * (self.weights - w_anchor)
                grad_b = grad_b + prox_mut * (self.bias - b_anchor)
            self.weights = self.weights - lr * grad_w
            self.bias = self.bias - lr * grad_b
        loss = self._compute_loss(X, y)
        return {'loss': float(loss), 'n_samples': n, 'weights': self.weights.copy(), 'bias': self.bias.copy()}

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Returns predicted integer class labels computed as the argmax of logits for each row of X."""
        if X.shape[0] == 0:
            return np.array([], dtype=int)
        n_classes = self.weights.shape[1]
        logits = X @ self.weights
        if self.bias is not None and self.bias.shape[0] >= n_classes:
            logits = logits + self.bias[:n_classes]
        elif self.bias is not None:
            padded = np.zeros(n_classes)
            padded[:self.bias.shape[0]] = self.bias
            logits = logits + padded
        return np.argmax(logits, axis=1)

    def accuracy(self, X: np.ndarray, y: np.ndarray) -> float:
        """Returns the fraction of correctly predicted samples; 0.0 when X has zero rows."""
        if X.shape[0] == 0:
            return 0.0
        predictions = self.predict(X)
        y_arr = np.asarray(y)
        correct = np.sum(predictions == y_arr)
        denominator = len(y_arr)
        if denominator == 0:
            return 0.0
        return float(correct) / denominator

    def _compute_loss(self, X: np.ndarray, y: np.ndarray) -> float:
        """Computes the mean cross-entropy loss of the current model on X, y."""
        n = X.shape[0]
        logits = X @ self.weights + self.bias
        probs = _softmax(logits)
        labels = np.zeros((n, probs.shape[1]))
        labels[np.arange(n), y] = 1.0
        loss = -np.mean(np.sum(labels * np.log(probs + _EPS), axis=1))
        return float(loss)

def _softmax(logits: np.ndarray) -> np.ndarray:
    """Computes the softmax of the logits array, shifting for numerical stability."""
    shifted = logits - np.max(logits, axis=1, keepdims=True)
    exp_vals = np.exp(shifted)
    return exp_vals / np.sum(exp_vals, axis=1, keepdims=True)
