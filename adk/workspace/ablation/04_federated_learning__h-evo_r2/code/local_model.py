"""Implements multinomial logistic regression (weights + bias, softmax, cross-entropy loss) and a local SGD training loop with an optional FedProx proximal regularization term."""
import numpy as np
from fl_parameters import N_FEATURES, N_CLASSES, LOCAL_EPOCHS, LOCAL_LR
DEFAULT_LOCAL_EPOCHS: int = LOCAL_EPOCHS
DEFAULT_LOCAL_LR: float = LOCAL_LR
WEIGHTS_ROWS: int = N_FEATURES + 1
WEIGHTS_COLS: int = N_CLASSES

class LogisticModel:
    """Multinomial logistic regression model with a weight matrix and bias vector, supporting forward pass (logits), prediction (argmax), and cross-entropy loss computation. All parameters are stored as numpy arrays of shape (n_features+1, n_classes) where the last row of the weight matrix encodes the bias and is shared with the bias attribute."""
    weights: np.ndarray

    def __init__(self, weights: np.ndarray=None):
        """Initialises the logistic model. If weights is provided (shape (n_features+1, n_classes)), it is used directly and stored as a float64 copy. If weights is None, initialises all weights to zeros. The last row is treated as the bias term."""
        if weights is not None:
            self.weights = np.array(weights, dtype=np.float64)
        else:
            self.weights = np.zeros((WEIGHTS_ROWS, WEIGHTS_COLS), dtype=np.float64)

    def forward(self, X: np.ndarray) -> np.ndarray:
        """Computes the raw logits (no softmax) for input data X of shape (n_samples, n_features). Returns an array of shape (n_samples, n_classes). The bias row is appended internally to each input row before the matrix product. For empty X, returns an empty array of shape (0, n_classes)."""
        n_samples = X.shape[0]
        if n_samples == 0:
            return np.empty((0, WEIGHTS_COLS), dtype=np.float64)
        if X.shape[1] == WEIGHTS_ROWS:
            return X @ self.weights
        X_aug = np.hstack([X, np.ones((n_samples, 1), dtype=np.float64)])
        return X_aug @ self.weights

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predicts class labels for input data X by taking the argmax of the logits returned by forward. Returns an integer array of shape (n_samples,) with values in [0, n_classes). Ties are broken by taking the lowest index."""
        logits = self.forward(X)
        return np.argmax(logits, axis=1)

    def loss(self, X: np.ndarray, y: np.ndarray, weights: np.ndarray=None) -> float:
        """Computes the mean cross-entropy loss over all samples. If weights is provided (shape (n_features+1, n_classes)), uses those weights; otherwise uses self.weights. For numerical stability, the log-sum-exp trick is used: the row-wise maximum is subtracted from logits before exponentiation, and a small epsilon is added to the sum of exponentials before taking the log. Returns a float in [0, +inf). For empty X or y, returns 0.0."""
        if X.shape[0] == 0 or y.shape[0] == 0:
            return 0.0
        _EPS = 1e-12
        w = np.array(weights, dtype=np.float64) if weights is not None else self.weights
        n_samples = X.shape[0]
        X_aug = np.hstack([X, np.ones((n_samples, 1), dtype=np.float64)])
        logits = X_aug @ w
        logits_max = np.max(logits, axis=1, keepdims=True)
        log_probs = logits - logits_max - np.log(np.sum(np.exp(logits - logits_max), axis=1, keepdims=True) + _EPS)
        sample_losses = -log_probs[np.arange(n_samples), y]
        return float(np.mean(sample_losses))

def train_local(model: LogisticModel, X: np.ndarray, y: np.ndarray, local_epochs: int=DEFAULT_LOCAL_EPOCHS, lr: float=DEFAULT_LOCAL_LR, global_weights: np.ndarray=None, mu: float=0.0) -> np.ndarray:
    """Trains the model on local data (X, y) using full-batch gradient descent for the given number of local epochs at the specified learning rate. If global_weights is not None and mu is positive, a FedProx proximal regularization term is added: the proximal gradient mu * n_classes * (w - w_global) is included in each update step, where the n_classes scaling ensures the proximal term is comparable in magnitude to the cross-entropy gradient for typical parameter values. If mu is 0.0, the method reduces to standard local SGD (FedAvg). The proximal term is only applied when both global_weights is not None and mu > 0. Returns the updated weight matrix of shape (n_features+1, n_classes), where the last row is the bias vector. The model's internal weights are updated in place and also returned. If X is empty or y is empty, returns the current weights unchanged. Deterministic given fixed weights, data, and learning rate."""
    if X.shape[0] == 0 or y.shape[0] == 0:
        return model.weights
    n_samples = X.shape[0]
    if X.shape[1] == WEIGHTS_ROWS:
        X_aug = X
    else:
        X_aug = np.hstack([X, np.ones((n_samples, 1), dtype=np.float64)])
    w = model.weights
    use_prox = global_weights is not None and mu > 0.0
    for _ in range(local_epochs):
        logits = X_aug @ w
        logits_max = np.max(logits, axis=1, keepdims=True)
        exp_logits = np.exp(logits - logits_max)
        softmax = exp_logits / np.sum(exp_logits, axis=1, keepdims=True)
        one_hot = np.zeros_like(softmax)
        one_hot[np.arange(n_samples), y] = 1.0
        grad = X_aug.T @ (softmax - one_hot) / n_samples
        if use_prox:
            grad = grad + mu * N_CLASSES * (w - global_weights)
        w = w - lr * grad
    model.weights = w
    return w
