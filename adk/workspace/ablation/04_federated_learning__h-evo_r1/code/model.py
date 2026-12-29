"""Implement multinomial logistic regression using numpy with a fully seeded constructor, numerically stable forward pass and softmax, cross-entropy loss, per-mini-batch proximal regularization divided by n_batches in sgd_step, and a mini-batch SGD training step that returns final loss, weight matrix, and bias without mutating model state."""
import numpy as np

INIT_WEIGHT_STD: float = 0.01
INIT_BIAS_VALUE: float = 0.0
EPSILON: float = 1e-08


class LogisticRegression:
    """Multinomial logistic regression model parameterised by weight matrix W and bias vector b, initialised deterministically via a seed, with methods for forward pass, loss computation, proximal regularization, and non-mutating mini-batch SGD training."""
    W: np.ndarray
    b: np.ndarray

    def __init__(self, n_features: int, n_classes: int, seed: int):
        """Initialise model parameters W and b using np.random.default_rng(seed) for reproducibility."""
        rng = np.random.default_rng(seed)
        self.W: np.ndarray = rng.normal(0.0, INIT_WEIGHT_STD, size=(n_features, n_classes))
        self.b: np.ndarray = np.full(n_classes, INIT_BIAS_VALUE)

    def forward(self, X: np.ndarray) -> tuple:
        """Compute logits and softmax probabilities for input X."""
        if X.shape[0] == 0:
            n_classes = self.W.shape[1]
            return (np.empty((0, n_classes)), np.empty((0, n_classes)))
        logits = X @ self.W + self.b
        shifted = logits - np.max(logits, axis=1, keepdims=True)
        exp_shifted = np.exp(shifted)
        probs = exp_shifted / np.sum(exp_shifted, axis=1, keepdims=True)
        return (logits, probs)

    def loss(self, X: np.ndarray, y: np.ndarray) -> float:
        """Compute the mean cross-entropy loss over all samples."""
        if X.shape[0] == 0:
            return 0.0
        _, probs = self.forward(X)
        n_samples = X.shape[0]
        log_probs = np.log(probs + EPSILON)
        sample_losses = -log_probs[np.arange(n_samples), y]
        return float(np.mean(sample_losses))

    def proximal_loss(self, X: np.ndarray, y: np.ndarray, w_global: np.ndarray, mu: float) -> tuple:
        """Compute the mean cross-entropy loss plus mu * ||W - w_global||_F^2 and return (loss_value, grad_W, grad_b)."""
        n_classes = self.W.shape[1]
        prox_penalty = mu * np.sum((self.W - w_global) ** 2)
        prox_grad_W = mu * (self.W - w_global)
        grad_b = np.zeros(n_classes)
        if X.shape[0] == 0:
            return (float(prox_penalty), prox_grad_W, grad_b)
        _, probs = self.forward(X)
        n_samples = X.shape[0]
        one_hot = np.zeros((n_samples, n_classes))
        one_hot[np.arange(n_samples), y] = 1.0
        dZ = (probs - one_hot) / n_samples
        grad_W = prox_grad_W + X.T @ dZ
        grad_b = np.sum(dZ, axis=0)
        ce_loss = float(np.mean(-np.log(probs[np.arange(n_samples), y] + EPSILON)))
        loss_value = ce_loss + prox_penalty
        return (loss_value, grad_W, grad_b)

    def sgd_step(self, X: np.ndarray, y: np.ndarray, learning_rate: float, proximal_weight: float, w_global: np.ndarray, batch_size: int, seed: int) -> dict:
        """Perform one epoch of mini-batch SGD without mutating self.W or self.b; returns dict with keys W, b, loss, n_batches."""
        if X.shape[0] == 0:
            return {
                'W': self.W.copy(),
                'b': self.b.copy(),
                'loss': 0.0,
                'n_batches': 0,
            }
        n_samples = X.shape[0]
        rng = np.random.default_rng(seed)
        indices = rng.permutation(n_samples)
        n_batches = int(np.ceil(n_samples / batch_size))
        W_local = self.W.copy()
        b_local = self.b.copy()
        for i in range(n_batches):
            batch_idx = indices[i * batch_size:(i + 1) * batch_size]
            X_batch = X[batch_idx]
            y_batch = y[batch_idx]
            _, probs = self.forward(X_batch)
            m = len(batch_idx)
            n_classes = self.W.shape[1]
            one_hot = np.zeros((m, n_classes))
            one_hot[np.arange(m), y_batch] = 1.0
            dZ = (probs - one_hot) / m
            grad_W = X_batch.T @ dZ + (proximal_weight / n_batches) * (W_local - w_global)
            grad_b = np.sum(dZ, axis=0)
            W_local = W_local - learning_rate * grad_W
            b_local = b_local - learning_rate * grad_b
        _, final_probs = self.forward(X)
        temp_W = self.W.copy()
        temp_b = self.b.copy()
        self.W = W_local
        self.b = b_local
        _, probs_check = self.forward(X)
        n_samples_full = X.shape[0]
        log_probs = np.log(probs_check + EPSILON)
        final_loss = float(np.mean(-log_probs[np.arange(n_samples_full), y]))
        self.W = temp_W
        self.b = temp_b
        return {
            'W': W_local,
            'b': b_local,
            'loss': final_loss,
            'n_batches': n_batches,
        }
