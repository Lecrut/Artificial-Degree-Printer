"""Multinomial logistic regression model with local training supporting standard gradient descent and optional proximal regularization for federated learning."""
import numpy as np
INIT_WEIGHT_SCALE: float = 0.01

class LogisticModel:
    """Multinomial logistic regression model trained via gradient descent with optional proximal regularization term. Parameters are stored as two numpy arrays: W of shape (n_features, n_classes) and b of shape (n_classes,). Softmax output is used for multi-class probabilities."""
    n_features: int
    n_classes: int

    def __init__(self, n_features: int, n_classes: int):
        """Initialize model weights W of shape (n_features, n_classes) and bias b of shape (n_classes,) to small random values drawn from a normal distribution with standard deviation INIT_WEIGHT_SCALE. Store n_features and n_classes as public attributes. No training data is required at construction time."""
        raise NotImplementedError

    def local_train(self, X: np.ndarray, y: np.ndarray, epochs: int, lr: float, proximal_mu: float, proximal_w: tuple[np.ndarray, np.ndarray] | None) -> tuple[np.ndarray, np.ndarray]:
        """Train the model locally on data (X, y) for the given number of full-batch gradient descent epochs using the specified learning rate. If proximal_mu > 0, add a proximal regularization term (proximal_mu / 2) * ||w - proximal_w||^2 to the loss for each mini-batch gradient step, where proximal_w is a tuple (W_ref, b_ref) of reference weight and bias arrays from the global model. The gradient of the softmax cross-entropy loss is computed for each epoch over the full dataset. When proximal_mu is 0.0 or proximal_w is None, no proximal term is added (standard FedAvg-style local training). Returns the updated (W, b) tuple as two numpy arrays. X has shape (n_samples, n_features) and y has shape (n_samples,) with integer class labels in [0, n_classes). If X is empty or y is empty, returns the current weights unchanged. The model's internal weights are updated in-place and also returned."""
        raise NotImplementedError

    def predict(self, X: np.ndarray) -> list[int]:
        """Predict class labels for input samples X of shape (n_samples, n_features) by computing softmax probabilities and selecting the argmax class. Returns a Python list of integer predictions, each in [0, n_classes). For an empty X, returns an empty list."""
        raise NotImplementedError

    def get_weights(self) -> tuple[np.ndarray, np.ndarray]:
        """Return the current model parameters as a tuple (W, b) where W is of shape (n_features, n_classes) and b is of shape (n_classes,). The returned arrays are the actual internal arrays (not copies), so callers must copy if they need independent snapshots. This tuple is the format used for proximal_w in local_train and for aggregation in server-side trainers."""
        raise NotImplementedError
