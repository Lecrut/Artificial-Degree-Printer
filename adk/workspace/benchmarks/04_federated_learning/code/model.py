"""Define the logistic regression model for local client training, wrapping sklearn's LogisticRegression with train and predict capabilities, supporting proximal regularization extraction for FedProx and weight serialization for federated aggregation."""
import parameters
from sklearn.linear_model import LogisticRegression
import numpy as np

class LocalModel:
    """Wrapper around sklearn's LogisticRegression for local client training and prediction in the federated learning simulation. Stores the trained model and exposes its weight vector for server-side aggregation and proximal regularization."""
    model: LogisticRegression | None = None

    def train(self, x: np.ndarray, y: np.ndarray) -> 'LocalModel':
        """Train the logistic regression model on local client data x (2D array of shape [n_local, n_features]) and labels y (1D array of shape [n_local] with integer class labels). Uses parameters.REGULARIZATION_C for the inverse regularization strength, parameters.LOCAL_SOLVER as the solver, and parameters.LOCAL_EPOCHS as the convergence cap. Stores the fitted sklearn LogisticRegression in self.model and returns self for chaining. If x is empty or y contains only a single class, the model is not fitted (self.model remains None) and self is returned unchanged."""
        if x.shape[0] == 0 or len(np.unique(y)) < 2:
            return self
        self.model = LogisticRegression(C=parameters.REGULARIZATION_C, solver=parameters.LOCAL_SOLVER, max_iter=parameters.LOCAL_EPOCHS)
        self.model.fit(x, y)
        return self

    def predict(self, x: np.ndarray) -> np.ndarray:
        """Predict class labels for samples in x (2D array of shape [n, n_features]). Returns a 1D integer array of shape [n] with predicted class labels. If the model has not been fitted (self.model is None), returns an array of zeros with shape [n]."""
        if self.model is None:
            return np.zeros(x.shape[0], dtype=int)
        self.model.classes_ = np.array(range(self.model.coef_.shape[0]), dtype=int)
        return self.model.predict(x)

    def get_weights(self) -> np.ndarray | None:
        """Return the coefficient (weight) matrix of the trained model as a 2D array of shape [n_classes, n_features], suitable for federated averaging and computing the proximal term. Returns None if the model has not been fitted. The intercept (bias) is not exposed separately; it is accessible via self.model.intercept_ internally if needed for full weight serialization."""
        if self.model is None:
            return None
        return self.model.coef_

    def get_parameters(self) -> tuple | None:
        """Return a tuple (coef, intercept) where coef is a 2D array of shape [n_classes, n_features] and intercept is a 1D array of shape [n_classes], together representing the full parameter vector for federated aggregation. Returns (None, None) if the model has not been fitted. These are the raw numpy arrays from sklearn's LogisticRegression coef_ and intercept_ attributes."""
        if self.model is None:
            return (None, None)
        return (self.model.coef_, self.model.intercept_)

    def set_parameters(self, coef: np.ndarray, intercept: np.ndarray) -> None:
        """Set the model parameters from aggregated global values: coef (2D array of shape [n_classes, n_features]) and intercept (1D array of shape [n_classes]). If the model does not yet exist (self.model is None), a new unfitted LogisticRegression is created with the given solver from parameters.LOCAL_SOLVER, regularization from parameters.REGULARIZATION_C, and max_iter from parameters.LOCAL_EPOCHS, then its coef_ and intercept_ are assigned. This allows a client to initialize its local model with the current global model weights before local training. After this call, predict and get_parameters work correctly without requiring a call to train."""
        if self.model is None:
            self.model = LogisticRegression(C=parameters.REGULARIZATION_C, solver=parameters.LOCAL_SOLVER, max_iter=parameters.LOCAL_EPOCHS)
        self.model.coef_ = coef
        self.model.intercept_ = intercept
