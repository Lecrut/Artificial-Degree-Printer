"""Pure-numpy multinomial logistic regression model: weight initialisation, softmax forward pass, cross-entropy loss, and accuracy evaluation."""
import numpy as np
from typing import Optional

def init_weights(n_features: int, n_classes: int, seed: int, scale: Optional[float]=None) -> tuple[np.ndarray, np.ndarray]:
    """Return (W, b) for a multinomial logistic-regression model with n_features input dimensions and n_classes output classes. W has shape (n_features, n_classes) and b has shape (n_classes,). Both are initialised by sampling from a zero-centred Gaussian distribution; the standard deviation defaults to sqrt(2.0 / (n_features + n_classes)) when scale is None, or to the given scale otherwise. Two calls with the same seed produce identical arrays. Edge case: if n_features is 1 or n_classes is 1, the returned arrays are still 2-D / 1-D respectively, never scalar."""
    rng = np.random.default_rng(seed)
    std = scale if scale is not None else np.sqrt(2.0 / (n_features + n_classes))
    W = rng.normal(0.0, std, size=(n_features, n_classes))
    b = rng.normal(0.0, std, size=n_classes)
    return (W, b)

def forward(W: np.ndarray, b: np.ndarray, X: np.ndarray) -> np.ndarray:
    """Compute softmax probabilities for input X using weight matrix W (shape (n_features, n_classes)) and bias b (shape (n_classes,)). X has shape (n_samples, n_features). Returns a probability matrix of shape (n_samples, n_classes) where each row sums to 1.0 and all entries are in (0, 1). Softmax is computed with the log-sum-exp trick: subtract the row-wise maximum from logits before exponentiation to avoid overflow. Edge case: if X has zero rows the result has shape (0, n_classes)."""
    if X.shape[0] == 0:
        return np.empty((0, W.shape[1]))
    logits = X @ W + b
    logits = logits - np.max(logits, axis=1, keepdims=True)
    exp_logits = np.exp(logits)
    probs = exp_logits / np.sum(exp_logits, axis=1, keepdims=True)
    return probs

def cross_entropy_loss(probs: np.ndarray, y: np.ndarray) -> float:
    """Compute the mean cross-entropy loss between predicted probabilities and true labels. probs has shape (n_samples, n_classes) as returned by forward; y is a 1-D integer array of shape (n_samples,) with values in {0, 1, …, n_classes − 1}. Returns a non-negative float representing the average negative log-likelihood over all samples. Probabilities are clamped to [1e-12, 1.0] before taking the logarithm to avoid log(0). Edge case: if n_samples is 0, returns 0.0."""
    if probs.shape[0] == 0:
        return 0.0
    probs_clamped = np.clip(probs, 1e-12, 1.0)
    n_samples = probs.shape[0]
    log_probs = np.log(probs_clamped[np.arange(n_samples), y])
    return float(-np.mean(log_probs))

def accuracy(probs: np.ndarray, y: np.ndarray) -> float:
    """Compute classification accuracy as the fraction of correctly predicted samples. probs has shape (n_samples, n_classes) with per-row softmax probabilities; y is a 1-D integer array of shape (n_samples,) with values in {0, 1, …, n_classes − 1}. Predictions are argmax over axis 1 of probs. Returns a float in [0.0, 1.0]. Edge case: if n_samples is 0, returns 0.0."""
    if probs.shape[0] == 0:
        return 0.0
    predictions = np.argmax(probs, axis=1)
    return float(np.mean(predictions == y))
