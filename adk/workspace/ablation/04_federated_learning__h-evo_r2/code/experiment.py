"""Experiment entrypoint that generates synthetic data, partitions it across clients with Dirichlet heterogeneity and per-client train/test splits, runs FedAvg, FedProx with the best fixed mu, and Adaptive FedProx across all heterogeneity levels and repetitions, then writes tidy results to results.csv."""
import numpy as np
import pandas as pd
from fl_parameters import N_ROUNDS, N_REPETITIONS, SEEDS, N_CLIENTS, CLIENT_FRACTION, LOCAL_EPOCHS, LOCAL_LR, N_FEATURES, N_CLASSES, N_SAMPLES_TOTAL, STRAGGLER_FRACTION, ALPHA_LEVELS, MU_LEVELS, METHOD_NAMES
from synthetic_data import generate_data, partition_dirichlet
from local_model import LogisticModel
from fl_engine import run_federation
from adaptive_prox import run_adaptive_federation
_TRAIN_FRACTION: float = 0.8

def main() -> None:
    """Entrypoint that runs the full federated learning experiment and writes results.csv to the workspace root."""
    X, y = generate_data(N_FEATURES, N_CLASSES, N_SAMPLES_TOTAL)
    all_rows: list[dict] = []
    for alpha in ALPHA_LEVELS:
        fedavg_accs: list[float] = []
        fedavg_settings: list[str] = []
        fedprox_accs_by_mu: dict[float, list[float]] = {mu: [] for mu in MU_LEVELS}
        fedprox_settings_by_mu_str: dict[float, list[str]] = {mu: [] for mu in MU_LEVELS}
        adaptive_accs: list[float] = []
        adaptive_settings: list[str] = []
        for i in range(N_REPETITIONS):
            seed = SEEDS[i]
            np.random.seed(seed)
            client_partitions = partition_dirichlet(X, y, N_CLIENTS, alpha)
            client_data_train: list[tuple[np.ndarray, np.ndarray]] = []
            test_X_list: list[np.ndarray] = []
            test_y_list: list[np.ndarray] = []
            for j in range(N_CLIENTS):
                Xi, yi = client_partitions[j]
                n_i = len(Xi)
                if n_i == 0:
                    client_data_train.append((np.empty((0, N_FEATURES), dtype=np.float64), np.empty((0,), dtype=np.int64)))
                    continue
                indices = np.arange(n_i)
                sorted_indices = np.sort(indices)
                n_train = int(n_i * _TRAIN_FRACTION)
                train_idx = sorted_indices[:n_train]
                test_idx = sorted_indices[n_train:]
                train_X = Xi[train_idx].astype(np.float64)
                train_y = yi[train_idx].astype(np.int64)
                test_X = Xi[test_idx].astype(np.float64)
                test_y = yi[test_idx].astype(np.int64)
                client_data_train.append((train_X, train_y))
                if test_X.shape[0] > 0:
                    test_X_list.append(test_X)
                    test_y_list.append(test_y)
            if not test_X_list:
                continue
            X_test_pool = np.concatenate(test_X_list, axis=0)
            y_test_pool = np.concatenate(test_y_list)
            result_fedavg = run_federation(0.0, client_data_train, X_test_pool, y_test_pool, seed)
            acc_fedavg = float(result_fedavg['test_accuracies'][-1])
            fedavg_accs.append(acc_fedavg)
            fedavg_settings.append(f'alpha={alpha};seed={seed}')
            for candidate_mu in MU_LEVELS:
                result_mu = run_federation(candidate_mu, client_data_train, X_test_pool, y_test_pool, seed)
                acc_mu = float(result_mu['test_accuracies'][-1])
                fedprox_accs_by_mu[candidate_mu].append(acc_mu)
                fedprox_settings_by_mu_str[candidate_mu].append(f'alpha={alpha};mu={candidate_mu};seed={seed}')
            result_adaptive = run_adaptive_federation(client_data_train, X_test_pool, y_test_pool, alpha, seed)
            acc_adaptive = float(result_adaptive['test_accuracies'][-1])
            adaptive_accs.append(acc_adaptive)
            adaptive_settings.append(f'alpha={alpha};seed={seed}')
        simple_methods: list[tuple[str, list[float], list[str]]] = [('fedavg', fedavg_accs, fedavg_settings), ('adaptive_fedprox', adaptive_accs, adaptive_settings)]
        for method, rep_accs, rep_settings in simple_methods:
            if len(rep_accs) == 0:
                continue
            for k in range(len(rep_accs)):
                all_rows.append({'method': method, 'metric': 'test_accuracy', 'value': rep_accs[k], 'std_dev': '', 'n_runs': 1, 'setting': rep_settings[k]})
            accs_arr = np.array(rep_accs)
            mean_acc = float(np.mean(accs_arr))
            std_acc = float(np.std(accs_arr, ddof=1)) if len(accs_arr) > 1 else 0.0
            n_actual = len(rep_accs)
            all_rows.append({'method': method, 'metric': 'test_accuracy', 'value': mean_acc, 'std_dev': std_acc, 'n_runs': n_actual, 'setting': f'alpha={alpha}'})
            all_rows.append({'method': method, 'metric': 'final_accuracy_std', 'value': std_acc, 'std_dev': '', 'n_runs': n_actual, 'setting': f'alpha={alpha}'})
        n_reps_actual = len(next(iter(fedprox_accs_by_mu.values())))
        for candidate_mu in MU_LEVELS:
            mu_accs = fedprox_accs_by_mu[candidate_mu]
            if len(mu_accs) == 0:
                continue
            mu_strs = fedprox_settings_by_mu_str[candidate_mu]
            for k in range(len(mu_accs)):
                all_rows.append({'method': 'fedprox_fixed', 'metric': 'test_accuracy', 'value': mu_accs[k], 'std_dev': '', 'n_runs': 1, 'setting': mu_strs[k]})
            mu_arr = np.array(mu_accs)
            mean_mu = float(np.mean(mu_arr))
            std_mu = float(np.std(mu_arr, ddof=1)) if len(mu_arr) > 1 else 0.0
            n_mu = len(mu_accs)
            all_rows.append({'method': 'fedprox_fixed', 'metric': 'test_accuracy', 'value': mean_mu, 'std_dev': std_mu, 'n_runs': n_mu, 'setting': f'alpha={alpha};mu={candidate_mu}'})
            all_rows.append({'method': 'fedprox_fixed', 'metric': 'final_accuracy_std', 'value': std_mu, 'std_dev': '', 'n_runs': n_mu, 'setting': f'alpha={alpha};mu={candidate_mu}'})
        best_accs_per_rep: list[float] = []
        for rep_idx in range(n_reps_actual):
            accs_for_rep = [fedprox_accs_by_mu[mu][rep_idx] for mu in MU_LEVELS if len(fedprox_accs_by_mu[mu]) > rep_idx]
            if accs_for_rep:
                best_accs_per_rep.append(max(accs_for_rep))
        if best_accs_per_rep:
            best_arr = np.array(best_accs_per_rep)
            best_mean = float(np.mean(best_arr))
            best_std = float(np.std(best_arr, ddof=1)) if len(best_arr) > 1 else 0.0
            all_rows.append({'method': 'fedprox_fixed', 'metric': 'test_accuracy', 'value': best_mean, 'std_dev': best_std, 'n_runs': len(best_accs_per_rep), 'setting': f'alpha={alpha}'})
            all_rows.append({'method': 'fedprox_fixed', 'metric': 'final_accuracy_std', 'value': best_std, 'std_dev': '', 'n_runs': len(best_accs_per_rep), 'setting': f'alpha={alpha}'})
    for method in METHOD_NAMES:
        method_rows = [r for r in all_rows if r['method'] == method and r['metric'] == 'test_accuracy' and (r['setting'] != '')]
        if method_rows:
            values = [r['value'] for r in method_rows]
            mean_val = float(np.mean(values))
            std_val = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
            all_rows.append({'method': method, 'metric': 'test_accuracy', 'value': mean_val, 'std_dev': std_val, 'n_runs': len(values), 'setting': ''})
        method_std_rows = [r for r in all_rows if r['method'] == method and r['metric'] == 'final_accuracy_std' and (r['setting'] != '')]
        if method_std_rows:
            std_values = [r['value'] for r in method_std_rows]
            mean_std = float(np.mean(std_values))
            std_std = float(np.std(std_values, ddof=1)) if len(std_values) > 1 else 0.0
            all_rows.append({'method': method, 'metric': 'final_accuracy_std', 'value': mean_std, 'std_dev': std_std, 'n_runs': len(std_values), 'setting': ''})
    df = pd.DataFrame(all_rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df.to_csv('results.csv', index=False)
