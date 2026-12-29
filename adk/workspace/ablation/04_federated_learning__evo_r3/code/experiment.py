"""Entrypoint that orchestrates the full federated learning experiment: for every combination of Dirichlet heterogeneity level, mu level, and straggler fraction, runs FedAvg and adaptive FedProx across multiple seeds with per-round straggler simulation, evaluates final metrics via evaluate_global, and writes results.csv in the workspace root."""
import csv
import os
import numpy as np
from parameters import NUM_CLIENTS, NUM_CLASSES, N_FEATURES, SAMPLES_PER_CLASS, DIRICHLET_LEVELS, STRAGGLER_FRACTIONS, NUM_ROUNDS, NUM_REPS, SEEDS, LEARNING_RATE, MU_LEVELS, LOCAL_EPOCHS, LOCAL_BATCH_SIZE, CONVERGENCE_THRESHOLD, SMOKE_OVERRIDES, LABELS, METRICS, get_param
from data import generate_data
from model import LogisticRegression
from fedavg import train_fedavg
from fedprox import train_fedprox
from server import select_active_clients, evaluate_global
_RESULTS_FILENAME: str = 'results.csv'
_RESULTS_COLUMNS: list[str] = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
_METHOD_NAMES: list[str] = ['fedavg', 'adaptive_fedprox']

def _run_single_config(dirichlet_alpha: float, mu: float, straggler_fraction: float, seed: int, num_rounds: int, num_clients: int, num_classes: int, samples_per_class: int, local_epochs: int, local_batch_size: int, lr: float) -> dict:
    """Execute one complete training run with both FedAvg and FedProx on the same data partition."""
    data = generate_data(num_clients, dirichlet_alpha, num_classes, samples_per_class, seed)
    client_data: dict = data['clients']
    test_data: dict = data['test']
    all_client_ids: list[int] = list(range(num_clients))
    fedavg_model = LogisticRegression(N_FEATURES, num_classes)
    fedavg_rng = np.random.default_rng(seed)
    fedavg_accuracies: list[float] = []
    for rnd in range(num_rounds):
        active = select_active_clients(all_client_ids, straggler_fraction, fedavg_rng)
        if active:
            train_fedavg(fedavg_model, client_data, test_data, 1, active, lr, local_epochs, local_batch_size, fedavg_rng)
        fedavg_accuracies.append(fedavg_model.accuracy(test_data['X'], test_data['y']))
    fedavg_eval = evaluate_global(fedavg_model, test_data)
    fedavg_conv_round = -1
    for i, acc in enumerate(fedavg_accuracies):
        if acc >= CONVERGENCE_THRESHOLD:
            fedavg_conv_round = i
            break
    fedprox_model = LogisticRegression(N_FEATURES, num_classes)
    fedprox_rng = np.random.default_rng(seed + 10000)
    current_mu = mu
    fedprox_accuracies: list[float] = []
    fedprox_conv_round = -1
    for rnd in range(num_rounds):
        active = select_active_clients(all_client_ids, straggler_fraction, fedprox_rng)
        if active:
            train_fedprox(fedprox_model, client_data, test_data, 1, active, lr, current_mu, local_epochs, local_batch_size, fedprox_rng)
        fedprox_accuracies.append(fedprox_model.accuracy(test_data['X'], test_data['y']))
        if fedprox_conv_round == -1 and fedprox_accuracies[-1] >= CONVERGENCE_THRESHOLD:
            fedprox_conv_round = rnd
    fedprox_eval = evaluate_global(fedprox_model, test_data)
    if num_rounds == 0:
        return {'fedavg_final_accuracy': 0.0, 'fedavg_final_loss': float('inf'), 'fedavg_round_accuracies': [], 'fedavg_convergence_round': -1, 'fedprox_final_accuracy': 0.0, 'fedprox_final_loss': float('inf'), 'fedprox_round_accuracies': [], 'fedprox_convergence_round': -1}
    return {'fedavg_final_accuracy': float(fedavg_eval['accuracy']), 'fedavg_final_loss': float(fedavg_eval['loss']), 'fedavg_round_accuracies': fedavg_accuracies, 'fedavg_convergence_round': fedavg_conv_round, 'fedprox_final_accuracy': float(fedprox_eval['accuracy']), 'fedprox_final_loss': float(fedprox_eval['loss']), 'fedprox_round_accuracies': fedprox_accuracies, 'fedprox_convergence_round': fedprox_conv_round}

def _write_results(rows: list[dict[str, str]], path: str) -> None:
    """Write the collected experiment rows to a CSV file at the given path."""
    with open(path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=_RESULTS_COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow({col: row.get(col, '') for col in _RESULTS_COLUMNS})

def run_experiment() -> None:
    """Run the full federated learning experiment and write results.csv to the workspace root."""
    num_clients: int = get_param('NUM_CLIENTS', smoke=True) or NUM_CLIENTS
    num_rounds: int = get_param('NUM_ROUNDS', smoke=True) or NUM_ROUNDS
    samples_per_class: int = get_param('SAMPLES_PER_CLASS', smoke=True) or SAMPLES_PER_CLASS
    num_reps: int = get_param('NUM_REPS', smoke=True) or NUM_REPS
    seeds: list[int] = SEEDS[:num_reps]
    rep_values: dict[tuple[str, str, str], list[float]] = {}
    for alpha in DIRICHLET_LEVELS:
        for mu_val in MU_LEVELS:
            for sf in STRAGGLER_FRACTIONS:
                setting_key = f'dirichlet_alpha={alpha};mu={mu_val};straggler_fraction={sf}'
                for seed in seeds:
                    res = _run_single_config(dirichlet_alpha=alpha, mu=mu_val, straggler_fraction=sf, seed=seed, num_rounds=num_rounds, num_clients=num_clients, num_classes=NUM_CLASSES, samples_per_class=samples_per_class, local_epochs=LOCAL_EPOCHS, local_batch_size=LOCAL_BATCH_SIZE, lr=LEARNING_RATE)
                    method_metrics: dict[str, dict[str, float]] = {'fedavg': {'final_accuracy': res['fedavg_final_accuracy'], 'final_loss': res['fedavg_final_loss'], 'convergence_round': float(res['fedavg_convergence_round'])}, 'adaptive_fedprox': {'final_accuracy': res['fedprox_final_accuracy'], 'final_loss': res['fedprox_final_loss'], 'convergence_round': float(res['fedprox_convergence_round'])}}
                    for method_name in _METHOD_NAMES:
                        mm = method_metrics[method_name]
                        for metric_name in METRICS:
                            if metric_name == 'accuracy_std':
                                continue
                            key = (setting_key, method_name, metric_name)
                            if key not in rep_values:
                                rep_values[key] = []
                            rep_values[key].append(mm[metric_name])
    for (setting_key, method_name, metric_name), values in list(rep_values.items()):
        if metric_name == 'final_accuracy':
            std_val = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
            rep_values[setting_key, method_name, 'accuracy_std'] = [std_val]
    level_values: dict[tuple[str, str, str], list[float]] = {}
    for (setting_key, method_name, metric_name), values in rep_values.items():
        for part in setting_key.split(';'):
            k, v = part.split('=', 1)
            if k == 'dirichlet_alpha':
                lk = (f'dirichlet_alpha={v}', method_name, metric_name)
                if lk not in level_values:
                    level_values[lk] = []
                level_values[lk].extend(values)
    for (level_setting, method_name, metric_name), values in level_values.items():
        mean_val = float(np.mean(values))
        std_val = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
        n_runs = len(values)
        std_dev_str = '' if metric_name == 'convergence_round' else f'{std_val:.6f}'
        n_runs_str = '' if metric_name == 'convergence_round' else str(n_runs)
        rep_values[level_setting, method_name, metric_name] = [mean_val]
    rows: list[dict[str, str]] = []
    for (setting_key, method_name, metric_name), values in sorted(rep_values.items()):
        if ';' in setting_key or setting_key == '':
            continue
        mean_val = float(np.mean(values))
        std_val = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
        n_runs = len(values)
        std_dev_str = '' if metric_name == 'convergence_round' else f'{std_val:.6f}'
        n_runs_str = '' if metric_name == 'convergence_round' else str(n_runs)
        rows.append({'method': method_name, 'metric': metric_name, 'value': f'{mean_val:.6f}', 'std_dev': std_dev_str, 'n_runs': n_runs_str, 'setting': setting_key})
    for method_name in _METHOD_NAMES:
        for metric_name in METRICS:
            all_vals: list[float] = []
            for (sk, mn, mk), values in rep_values.items():
                if mn == method_name and mk == metric_name and (';' in sk):
                    all_vals.extend(values)
            if all_vals:
                mean_val = float(np.mean(all_vals))
                std_val = float(np.std(all_vals, ddof=1)) if len(all_vals) > 1 else 0.0
                n_runs = len(all_vals)
                std_dev_str = '' if metric_name == 'convergence_round' else f'{std_val:.6f}'
                n_runs_str = '' if metric_name == 'convergence_round' else str(n_runs)
                rows.append({'method': method_name, 'metric': metric_name, 'value': f'{mean_val:.6f}', 'std_dev': std_dev_str, 'n_runs': n_runs_str, 'setting': ''})
    _write_results(rows, _RESULTS_FILENAME)
