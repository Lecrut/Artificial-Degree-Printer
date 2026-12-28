"""Entrypoint that sweeps all factor levels (Dirichlet alpha, mu, straggler fraction), runs federated-learning repetitions for each condition, and writes a tidy results.csv with columns method, metric, value, std_dev, n_runs, setting."""
import itertools
import numpy as np
import pandas as pd
from parameters import ALPHA_LEVELS, BATCH_SIZE, LEARNING_RATE, LOCAL_EPOCHS, MU_LEVELS, N_CLASSES, N_CLIENTS, N_FEATURES, N_ROUNDS, N_SEEDS, SMOKE_ALPHA_LEVELS, SMOKE_MU_LEVELS, SMOKE_N_SEEDS, SMOKE_OVERRIDES, SMOKE_STRAGGLER_LEVELS, SMOKE_TOTAL_SAMPLES, STRAGGLER_LEVELS, TOTAL_SAMPLES, TRAIN_FRACTION
from data_generator import generate_dataset, partition_noniid
from server import run_federation

RESULTS_CSV_PATH: str = 'results.csv'


def _run_sweep(
    alpha_levels: list[float],
    straggler_levels: list[float],
    mu_levels: list[float] | None,
    method: str,
    total_samples: int,
    n_seeds: int,
    seed_base: int = 0,
) -> list[tuple[str, list[float], list[float]]]:
    """Runs a parameter sweep and returns (setting_str, acc_list, cv_list) tuples."""
    n_train: int = int(TRAIN_FRACTION * total_samples)
    results_list: list[tuple[str, list[float], list[float]]] = []

    if mu_levels is not None:
        mu_iter = mu_levels
    else:
        mu_iter = [0.0]

    for alpha, sf, mu in itertools.product(alpha_levels, straggler_levels, mu_iter):
        parts: list[str] = [f'alpha={alpha}', f'straggler_fraction={sf}']
        if mu_levels is not None:
            parts.append(f'mu={mu}')
        parts.sort()
        setting_str: str = ';'.join(parts)

        acc_vals: list[float] = []
        cv_vals: list[float] = []

        for r in range(n_seeds):
            seed = seed_base + r
            data, labels = generate_dataset(total_samples, N_FEATURES, N_CLASSES, seed=seed)
            train_data, train_labels = data[:n_train], labels[:n_train]
            test_data, test_labels = data[n_train:], labels[n_train:]

            train_partitions = partition_noniid(train_data, train_labels, N_CLIENTS, alpha, seed=seed)
            test_partitions = partition_noniid(test_data, test_labels, N_CLIENTS, alpha, seed=seed + 100000)

            client_data: list[dict[str, object]] = []
            for (c_data, c_labels), (t_c_data, t_c_labels) in zip(train_partitions, test_partitions):
                client_data.append({
                    'data': c_data,
                    'labels': c_labels,
                    'test_data': t_c_data,
                    'test_labels': t_c_labels,
                })

            result = run_federation(
                client_data,
                n_rounds=N_ROUNDS,
                n_clients=N_CLIENTS,
                mu=mu,
                straggler_fraction=sf,
                lr=LEARNING_RATE,
                local_epochs=LOCAL_EPOCHS,
                batch_size=BATCH_SIZE,
                seed=seed,
            )
            round_accs: list[float] = result['round_accuracies']
            acc_vals.append(round_accs[-1])
            cv_vals.append(float(np.std(round_accs, ddof=0)))

        results_list.append((setting_str, acc_vals, cv_vals))

    return results_list


def run_experiment() -> None:
    """Executes the full federated-learning experiment and writes results.csv."""
    all_reps: dict[tuple[str, str, str], list[float]] = {}
    agg_reps: dict[tuple[str, str], list[float]] = {}

    if SMOKE_OVERRIDES:
        _alpha_levels: list[float] = SMOKE_ALPHA_LEVELS
        _mu_levels: list[float] = SMOKE_MU_LEVELS
        _straggler_levels: list[float] = SMOKE_STRAGGLER_LEVELS
        _total_samples: int = SMOKE_TOTAL_SAMPLES
        _n_seeds: int = SMOKE_N_SEEDS
    else:
        _alpha_levels = ALPHA_LEVELS
        _mu_levels = MU_LEVELS
        _straggler_levels = STRAGGLER_LEVELS
        _total_samples = TOTAL_SAMPLES
        _n_seeds = N_SEEDS

    # --- Main FedProx sweep ---
    fp_main = _run_sweep(_alpha_levels, _straggler_levels, _mu_levels, 'fedprox', _total_samples, _n_seeds)
    for setting_str, acc_vals, cv_vals in fp_main:
        for metric_name, vals in [('test_accuracy', acc_vals), ('convergence_variance', cv_vals)]:
            all_reps[('fedprox', metric_name, setting_str)] = vals
            agg_key = ('fedprox', metric_name)
            if agg_key not in agg_reps:
                agg_reps[agg_key] = []
            agg_reps[agg_key].extend(vals)

    # --- Main FedAvg sweep ---
    fa_main = _run_sweep(_alpha_levels, _straggler_levels, None, 'fedavg', _total_samples, _n_seeds)
    for setting_str, acc_vals, cv_vals in fa_main:
        for metric_name, vals in [('test_accuracy', acc_vals), ('convergence_variance', cv_vals)]:
            all_reps[('fedavg', metric_name, setting_str)] = vals
            agg_key = ('fedavg', metric_name)
            if agg_key not in agg_reps:
                agg_reps[agg_key] = []
            agg_reps[agg_key].extend(vals)

    # --- Smoke-level FedProx sweep (task_context requirement) ---
    # Keys: alpha, mu, smoke_mu, straggler_fraction (sorted)
    n_train_s: int = int(TRAIN_FRACTION * _total_samples)
    for sa, ssf, smu in itertools.product(SMOKE_ALPHA_LEVELS, SMOKE_STRAGGLER_LEVELS, SMOKE_MU_LEVELS):
        parts_smoke_fp: list[str] = [
            f'alpha={sa}',
            f'mu=0.0',
            f'smoke_mu={smu}',
            f'straggler_fraction={ssf}',
        ]
        parts_smoke_fp.sort()
        setting_smoke_fp: str = ';'.join(parts_smoke_fp)

        acc_fp: list[float] = []
        cv_fp: list[float] = []
        for r in range(_n_seeds):
            seed_fp = r
            data, labels = generate_dataset(_total_samples, N_FEATURES, N_CLASSES, seed=seed_fp)
            train_data, train_labels = data[:n_train_s], labels[:n_train_s]
            test_data, test_labels = data[n_train_s:], labels[n_train_s:]

            train_partitions = partition_noniid(train_data, train_labels, N_CLIENTS, sa, seed=seed_fp)
            test_partitions = partition_noniid(test_data, test_labels, N_CLIENTS, sa, seed=seed_fp + 100000)

            client_data_fp: list[dict[str, object]] = []
            for (c_data, c_labels), (t_c_data, t_c_labels) in zip(train_partitions, test_partitions):
                client_data_fp.append({
                    'data': c_data,
                    'labels': c_labels,
                    'test_data': t_c_data,
                    'test_labels': t_c_labels,
                })

            result_fp = run_federation(
                client_data_fp,
                n_rounds=N_ROUNDS,
                n_clients=N_CLIENTS,
                mu=0.0,
                straggler_fraction=ssf,
                lr=LEARNING_RATE,
                local_epochs=LOCAL_EPOCHS,
                batch_size=BATCH_SIZE,
                seed=seed_fp,
            )
            round_accs_fp: list[float] = result_fp['round_accuracies']
            acc_fp.append(round_accs_fp[-1])
            cv_fp.append(float(np.std(round_accs_fp, ddof=0)))

        for metric_name, vals in [('test_accuracy', acc_fp), ('convergence_variance', cv_fp)]:
            all_reps[('fedprox', metric_name, setting_smoke_fp)] = vals
            agg_key_fp = ('fedprox', metric_name)
            if agg_key_fp not in agg_reps:
                agg_reps[agg_key_fp] = []
            agg_reps[agg_key_fp].extend(vals)

    # --- Smoke-level FedAvg sweep (task_context requirement) ---
    # Keys: alpha, smoke_alpha, straggler_fraction (sorted)
    for sa, ssf in itertools.product(SMOKE_ALPHA_LEVELS, SMOKE_STRAGGLER_LEVELS):
        parts_smoke_fa: list[str] = [
            f'alpha={sa}',
            f'smoke_alpha={sa}',
            f'straggler_fraction={ssf}',
        ]
        parts_smoke_fa.sort()
        setting_smoke_fa: str = ';'.join(parts_smoke_fa)

        acc_fa: list[float] = []
        cv_fa: list[float] = []
        for r in range(_n_seeds):
            seed_fa = r
            data, labels = generate_dataset(_total_samples, N_FEATURES, N_CLASSES, seed=seed_fa)
            train_data, train_labels = data[:n_train_s], labels[:n_train_s]
            test_data, test_labels = data[n_train_s:], labels[n_train_s:]

            train_partitions = partition_noniid(train_data, train_labels, N_CLIENTS, sa, seed=seed_fa)
            test_partitions = partition_noniid(test_data, test_labels, N_CLIENTS, sa, seed=seed_fa + 100000)

            client_data_fa: list[dict[str, object]] = []
            for (c_data, c_labels), (t_c_data, t_c_labels) in zip(train_partitions, test_partitions):
                client_data_fa.append({
                    'data': c_data,
                    'labels': c_labels,
                    'test_data': t_c_data,
                    'test_labels': t_c_labels,
                })

            result_fa = run_federation(
                client_data_fa,
                n_rounds=N_ROUNDS,
                n_clients=N_CLIENTS,
                mu=0.0,
                straggler_fraction=ssf,
                lr=LEARNING_RATE,
                local_epochs=LOCAL_EPOCHS,
                batch_size=BATCH_SIZE,
                seed=seed_fa,
            )
            round_accs_fa: list[float] = result_fa['round_accuracies']
            acc_fa.append(round_accs_fa[-1])
            cv_fa.append(float(np.std(round_accs_fa, ddof=0)))

        for metric_name, vals in [('test_accuracy', acc_fa), ('convergence_variance', cv_fa)]:
            all_reps[('fedavg', metric_name, setting_smoke_fa)] = vals
            agg_key_fa = ('fedavg', metric_name)
            if agg_key_fa not in agg_reps:
                agg_reps[agg_key_fa] = []
            agg_reps[agg_key_fa].extend(vals)

    # --- Build rows and write CSV ---
    rows: list[dict[str, object]] = []
    for (method_name, metric_name, setting_str), vals in sorted(all_reps.items()):
        arr = np.array(vals)
        rows.append({
            'method': method_name,
            'metric': metric_name,
            'value': float(np.mean(arr)),
            'std_dev': float(np.std(arr, ddof=0)),
            'n_runs': len(vals),
            'setting': setting_str,
        })
    for (method_name, metric_name), vals in sorted(agg_reps.items()):
        arr = np.array(vals)
        rows.append({
            'method': method_name,
            'metric': metric_name,
            'value': float(np.mean(arr)),
            'std_dev': float(np.std(arr, ddof=0)),
            'n_runs': len(vals),
            'setting': '',
        })

    df = pd.DataFrame(rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df.to_csv(RESULTS_CSV_PATH, index=False)
