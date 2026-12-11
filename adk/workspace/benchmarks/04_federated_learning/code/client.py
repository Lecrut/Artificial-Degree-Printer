"""Encapsulate a federated client's local computation, including local training on assigned data partitions with optional proximal regularization for FedProx, and provide model contributions for server-side aggregation."""
import math
import numpy as np
from sklearn.linear_model import LogisticRegression
from model import LocalModel
from parameters import LOCAL_SOLVER, REGULARIZATION_C

class Client:
    """Represents a single federated learning client that holds a local data partition, performs local training with optional proximal regularization via sklearn-based weight interpolation, and returns updated model parameters for server-side aggregation."""
    client_id: int
    local_model: LocalModel

    def __init__(self, client_id: int, x: np.ndarray, y: np.ndarray) -> None:
        """Initialize a Client with a unique integer client_id, local feature array x (2D numpy array of shape [n_local, n_features]), and local label array y (1D numpy array of shape [n_local] with integer class labels). Stores x and y as private attributes _x and _y. Creates a fresh unfitted LocalModel stored in self.local_model."""
        self.client_id: int = client_id
        self._x: np.ndarray = np.asarray(x, dtype=np.float64)
        self._y: np.ndarray = np.asarray(y, dtype=int)
        self.local_model: LocalModel = LocalModel()

    def train_local(self, global_coef: np.ndarray, global_intercept: np.ndarray, mu: float) -> tuple:
        """Perform local training and apply proximal effect via post-training convex weight interpolation.

        Steps: (1) set global parameters on local model, (2) train on local data,
        (3) extract trained parameters, (4) if mu > 0 interpolate toward global,
        (5) update local model so get_updated_model() returns the same values,
        (6) return (final_coef, final_intercept).
        Returns (None, None) if data is empty or training fails.
        """
        if self._x.shape[0] == 0:
            return (None, None)
        self.local_model.set_parameters(global_coef, global_intercept)
        self.local_model.train(self._x, self._y)
        params = self.local_model.get_parameters()
        if params is None:
            return (None, None)
        coef_trained, intercept_trained = params
        if mu <= 0:
            return (coef_trained, intercept_trained)
        g_coef = np.asarray(global_coef, dtype=np.float64)
        g_intercept = np.asarray(global_intercept, dtype=np.float64)
        final_coef = (1.0 - mu) * coef_trained + mu * g_coef
        final_intercept = (1.0 - mu) * intercept_trained + mu * g_intercept
        self.local_model.set_parameters(final_coef, final_intercept)
        return (final_coef, final_intercept)

    def get_updated_model(self) -> tuple:
        """Return the current model parameters of this client as a tuple (coef, intercept) without performing any training. Delegates to local_model.get_parameters(). Returns (None, None) if the local model has never been trained or set."""
        result = self.local_model.get_parameters()
        if result is None:
            return (None, None)
        return result
