"""Implement multinomial logistic regression as a pure-NumPy model with forward pass, loss computation, and gradient-based local training step supporting optional proximal regularization."""
import numpy as np

class LogisticRegression:
    """Multinomial logistic regression model implemented with pure NumPy, supporting forward pass, cross-entropy loss, prediction, local mini-batch gradient descent with optional proximal regularization, and full weight-state serialisation."""
    W: np.ndarray
    b: np.ndarray

    def __init__(self, n_features: int, n_classes: int) -> None:
        """Initialize model parameters W as a zero matrix of shape (n_features, n_classes) and bias b as a zero vector of shape (n_classes,). The model starts untrained. Both attributes are public and may be read or overwritten by callers (e.g. the server in the simulation loop)."""
        self.W: np.ndarray = np.zeros((n_features, n_classes))
        self.b: np.ndarray = np.zeros(n_classes)

    def predict(self, X: list) -> list:
        """Compute predicted class labels for each sample in X by taking the argmax of the softmax logits X @ W + b. Returns a list of integers with length equal to len(X), each in the range [0, n_classes - 1]. X is interpreted as a 2D list (n_samples x n_features). Returns an empty list when X is empty."""
        if len(X) == 0:
            return []
        X_arr = np.array(X, dtype=np.float64)
        logits = X_arr @ self.W + self.b
        predicted = np.argmax(logits, axis=1)
        return [int(c) for c in predicted]

    def loss(self, X: list, y: list) -> float:
        """Compute the average softmax cross-entropy loss over all samples in (X, y). X is a list of n_samples feature vectors (each of length n_features), y is a list of n_samples integer class labels in [0, n_classes-1]. Returns a non-negative float. Returns 0.0 when X is empty."""
        if len(X) == 0:
            return 0.0
        X_arr = np.array(X, dtype=np.float64)
        logits = X_arr @ self.W + self.b
        max_logits = np.max(logits, axis=1, keepdims=True)
        shifted = logits - max_logits
        exp_shifted = np.exp(shifted)
        sum_exp = np.sum(exp_shifted, axis=1, keepdims=True)
        log_probs = shifted - np.log(sum_exp)
        n_samples = X_arr.shape[0]
        total_loss = 0.0
        for i in range(n_samples):
            total_loss -= log_probs[i, y[i]]
        return float(total_loss / n_samples)

    def local_train(self, X: list, y: list, w_global: list, mu: float, lr: float, epochs: int, batch_size: int, rng: np.random.Generator) -> list:
        """Train the model on local data (X, y) for the given number of epochs using mini-batch gradient descent with optional proximal regularization.

    At each mini-batch step the gradient of the cross-entropy loss plus a
    proximal term mu * (W - W_global) is computed; the step is scaled by lr.
    The bias b is updated using the loss gradient only (no proximal term).
    w_global may be a flat weight vector (as returned by copy_weights) or a
    2D matrix; when flat it is unpacked internally. Returns the updated
    weight matrix W as a list. Mutates self.W and self.b in place.
    """
        if len(X) == 0:
            return self.W.tolist()
        X_arr = np.array(X, dtype=np.float64)
        y_arr = np.array(y, dtype=np.int64)
        W_global = np.array(w_global, dtype=np.float64)
        if W_global.ndim == 1:
            n_classes = self.W.shape[1]
            W_global = W_global[:self.W.size].reshape(self.W.shape)
        n_classes = self.W.shape[1]
        n_samples = X_arr.shape[0]
        for epoch in range(epochs):
            indices = rng.permutation(n_samples)
            for batch_start in range(0, n_samples, batch_size):
                batch_idx = indices[batch_start:batch_start + batch_size]
                X_batch = X_arr[batch_idx]
                y_batch = y_arr[batch_idx]
                m = X_batch.shape[0]
                logits = X_batch @ self.W + self.b
                max_logits = np.max(logits, axis=1, keepdims=True)
                shifted = logits - max_logits
                exp_shifted = np.exp(shifted)
                sum_exp = np.sum(exp_shifted, axis=1, keepdims=True)
                probs = exp_shifted / sum_exp
                y_clipped = np.clip(y_batch, 0, n_classes - 1)
                one_hot = np.zeros_like(probs)
                one_hot[np.arange(m), y_clipped] = 1.0
                d_logits = probs - one_hot
                grad_W = X_batch.T @ d_logits / m
                grad_b = np.sum(d_logits, axis=0) / m
                if mu > 0.0:
                    grad_W = grad_W + mu * (self.W - W_global)
                self.W = self.W - lr * grad_W
                self.b = self.b - lr * grad_b
        return self.W.tolist()

    def copy_weights(self) -> list:
        """Return a deep copy of the current model parameters as a single flat list.

    The flat vector is formed by concatenating the flattened W matrix (C-order,
    length n_features * n_classes) followed by the bias vector b (length n_classes),
    so its total length is n_features * n_classes + n_classes. The returned list is
    independent of self (modifying it does not affect the model).
    """
        w_flat = self.W.flatten().tolist()
        b_flat = self.b.tolist()
        return w_flat + b_flat

    def set_weights(self, flat_weights: list) -> None:
        """Restore model parameters from a flat weight vector in the same format produced by copy_weights.

The flat list must have length n_features * n_classes + n_classes. The first n_features * n_classes elements are reshaped (C-order) into self.W of shape (n_features, n_classes); the remaining n_classes elements become self.b of shape (n_classes,). After the call the model's state is fully determined by the input. Raises ValueError if the length of flat_weights does not match the expected size.
    """
        n_features, n_classes = self.W.shape
        expected_length = n_features * n_classes + n_classes
        if len(flat_weights) != expected_length:
            raise ValueError(f'Expected flat_weights of length {expected_length}, got {len(flat_weights)}.')
        arr = np.array(flat_weights, dtype=np.float64)
        self.W = arr[:n_features * n_classes].reshape((n_features, n_classes))
        self.b = arr[n_features * n_classes:]
