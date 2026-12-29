"""Orchestrates a single federated learning run and cross-seed aggregation: runs the full simulation loop for one configuration (method, Dirichlet alpha, straggler fraction, seed), collects per-round metrics, and provides aggregate_runs that summarizes multiple runs into mean/std for declared metrics plus per-round accuracy means under the distinct metric name 'test_accuracy_per_round' to avoid collision with composite metric names."""
import numpy as np
from numpy.typing import NDArray
from academic_blueprint.parameters import N_CLIENTS, N_ROUNDS, N_SAMPLES, N_FEATURES, N_CLASSES, LEARNING_RATE, LOCAL_EPOCHS, BATCH_SIZE, CLIENT_FRACTION, FEDPROX_MU_GRID, ACTIVE_CLIENTS_PER_ROUND
from academic_blueprint.data import generate_dataset, partition_dirichlet, get_client_data, get_global_test_set
from academic_blueprint.models import train_local_fedavg, train_local_fedprox, predict_accuracy, compute_loss
from academic_blueprint.federation import ServerState, sample_clients, aggregate, apply_stragglers
TUNING_N_SEEDS: int = 2
TUNING_SEED_OFFSET: int = 9000
GLOBAL_WEIGHTS_SEED: int = 7777
INITIAL_WEIGHTS_SEED: int = 7777
INITIAL_WEIGHTS_SCALE: float = 0.01

def run_experiment(method: str, alpha: float, straggler_fraction: float, seed: int, mu: float=0.0) -> dict:
    """Orchestrates a single federated learning run for the given configuration and returns a results dictionary.

    The method parameter selects the local training function: 'fedavg'
    uses pure cross-entropy local training via train_local_fedavg, 'fedprox'
    uses proximal-regularised local training via train_local_fedprox with the
    given mu.  Data is generated once via generate_dataset, partitioned among
    N_CLIENTS clients via partition_dirichlet, and a global test set is formed
    via get_global_test_set.  The simulation loop runs for N_ROUNDS rounds.
    Initial global weights are drawn from N(0, INITIAL_WEIGHTS_SCALE) using
    a Generator seeded with a value derived from the run's seed combined with
    GLOBAL_WEIGHTS_SEED, ensuring each run starts from a distinct initialisation.
    Each round creates a deterministic per-round RNG seeded from (seed, round_index).
    Per-client seeds are drawn from the per-round RNG.  The client sampling fraction is
    ACTIVE_CLIENTS_PER_ROUND / N_CLIENTS.  Returns a
    dict with keys: method, alpha, straggler_fraction, seed, mu,
    final_test_accuracy, final_client_loss_variance, per_round_metrics.
    """
    dataset = generate_dataset(N_SAMPLES, N_FEATURES, N_CLASSES, seed)
    partition_seed = seed + INITIAL_WEIGHTS_SEED
    partition = partition_dirichlet(dataset, N_CLIENTS, alpha, partition_seed)
    X_test_global, y_test_global = get_global_test_set(partition)
    effective_weights_seed = seed + GLOBAL_WEIGHTS_SEED
    init_rng = np.random.default_rng(effective_weights_seed)
    init_weights = init_rng.normal(0.0, INITIAL_WEIGHTS_SCALE, size=N_FEATURES * N_CLASSES + N_CLASSES)
    server = ServerState()
    server.reset(init_weights)
    per_round_metrics: list[dict] = []
    client_fraction = ACTIVE_CLIENTS_PER_ROUND / N_CLIENTS
    for round_idx in range(N_ROUNDS):
        round_rng = np.random.default_rng([seed, round_idx])
        sampled_ids = sample_clients(N_CLIENTS, client_fraction, round_rng)
        active_ids = apply_stragglers(sampled_ids, straggler_fraction, round_rng)
        client_seeds = round_rng.integers(0, 2 ** 31 - 1, size=N_CLIENTS)
        updates: list[NDArray[np.float64]] = []
        sizes: list[int] = []
        client_losses: list[float] = []
        for cid in active_ids:
            X_train, y_train, _, _, _, _ = get_client_data(partition, cid)
            client_seed = int(client_seeds[cid])
            if method == 'fedavg':
                new_w = train_local_fedavg(X_train, y_train, server.global_weights, n_epochs=LOCAL_EPOCHS, lr=LEARNING_RATE, batch_size=BATCH_SIZE, seed=client_seed)
            else:
                new_w = train_local_fedprox(X_train, y_train, server.global_weights, mu, n_epochs=LOCAL_EPOCHS, lr=LEARNING_RATE, batch_size=BATCH_SIZE, seed=client_seed)
            updates.append(new_w)
            sizes.append(len(X_train))
            client_losses.append(compute_loss(new_w, X_train, y_train))
        if len(updates) > 0:
            new_global = aggregate(updates, sizes, server.global_weights)
        else:
            new_global = server.global_weights.copy()
        test_acc = predict_accuracy(new_global, X_test_global, y_test_global)
        loss_var = float(np.var(client_losses)) if client_losses else 0.0
        round_metric = {'round': round_idx, 'test_accuracy': float(test_acc), 'client_loss_variance': loss_var, 'n_active_clients': len(active_ids)}
        per_round_metrics.append(round_metric)
        server.update(new_global, round_metric)
    final_test_accuracy = float(per_round_metrics[-1]['test_accuracy']) if per_round_metrics else 0.0
    final_client_loss_variance = float(per_round_metrics[-1]['client_loss_variance']) if per_round_metrics else 0.0
    return {'method': method, 'alpha': alpha, 'straggler_fraction': straggler_fraction, 'seed': seed, 'mu': mu, 'final_test_accuracy': final_test_accuracy, 'final_client_loss_variance': final_client_loss_variance, 'per_round_metrics': per_round_metrics}

def run_with_tuning(method: str, alpha: float, straggler_fraction: float, seed: int) -> dict:
    """Tunes the FedProx proximal parameter mu over FEDPROX_MU_GRID.

    For each candidate mu the function runs TUNING_N_SEEDS full FL
    experiments using tuning seeds derived from seed + TUNING_SEED_OFFSET
    to ensure disjointness from the final evaluation run.  The mu that
    maximises the mean final_test_accuracy across those tuning runs is
    selected.  For FedAvg, mu is fixed at 0.0.  Returns the same dict
    structure as run_experiment plus the keys 'tuned_mu' and 'tuning_results'.
    """
    if method == 'fedavg':
        result = run_experiment(method, alpha, straggler_fraction, seed, mu=0.0)
        result['tuned_mu'] = 0.0
        result['tuning_results'] = [{'mu': 0.0, 'mean_tuned_accuracy': result['final_test_accuracy']}]
        return result
    mu_grid = list(FEDPROX_MU_GRID) if isinstance(FEDPROX_MU_GRID, (list, tuple)) else [float(FEDPROX_MU_GRID)]
    best_mu = 0.0
    best_mean_accuracy = -1.0
    tuning_results: list[dict] = []
    for mu in mu_grid:
        accs: list[float] = []
        for offset in range(TUNING_N_SEEDS):
            tuning_seed = seed + TUNING_SEED_OFFSET + offset
            res = run_experiment(method, alpha, straggler_fraction, tuning_seed, mu=mu)
            accs.append(res['final_test_accuracy'])
        mean_acc = float(np.mean(accs))
        tuning_results.append({'mu': mu, 'mean_tuned_accuracy': mean_acc})
        if mean_acc > best_mean_accuracy:
            best_mean_accuracy = mean_acc
            best_mu = mu
    result = run_experiment(method, alpha, straggler_fraction, seed, mu=best_mu)
    result['tuned_mu'] = best_mu
    result['tuning_results'] = tuning_results
    return result

def aggregate_runs(runs: list[dict]) -> dict:
    """Aggregates a list of per-run result dicts into summary statistics and per-round convergence data.

    Returns a dict with keys: method, alpha, straggler_fraction, mu,
    test_accuracy_mean, test_accuracy_std_across_seeds, client_loss_variance_mean,
    n_runs, and test_accuracy_per_round (list of dicts with 'round',
    'mean_test_accuracy', 'std_test_accuracy').
    """
    if not runs:
        raise ValueError('runs must be a non-empty list')
    method = runs[0]['method']
    alpha = runs[0]['alpha']
    straggler_fraction = runs[0]['straggler_fraction']
    for r in runs:
        if r['method'] != method:
            raise ValueError(f"Inconsistent method: expected {method}, got {r['method']}")
        if r['alpha'] != alpha:
            raise ValueError(f"Inconsistent alpha: expected {alpha}, got {r['alpha']}")
        if r['straggler_fraction'] != straggler_fraction:
            raise ValueError(f"Inconsistent straggler_fraction: expected {straggler_fraction}, got {r['straggler_fraction']}")
    mus = np.array([r['mu'] for r in runs], dtype=np.float64)
    accuracies = np.array([r['final_test_accuracy'] for r in runs], dtype=np.float64)
    loss_vars = np.array([r['final_client_loss_variance'] for r in runs], dtype=np.float64)
    n = len(runs)
    test_accuracy_std_across_seeds = float(np.std(accuracies, ddof=1)) if n > 1 else 0.0
    test_accuracy_per_round: list[dict[str, float]] = []
    n_rounds = len(runs[0]['per_round_metrics'])
    for r_idx in range(n_rounds):
        round_accs = [r['per_round_metrics'][r_idx]['test_accuracy'] for r in runs if r_idx < len(r['per_round_metrics'])]
        if round_accs:
            round_mean = float(np.mean(round_accs))
            round_std = float(np.std(round_accs, ddof=1)) if len(round_accs) > 1 else 0.0
            test_accuracy_per_round.append({'round': r_idx, 'mean_test_accuracy': round_mean, 'std_test_accuracy': round_std})
    return {'method': method, 'alpha': float(alpha), 'straggler_fraction': float(straggler_fraction), 'mu': float(np.mean(mus)), 'test_accuracy_mean': float(np.mean(accuracies)), 'test_accuracy_std_across_seeds': test_accuracy_std_across_seeds, 'client_loss_variance_mean': float(np.mean(loss_vars)), 'n_runs': n, 'test_accuracy_per_round': test_accuracy_per_round}
