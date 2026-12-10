"""Generate synthetic multiclass classification data partitioned across clients using a Dirichlet distribution to produce controllable statistical heterogeneity for the federated learning experiment."""
import numpy as np
GLOBAL_TEST_SIZE: int = 500
DIRICHLET_CONCENTRATION_MIN: float = 0.01
MIN_SAMPLES_PER_CLIENT: int = 10
FEATURE_SCALE: float = 1.0
LABEL_BIAS_SCALE: float = 2.0
LABEL_NOISE_SCALE: float = 1.0

def generate_noniid_data(num_clients: int, n_features: int, n_classes: int, alpha: float, samples_per_client_mean: int, samples_per_client_std: int, seed: int) -> list[tuple[np.ndarray, np.ndarray]]:
    """Generate synthetic multiclass classification data partitioned across clients with Dirichlet-based non-IID heterogeneity.

    For each client, draw a label from a class distribution obtained via np.random.Dirichlet([alpha]*n_classes), then generate feature vectors as class-conditional Gaussian samples (mean derived from a per-class bias scaled by LABEL_BIAS_SCALE, identity covariance scaled by FEATURE_SCALE, additive noise of std LABEL_NOISE_SCALE). The number of samples for each client is drawn from a normal distribution with mean samples_per_client_mean and std samples_per_client_std, clamped to be at least MIN_SAMPLES_PER_CLIENT.

    Returns a list of length num_clients where each element is a tuple (X, y): X is an np.ndarray of shape (n_i, n_features) with float64 dtype, y is an np.ndarray of shape (n_i,) with integer dtype holding class labels in [0, n_classes). The alpha parameter controls the concentration of the Dirichlet distribution: lower values produce more heterogeneous partitions (fewer classes per client), alpha=1.0 yields approximately uniform partitions. The seed parameter is passed to a fresh np.random.Generator via np.random.default_rng(seed) so that two calls with the same arguments and seed produce identical output. An empty list is never returned when num_clients >= 1; however individual clients may end up with only a single class when alpha is very small."""
    raise NotImplementedError

def get_global_test_set(n_features: int, n_classes: int, size: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Generate a global test dataset that reflects the overall class distribution for evaluating federated models.

    Returns a tuple (X_test, y_test) where X_test is an np.ndarray of shape (size, n_features) with float64 dtype and y_test is an np.ndarray of shape (size,) with integer dtype holding class labels in [0, n_classes). Features are drawn from class-conditional Gaussian distributions using the same generation logic as generate_noniid_data (per-class bias scaled by LABEL_BIAS_SCALE, identity covariance scaled by FEATURE_SCALE, noise std LABEL_NOISE_SCALE) but with a uniform class distribution (equal probability for each class) so the test set is representative of all classes. The seed parameter is passed to np.random.default_rng(seed) so that two calls with the same arguments and seed return identical arrays. The returned arrays are independent of any client partition."""
    raise NotImplementedError
