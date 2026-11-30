"""Defines the lightweight multi-class logistic regression model used by clients and the server in the federated learning simulation."""
import numpy as np

class LogisticRegression:
    """A simple multi-class logistic regression model implemented with NumPy for client-side local training and evaluation."""
    weights: np.ndarray
    bias: np.ndarray
    learning_rate: float

    def __init__(self, dim_features: int, num_classes: int, learning_rate: float) -> None:
        """Initializes the model with zero weights (shape (dim_features, num_classes)) and zero bias (shape (num_classes,)), and stores the learning rate."""
        self.weights: np.ndarray = np.zeros((dim_features, num_classes))
        self.bias: np.ndarray = np.zeros(num_classes)
        self.learning_rate: float = learning_rate

    def train_step(self, X: np.ndarray | list[np.ndarray], y: np.ndarray | list[np.ndarray], lr: float) -> None:
        """Performs one gradient descent step to update the model parameters in-place. X is a (n_samples, dim_features) matrix of features, and y is a (n_samples,) array of integer class labels. The gradient is computed using the softplus/cross-entropy loss, and the learning rate provided in 'lr' is used for the update."""
        if isinstance(X, list):
            X_arr: np.ndarray = np.concatenate([np.asarray(x, dtype=np.float64) for x in X], axis=0)
        else:
            X_arr: np.ndarray = np.asarray(X, dtype=np.float64)
        if isinstance(y, list):
            y_arr: np.ndarray = np.concatenate([np.asarray(yy, dtype=np.int64) for yy in y], axis=0)
        else:
            y_arr: np.ndarray = np.asarray(y, dtype=np.int64)
        n_samples: int = X_arr.shape[0]
        num_classes: int = self.weights.shape[1]
        logits: np.ndarray = X_arr @ self.weights + self.bias
        max_logits: np.ndarray = np.max(logits, axis=1, keepdims=True)
        stable_logits: np.ndarray = logits - max_logits
        exp_logits: np.ndarray = np.exp(stable_logits)
        exp_sum: np.ndarray = np.sum(exp_logits, axis=1, keepdims=True)
        probabilities: np.ndarray = exp_logits / exp_sum
        one_hot: np.ndarray = np.zeros_like(probabilities)
        one_hot[np.arange(n_samples), y_arr] = 1.0
        gradient_weights: np.ndarray = X_arr.T @ (probabilities - one_hot) / n_samples
        gradient_bias: np.ndarray = np.mean(probabilities - one_hot, axis=0)
        self.weights -= lr * gradient_weights
        self.bias -= lr * gradient_bias

    def predict_proba(self, X: np.ndarray) -> list[float]:
        """Predicts the probability of each class for every sample in X. Returns a list of floats, one per sample, where each float is the probability of the predicted (highest-probability) class for that sample. For multi-class tasks, this is the maximum value from the normalized softmax output of the model."""
        logits: np.ndarray = X @ self.weights + self.bias
        max_logits: np.ndarray = np.max(logits, axis=1, keepdims=True)
        stable_logits: np.ndarray = logits - max_logits
        exp_logits: np.ndarray = np.exp(stable_logits)
        exp_sum: np.ndarray = np.sum(exp_logits, axis=1, keepdims=True)
        probabilities: np.ndarray = exp_logits / exp_sum
        max_probabilities: np.ndarray = np.max(probabilities, axis=1)
        return [float(p) for p in max_probabilities]
