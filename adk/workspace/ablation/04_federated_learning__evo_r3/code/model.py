"""Define a multinomial logistic regression model with forward pass, predict, cross-entropy loss, gradient, and accuracy methods operating on plain numpy arrays, used as the shared model by both FedAvg and FedProx federated optimization methods."""
import numpy as np
INIT_STD: float = 0.01
EPS: float = 1e-12

class LogisticRegression:
    """Multinomial logistic regression model for multiclass classification, holding weight matrix W of shape (n_classes, n_features) and bias vector b of shape (n_classes,) as numpy arrays, used by FedAvg and FedProx for local training and by the server for global evaluation."""
    n_features: int
    n_classes: int
    W: np.ndarray
    b: np.ndarray

    def __init__(self, n_features: int, n_classes: int):
        """Initialize weights W of shape (n_classes, n_features) from a standard normal distribution scaled by INIT_STD and bias b of shape (n_classes,) to zeros. Store n_features and n_classes as attributes. The initialization is deterministic given the numpy random state: callers should set np.random.seed or use np.random.default_rng before construction for reproducibility."""
        self.n_features = n_features
        self.n_classes = n_classes
        self.W = np.random.randn(n_classes, n_features) * INIT_STD
        self.b = np.zeros(n_classes)

    def forward(self, X: np.ndarray, y: np.ndarray | None=None) -> np.ndarray:
        """Compute raw logits (no softmax) for a single batch. X has shape (n_samples, n_features), returns logits of shape (n_samples, n_classes) computed as X @ W.T + b. The y parameter is accepted for API consistency but is not used in computation; it may be None if labels are unavailable. Returns an empty array of shape (0, n_classes) if X has zero samples."""
        n_samples = X.shape[0]
        if n_samples == 0:
            return np.empty((0, self.n_classes))
        return X @ self.W.T + self.b

    def predict(self, X: np.ndarray) -> np.ndarray:
        """For a single batch X of shape (n_samples, n_features), computes logits via forward (X @ W.T + b) and returns predicted class labels as argmax along the class axis. Returns a 1-D numpy array of shape (n_samples,) with integer-valued class indices in the range [0, n_classes). Returns an empty array if X has zero samples."""
        n_samples = X.shape[0]
        if n_samples == 0:
            return np.empty(0, dtype=int)
        logits = self.forward(X)
        return np.argmax(logits, axis=1)

    def loss(self, X: np.ndarray, y: np.ndarray) -> float:
        """Compute the mean cross-entropy loss over a single batch. X has shape (n_samples, n_features), y has shape (n_samples,) with integer class labels in [0, n_classes). Computes logits, applies numerically stable softmax (subtract max for stability), then computes -mean(log(softmax_probs[i, y_i] + EPS)) where EPS prevents log of zero. Returns a single float >= 0. Returns float('inf') if X or y has zero samples."""
        n_samples = X.shape[0]
        if n_samples == 0 or y.shape[0] == 0:
            return float('inf')
        logits = self.forward(X)
        logits_shifted = logits - np.max(logits, axis=1, keepdims=True)
        exp_logits = np.exp(logits_shifted)
        softmax_probs = exp_logits / np.sum(exp_logits, axis=1, keepdims=True)
        nll = -np.log(softmax_probs[np.arange(n_samples), y] + EPS)
        return float(np.mean(nll))

    def gradient(self, X: np.ndarray, y: np.ndarray) -> dict[str, np.ndarray]:
        """Compute the gradient of the mean cross-entropy loss with respect to W and b for a single batch. X has shape (n_samples, n_features), y has shape (n_samples,). Computes softmax probabilities, then the per-sample gradient contribution (softmax_probs - one_hot(y)) averaged over samples, then the matrix gradient dL/dW = (softmax_probs - one_hot)^T @ X / n_samples of shape (n_classes, n_features), and db = mean of (softmax_probs - one_hot) over samples of shape (n_classes,). Returns a dict with exactly two keys: 'W' mapping to the gradient of the weight matrix, and 'b' mapping to the gradient of the bias vector. The returned dict contains fresh numpy arrays suitable for SGD updates. Returns a dict of zeros with correct shapes if X or y has zero samples."""
        n_samples = X.shape[0]
        if n_samples == 0 or y.shape[0] == 0:
            return {'W': np.zeros((self.n_classes, self.n_features)), 'b': np.zeros(self.n_classes)}
        logits = self.forward(X)
        logits_shifted = logits - np.max(logits, axis=1, keepdims=True)
        exp_logits = np.exp(logits_shifted)
        softmax_probs = exp_logits / np.sum(exp_logits, axis=1, keepdims=True)
        one_hot = np.zeros_like(softmax_probs)
        one_hot[np.arange(n_samples), y] = 1.0
        diff = softmax_probs - one_hot
        grad_W = diff.T @ X / n_samples
        grad_b = np.mean(diff, axis=0)
        return {'W': grad_W, 'b': grad_b}

    def accuracy(self, X: np.ndarray, y: np.ndarray) -> float:
        """Compute the classification accuracy over a single batch. X has shape (n_samples, n_features), y has shape (n_samples,) with integer class labels in [0, n_classes). Predicts class labels via the predict method and returns the fraction of correctly classified samples as a float in [0, 1]. Returns 0.0 if X or y has zero samples."""
        n_samples = X.shape[0]
        if n_samples == 0 or y.shape[0] == 0:
            return 0.0
        predictions = self.predict(X)
        return float(np.sum(predictions == y) / n_samples)
