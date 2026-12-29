"""Orchestrate the full federated learning experiment across methods, Dirichlet heterogeneity levels, dropout rates, and repetitions, aggregating per-round metrics into a list of result dicts ready for CSV output by the caller."""
import numpy as np
from parameters import N_ROUNDS, N_REPETITIONS, SEEDS, N_CLIENTS, CLIENT_FRACTION, LOCAL_EPOCHS, LOCAL_BATCH_SIZE, LEARNING_RATE, DIRICHLET_LEVELS, DROPOUT_RATES, FIXED_MU_VALUES, ADAPTIVE_SENSITIVITY, N_FEATURES, N_CLASSES, SAMPLES_PER_CLASS, METHODS
from data_generator import generate_dataset, partition_dirichlet
from federated import federated_round
from adaptive_fedprox import adaptive_round


def run_single_experiment(method: str, alpha: float, seed: int, mu: float = 0.0, dropout_rate: float = 0.0) -> dict:
    """Run a single complete federated learning experiment for one method at one Dirichlet heterogeneity level, one dropout rate, and one random seed."""
    X_train, X_test, y_train, y_test = generate_dataset(n_samples=SAMPLES_PER_CLASS * N_CLASSES, n_features=N_FEATURES, n_classes=N_CLASSES, seed=seed)
    client_datasets = partition_dirichlet(X_train, y_train, N_CLIENTS, alpha, seed)
    test_data: tuple[np.ndarray, np.ndarray] = (X_test, y_test)
    w_global = np.zeros((N_FEATURES, N_CLASSES))
    b_global = np.zeros(N_CLASSES)
    effective_mu = 0.0
    if method == 'fedprox_fixed':
        effective_mu = mu
    elif method == 'adaptive_fedprox':
        effective_mu = ADAPTIVE_SENSITIVITY
    rounds: list[dict] = []
    for i in range(N_ROUNDS):
        round_seed = seed * N_ROUNDS + i
        if method == 'adaptive_fedprox':
            result = adaptive_round(w_global, b_global, client_datasets, test_data, LOCAL_EPOCHS, LOCAL_BATCH_SIZE, LEARNING_RATE, ADAPTIVE_SENSITIVITY, CLIENT_FRACTION, dropout_rate, round_seed)
        else:
            result = federated_round(w_global, b_global, client_datasets, test_data, method, effective_mu, LOCAL_EPOCHS, LOCAL_BATCH_SIZE, LEARNING_RATE, CLIENT_FRACTION, dropout_rate, round_seed)
        w_global = result['w_global']
        b_global = result['b_global']
        rounds.append({'round': i, 'test_accuracy': result['test_accuracy'], 'loss_variance': result['loss_variance']})
    loss_variances = [r['loss_variance'] for r in rounds]
    return {'method': method, 'alpha': alpha, 'seed': seed, 'mu': effective_mu, 'dropout_rate': dropout_rate, 'rounds': rounds, 'final_accuracy': rounds[-1]['test_accuracy'], 'mean_loss_variance': float(np.mean(loss_variances))}


def run_all_experiments() -> list[dict]:
    """Run the full grid of experiments and return all results. Iterates over every method in METHODS, every Dirichlet alpha in DIRICHLET_LEVELS, and every dropout_rate in DROPOUT_RATES as the three outer loops; for each (method, alpha, dropout_rate) combination, for method 'fedprox_fixed' adds an inner loop over FIXED_MU_VALUES (calling run_single_experiment with each mu), and for other methods calls run_single_experiment once with mu=0.0; then the innermost loop iterates over N_REPETITIONS repetitions, cycling through the SEEDS list (index = repetition index mod len(SEEDS)) so that the configured number of repetitions controls how many runs are executed per setting. Returns a list of dicts, each being the result of one run_single_experiment call. The total length is the sum over all (method, alpha, dropout_rate) combinations of N_REPETITIONS * (len(FIXED_MU_VALUES) if method is 'fedprox_fixed' else 1). Each element dict has the same structure as returned by run_single_experiment, including 'method', 'alpha', 'seed', 'mu', 'dropout_rate', 'rounds', 'final_accuracy', and 'mean_loss_variance', enabling the caller (main.py) to construct the setting column (e.g. 'alpha=0.1;mu=0.01;dropout_rate=0.1') and aggregate across repetitions."""
    results: list[dict] = []
    for method in METHODS:
        for alpha in DIRICHLET_LEVELS:
            for dropout_rate in DROPOUT_RATES:
                if method == 'fedprox_fixed':
                    for mu in FIXED_MU_VALUES:
                        for rep in range(N_REPETITIONS):
                            seed = SEEDS[rep % len(SEEDS)]
                            result = run_single_experiment(method, alpha, seed, mu, dropout_rate)
                            results.append(result)
                else:
                    for rep in range(N_REPETITIONS):
                        seed = SEEDS[rep % len(SEEDS)]
                        result = run_single_experiment(method, alpha, seed, 0.0, dropout_rate)
                        results.append(result)
    return results
