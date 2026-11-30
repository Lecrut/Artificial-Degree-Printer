"""Generates synthetic non-IID datasets using Dirichlet distribution and splits them into training and testing sets for federated learning."""
import numpy as np

RANDOM_SEED: int = 42


def generate_synthetic_data(num_clients: int, num_samples: int, dim_features: int, num_classes: int, dirichlet_alpha: float, seed: int) -> tuple[list[np.ndarray], list[np.ndarray]]:
    """Generates a synthetic non-IID dataset split across multiple clients. It creates global data with Gaussian features and random class labels, then partitions the samples among clients using a Dirichlet distribution over the class labels to ensure statistical heterogeneity. Returns a tuple of two lists: the first list contains feature matrices (np.ndarray of shape (n_i, dim_features)) for each client, and the second list contains corresponding label vectors (np.ndarray of shape (n_i,)) for each client. The sum of samples across all clients equals num_samples."""
    rng = np.random.default_rng(seed)
    
    # Generate global feature data (standard normal) and labels (uniform)
    X_global = rng.standard_normal((num_samples, dim_features))
    y_global = rng.integers(0, num_classes, size=num_samples)
    
    X_clients: list[np.ndarray] = []
    y_clients: list[np.ndarray] = []
    
    # Track used indices to ensure a partition of the global data
    used_indices = np.zeros(num_samples, dtype=bool)
    
    # Determine sample counts per client. We use a Dirichlet distribution over clients
    # to decide the size of each client's dataset, ensuring the total is exactly num_samples.
    client_sizes_raw = rng.dirichlet(np.full(num_clients, dirichlet_alpha))
    
    # Convert proportions to counts. This can leave rounding errors, which we handle by fixing the last client.
    client_sizes = (client_sizes_raw * num_samples).astype(int)
    
    # Adjust sizes to match num_samples exactly
    total_assigned = client_sizes.sum()
    remaining = num_samples - total_assigned
    
    # Distribute the remainder to the first clients (or last, depending on strategy).
    # Adding to the last client is simpler but might make it too large. Spreading it is better.
    # We'll add the remaining samples to the clients with the largest fractional parts to maintain fairness, 
    # or simply round up. Here we just add to the last client for simplicity, 
    # or better: iterate and add 1 to the first `remaining` clients.
    for i in range(remaining):
        client_sizes[i % num_clients] += 1
    
    # Ensure no client gets more than available
    available = num_samples
    
    for i in range(num_clients):
        if available == 0:
            X_clients.append(np.empty((0, dim_features)))
            y_clients.append(np.empty(0))
            continue
        
        n_i = min(client_sizes[i], available)
        available -= n_i
        
        if n_i == 0:
            X_clients.append(np.empty((0, dim_features)))
            y_clients.append(np.empty(0))
            continue
        
        # Generate class proportions using Dirichlet for this client
        # A small alpha implies higher heterogeneity (spikier distributions)
        alpha_vec = np.full(num_classes, dirichlet_alpha)
        class_proportions = rng.dirichlet(alpha_vec)
        
        # Calculate expected count for each class
        expected_counts = (class_proportions * n_i).astype(int)
        # Adjust the last class to match n_i exactly
        expected_counts[-1] = n_i - expected_counts[:-1].sum()
        
        indices_list = []
        
        # Select indices for each class from the unused pool
        for c in range(num_classes):
            if expected_counts[c] == 0:
                continue
                
            # Find indices for class c that are not yet used
            class_mask = (y_global == c) & (~used_indices)
            class_indices = np.where(class_mask)[0]
            
            # If there are not enough samples of this class in the global pool, take as many as available
            take_count = min(expected_counts[c], len(class_indices))
            if take_count > 0:
                # Shuffle to ensure randomness in selection among available class members
                selected = class_indices[:take_count]
                # Note: class_indices are already in random order because y_global was random, 
                # but we can shuffle them just to be safe/robust if y_global had structure.
                # However, taking the first N is sufficient if the global data is i.i.d.
                indices_list.append(selected)
        
        if indices_list:
            indices = np.concatenate(indices_list)
        else:
            indices = np.array([], dtype=int)
            
        # Handle case where we didn't get exactly n_i samples due to class depletion
        # If we have fewer than n_i, we can fill with any remaining unused samples
        if len(indices) < n_i:
            missing = n_i - len(indices)
            remaining_mask = ~used_indices
            # Remove already selected from remaining_mask
            remaining_mask[indices] = False
            remaining_indices = np.where(remaining_mask)[0]
            fill_indices = remaining_indices[:missing]
            if fill_indices.size > 0:
                indices = np.concatenate([indices, fill_indices])
                
        if indices.size == 0:
            X_clients.append(np.empty((0, dim_features)))
            y_clients.append(np.empty(0))
        else:
            X_clients.append(X_global[indices])
            y_clients.append(y_global[indices])
            used_indices[indices] = True
    
    return X_clients, y_clients


def split_train_test(clients_data: tuple[list[np.ndarray], list[np.ndarray]], test_size: float) -> dict[str, tuple[list[np.ndarray], list[np.ndarray]]]:
    """Splits the client-specific data into training and testing sets. For each client, it partitions the features and labels such that test_size fraction of the samples are used for testing and the rest for training. Returns a dictionary with two keys: 'train' mapping to a tuple (X_train_list, y_train_list) and 'test' mapping to a tuple (X_test_list, y_test_list), where each list contains the corresponding arrays for each client."""
    X_clients, y_clients = clients_data
    
    X_train_list: list[np.ndarray] = []
    y_train_list: list[np.ndarray] = []
    X_test_list: list[np.ndarray] = []
    y_test_list: list[np.ndarray] = []
    
    # Use a fixed seed for the split to ensure reproducibility of the train/test partition
    # independent of the data generation seed, but consistent across runs.
    split_rng = np.random.default_rng(RANDOM_SEED)
    
    for i, (X, y) in enumerate(zip(X_clients, y_clients)):
        n = len(y)
        if n == 0:
            X_train_list.append(np.empty((0, X.shape[1] if X.ndim > 1 else 0)))
            y_train_list.append(np.empty(0))
            X_test_list.append(np.empty((0, X.shape[1] if X.ndim > 1 else 0)))
            y_test_list.append(np.empty(0))
            continue
        
        indices = split_rng.permutation(n)
        
        n_test = int(n * test_size)
        test_indices = indices[:n_test]
        train_indices = indices[n_test:]
        
        X_train_list.append(X[train_indices])
        y_train_list.append(y[train_indices])
        X_test_list.append(X[test_indices])
        y_test_list.append(y[test_indices])
    
    return {
        "train": (X_train_list, y_train_list),
        "test": (X_test_list, y_test_list)
    }
