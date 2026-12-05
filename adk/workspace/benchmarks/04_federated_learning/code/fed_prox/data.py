"""Generates synthetic multi-class datasets and splits them into non-IID client shards using Dirichlet distribution."""
import numpy as np
from fed_prox.parameters import (
    N_CLIENTS,
    N_SAMPLES_PER_CLIENT,
    DIM_FEATURES,
    N_CLASSES,
    SEPARATION,
    NOISE_SCALE,
    DIRECTIONS_BASE,
)

# Constants for data generation and splitting
_HALVER: float = 2.0
_DEFAULT_ALPHA: float = 1.0


def generate_data(seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Generates a synthetic multi-class dataset.

    Returns a tuple (X, y) where X is a float64 array of shape (N_CLIENTS * N_SAMPLES_PER_CLIENT, DIM_FEATURES)
    and y is a uint8 array of shape (N_CLIENTS * N_SAMPLES_PER_CLIENT,) with values in [0, N_CLASSES).
    The function is deterministic for a given seed.
    """
    rng = np.random.default_rng(seed)
    n_samples = N_CLIENTS * N_SAMPLES_PER_CLIENT

    X = np.empty((n_samples, DIM_FEATURES), dtype=np.float64)
    y = np.empty(n_samples, dtype=np.uint8)

    for i in range(n_samples):
        cls = (i // N_SAMPLES_PER_CLIENT) % N_CLASSES
        y[i] = cls

        center = np.zeros(DIM_FEATURES, dtype=np.float64)
        # Determine offset based on class index to create separation
        offset = (np.float64(cls) - np.float64(N_CLASSES - 1) / _HALVER)
        for dim_idx in DIRECTIONS_BASE:
            if dim_idx < DIM_FEATURES:
                center[dim_idx] = SEPARATION * offset

        X[i, :] = center + rng.normal(0.0, NOISE_SCALE, size=DIM_FEATURES)

    indices = rng.permutation(n_samples)
    X = X[indices, :]
    y = y[indices]

    return X, y


def split_non_iid(
    X: np.ndarray,
    y: np.ndarray,
    n_clients: int,
    lambda_d: float,
    seed: int,
) -> list[tuple[np.ndarray, np.ndarray]]:
    """Splits the dataset into n_clients non-IID shards using a Dirichlet distribution.

    Takes X (features) and y (labels) separately. Returns a list of n_clients tuples,
    where each tuple is (X_client, y_client). X_client is a float64 array and y_client is a uint8 array.
    The class proportions for each client are drawn from a Dirichlet distribution with parameter lambda_d.
    The function is deterministic for a given seed.
    """
    rng = np.random.default_rng(seed)
    n_samples = X.shape[0]
    samples_per_client = n_samples // n_clients

    # Group indices by class
    class_indices = [np.where(y == c)[0] for c in range(N_CLASSES)]

    shards: list[tuple[np.ndarray, np.ndarray]] = []
    used_mask = np.zeros(n_samples, dtype=bool)

    for _ in range(n_clients):
        # Draw class proportions from Dirichlet distribution
        alpha = np.full(N_CLASSES, lambda_d, dtype=np.float64)
        proportions = rng.dirichlet(alpha)

        X_parts: list[np.ndarray] = []
        y_parts: list[np.ndarray] = []
        target_count = samples_per_client
        current_count = 0

        for c in range(N_CLASSES):
            # Determine how many samples of class c to assign
            desired = int(np.round(proportions[c] * target_count))

            # If this is the last class, adjust to hit the exact target count
            if c == N_CLASSES - 1:
                desired = max(0, target_count - current_count)

            if desired <= 0:
                continue

            available = class_indices[c][~used_mask[class_indices[c]]]
            actual_desired = min(desired, len(available))

            if actual_desired > 0:
                chosen = rng.choice(available, size=actual_desired, replace=False)
                used_mask[chosen] = True
                X_parts.append(X[chosen])
                y_parts.append(np.full(actual_desired, c, dtype=np.uint8))
                current_count += actual_desired

        # Top-up if Dirichlet sampling left us short of the target
        if current_count < target_count:
            remaining_needed = target_count - current_count
            all_remaining = np.where(~used_mask)[0]
            actual_top_up = min(remaining_needed, len(all_remaining))
            if actual_top_up > 0:
                chosen = rng.choice(all_remaining, size=actual_top_up, replace=False)
                used_mask[chosen] = True
                X_parts.append(X[chosen])
                y_parts.append(y[chosen])

        if X_parts:
            X_client = np.vstack(X_parts)
            y_client = np.concatenate(y_parts)
        else:
            X_client = np.empty((0, X.shape[1]), dtype=np.float64)
            y_client = np.empty(0, dtype=np.uint8)

        shards.append((X_client, y_client))

    return shards