"""Implement local training on a single client: run mini-batch or full-batch SGD epochs on the local empirical risk, optionally adding a proximal regularisation term that penalises deviation from the global model, and return the updated weights and bias."""
import numpy as np
from model import forward, cross_entropy_loss
from parameters import LOCAL_LEARNING_RATE, LOCAL_EPOCHS

def local_train(W_global: np.ndarray, b_global: np.ndarray, X: np.ndarray, y: np.ndarray, lr: float, epochs: int, mu: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Run local full-batch gradient descent on a single client's data with optional proximal regularisation."""
    if X.shape[0] == 0 or epochs == 0:
        return (W_global.copy(), b_global.copy())
    W_local = W_global.copy()
    b_local = b_global.copy()
    n_samples = X.shape[0]
    for _ in range(epochs):
        probs = forward(W_local, b_local, X)
        one_hot = np.zeros_like(probs)
        one_hot[np.arange(n_samples), y] = 1.0
        grad_W = X.T @ (probs - one_hot) / n_samples
        grad_b = np.sum(probs - one_hot, axis=0) / n_samples
        grad_W += mu * (W_local - W_global)
        grad_b += mu * (b_local - b_global)
        W_local -= lr * grad_W
        b_local -= lr * grad_b
    return (W_local, b_local)
