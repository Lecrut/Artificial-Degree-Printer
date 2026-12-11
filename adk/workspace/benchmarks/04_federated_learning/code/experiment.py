"""Experiment entrypoint that runs FedAvg, FedProx, and Adaptive FedProx across all Dirichlet alpha levels and straggler fractions, aggregates metrics over repetitions and seeds, and writes results.csv."""
import csv
import numpy as np
from parameters import N_CLIENTS, N_ROUNDS, N_REPETITIONS, N_SEEDS, DIRICHLET_ALPHAS, STRAGGLER_FRACTIONS, FEDPROX_MU_VALUES, ASYMPTOTIC_ACC_THRESHOLD, RANDOM_SEED
from data_generator import get_federated_dataset
from fedavg import run_fedavg
from fedprox import run_fedprox
from adaptive_fedprox import run_adaptive_fedprox
from metrics import aggregate_metrics

RESULTS_FILENAME: str = 'results.csv'
DRIFT_WINDOW: int = 10


def run_experiment() -> None:
    """Run the complete federated learning experiment and write results.csv to the workspace root."""
    all_rows: list[dict[str, str | float]] = []

    # Collect per-setting results for aggregate computation
    all_settings_results: dict[str, dict[str, list[list[dict[str, float]]]]] = {}

    for alpha in DIRICHLET_ALPHAS:
        for straggler_fraction in STRAGGLER_FRACTIONS:
            setting_key = f"alpha={alpha};straggler_fraction={straggler_fraction}"
            all_settings_results[setting_key] = {}

            for seed_idx in range(N_SEEDS):
                seed = RANDOM_SEED + seed_idx
                X_train, y_train, X_test, y_test, client_partitions = get_federated_dataset(alpha, seed)

                # Build canonical data_partition and test_data
                data_partition: list[tuple[np.ndarray, np.ndarray]] = [
                    (X_train[client_partitions[i]], y_train[client_partitions[i]])
                    for i in range(N_CLIENTS)
                ]
                test_data: tuple[np.ndarray, np.ndarray] = (X_test, y_test)

                # Run FedAvg
                fedavg_histories: list[list[dict[str, float]]] = []
                for rep in range(N_REPETITIONS):
                    rep_seed = seed * 1000 + rep * 100
                    history = run_fedavg(data_partition, test_data, straggler_fraction, rep_seed)
                    fedavg_histories.append(history)
                all_settings_results[setting_key]['fedavg'] = all_settings_results[setting_key].get('fedavg', []) + fedavg_histories

                # Run FedProx for each mu
                for mu in FEDPROX_MU_VALUES:
                    method_name = f"fedprox_mu{mu}"
                    fedprox_histories: list[list[dict[str, float]]] = []
                    for rep in range(N_REPETITIONS):
                        rep_seed = seed * 1000 + rep * 100 + 1
                        history = run_fedprox(data_partition, test_data, mu, straggler_fraction, rep_seed)
                        fedprox_histories.append(history)
                    all_settings_results[setting_key][method_name] = all_settings_results[setting_key].get(method_name, []) + fedprox_histories

                # Run Adaptive FedProx
                adaptive_histories: list[list[dict[str, float]]] = []
                for rep in range(N_REPETITIONS):
                    rep_seed = seed * 1000 + rep * 100 + 2
                    history = run_adaptive_fedprox(data_partition, test_data, straggler_fraction, rep_seed)
                    adaptive_histories.append(history)
                all_settings_results[setting_key]['adaptive_fedprox'] = all_settings_results[setting_key].get('adaptive_fedprox', []) + adaptive_histories

    # Now compute metrics and write rows
    method_names = ['fedavg'] + [f"fedprox_mu{mu}" for mu in FEDPROX_MU_VALUES] + ['adaptive_fedprox']

    # Per-setting rows
    for setting_key, methods_data in all_settings_results.items():
        for method_name in method_names:
            histories = methods_data[method_name]
            if not histories:
                continue

            # Aggregate metrics via aggregate_metrics
            agg = aggregate_metrics(histories)

            # Write final_accuracy
            all_rows.append({
                'method': method_name,
                'metric': 'final_accuracy',
                'value': f"{agg['final_accuracy']:.6f}",
                'std_dev': '',
                'n_runs': len(histories),
                'setting': setting_key
            })
            # Write accuracy_std
            all_rows.append({
                'method': method_name,
                'metric': 'accuracy_std',
                'value': f"{agg['accuracy_std']:.6f}",
                'std_dev': '',
                'n_runs': len(histories),
                'setting': setting_key
            })
            # Write convergence_rounds
            all_rows.append({
                'method': method_name,
                'metric': 'convergence_rounds',
                'value': f"{agg['convergence_rounds']:.6f}",
                'std_dev': '',
                'n_runs': len(histories),
                'setting': setting_key
            })
            # Write client_drift
            all_rows.append({
                'method': method_name,
                'metric': 'client_drift',
                'value': f"{agg['client_drift']:.6f}",
                'std_dev': '',
                'n_runs': len(histories),
                'setting': setting_key
            })

            # Per-round accuracy rows
            for r in range(N_ROUNDS):
                round_accuracies = []
                for hist in histories:
                    if r < len(hist):
                        round_accuracies.append(hist[r]['accuracy'])
                if not round_accuracies:
                    continue
                mean_acc = float(np.mean(round_accuracies))
                std_acc = float(np.std(round_accuracies, ddof=0)) if len(round_accuracies) > 1 else ''
                all_rows.append({
                    'method': method_name,
                    'metric': f'accuracy_per_round_r{r}',
                    'value': f"{mean_acc:.6f}",
                    'std_dev': f"{std_acc:.6f}" if std_acc != '' else '',
                    'n_runs': len(round_accuracies),
                    'setting': setting_key
                })

    # Aggregate rows (empty setting) across all settings
    for method_name in method_names:
        # Collect all histories across all settings
        all_method_histories: list[list[dict[str, float]]] = []
        for setting_key, methods_data in all_settings_results.items():
            all_method_histories.extend(methods_data[method_name])

        if not all_method_histories:
            continue

        agg = aggregate_metrics(all_method_histories)

        all_rows.append({
            'method': method_name,
            'metric': 'final_accuracy',
            'value': f"{agg['final_accuracy']:.6f}",
            'std_dev': '',
            'n_runs': len(all_method_histories),
            'setting': ''
        })
        all_rows.append({
            'method': method_name,
            'metric': 'accuracy_std',
            'value': f"{agg['accuracy_std']:.6f}",
            'std_dev': '',
            'n_runs': len(all_method_histories),
            'setting': ''
        })
        all_rows.append({
            'method': method_name,
            'metric': 'convergence_rounds',
            'value': f"{agg['convergence_rounds']:.6f}",
            'std_dev': '',
            'n_runs': len(all_method_histories),
            'setting': ''
        })
        all_rows.append({
            'method': method_name,
            'metric': 'client_drift',
            'value': f"{agg['client_drift']:.6f}",
            'std_dev': '',
            'n_runs': len(all_method_histories),
            'setting': ''
        })

    # Write results.csv
    fieldnames = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
    with open(RESULTS_FILENAME, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)
