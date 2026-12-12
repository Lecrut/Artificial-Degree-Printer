"""Runs the full experiment across all heterogeneity levels, straggler probabilities, methods, seeds, and repetitions, aggregating metrics and writing results.csv."""
import pandas as pd
import numpy as np
from academic_blueprint import N_CLIENTS, N_FEATURES, N_CLASSES, N_SAMPLES, ROUNDS, REPETITIONS, SEEDS, DIRICHLET_ALPHAS, STRAGGLER_PROBS, METHOD_ADAPTIVE_FEDPROX, METHOD_FIXED_FEDPROX, METHOD_FEDAVG
from data_generator import generate_clients
from fedavg import run_fedavg
from fedprox import run_fedprox
from typing import List, Dict
import numpy.typing as npt

def run_experiment() -> None:
    """Runs the full federated-learning experiment and writes results.csv in the workspace root.

    Conditions varied (encoded in the 'setting' column of results.csv as 'key=value;key=value'):
      • alpha — Dirichlet concentration parameter controlling data heterogeneity (values from DIRICHLET_ALPHAS).
      • straggler_prob — per-client dropout probability (values from STRAGGLER_PROBS).

    Methods (the 'method' column values):
      • METHOD_ADAPTIVE_FEDPROX ('adaptive_fedprox')
      • METHOD_FIXED_FEDPROX ('fixed_fedprox')
      • METHOD_FEDAVG ('fedavg')

    For every combination of (alpha, straggler_prob, method), the function iterates over each seed in SEEDS and each repetition index in range(REPETITIONS). For each such run it:
      1. Calls data_generator.generate_clients(N_CLIENTS, N_FEATURES, N_CLASSES, alpha, N_SAMPLES, seed) to produce client data.
      2. Calls run_fedavg or run_fedprox (with adaptive=True for METHOD_ADAPTIVE_FEDPROX, adaptive=False for METHOD_FIXED_FEDPROX) using the generated client data, the current straggler_prob, and a unique integer seed derived deterministically from the loop indices.
      3. Extracts 'final_loss' and 'mean_gradient_norm' from the returned dict.

    Results are aggregated across repetitions (per seed) by computing the mean and standard deviation of each metric. The function then writes results.csv with columns: method (str), metric (str), value (float), std_dev (float), n_runs (int), setting (str). For each (method, metric, setting) combination there is one row with the aggregated mean as 'value' and std as 'std_dev'. Additionally, for each (method, metric) there is one row with empty setting ('') aggregating across all settings.

    Metrics written (the 'metric' column values, matching the outline's metrics exactly):
      • 'final_loss' — for all three methods.
      • 'mean_gradient_norm' — for all three methods.

    The entrypoint writes results.csv and takes no arguments. The file is overwritten on each call. Determinism: two calls produce identical results.csv because all randomness is controlled by SEEDS and derived seeds.
    """
    metrics_to_track = ['final_loss', 'mean_gradient_norm']
    methods = [METHOD_ADAPTIVE_FEDPROX, METHOD_FIXED_FEDPROX, METHOD_FEDAVG]
    setting_rows: List[Dict[str, object]] = []
    method_metric_setting_means: Dict[tuple, List[float]] = {}
    method_metric_total_n_runs: Dict[tuple, int] = {}
    for alpha in DIRICHLET_ALPHAS:
        for straggler_prob in STRAGGLER_PROBS:
            setting_str = f'alpha={alpha};straggler_prob={straggler_prob}'
            for method in methods:
                run_values: Dict[str, List[float]] = {m: [] for m in metrics_to_track}
                for seed in SEEDS:
                    for rep_idx in range(REPETITIONS):
                        run_seed = seed * (REPETITIONS + 1) + rep_idx
                        client_data = generate_clients(N_CLIENTS, N_FEATURES, N_CLASSES, alpha, N_SAMPLES, run_seed)
                        if method == METHOD_FEDAVG:
                            result = run_fedavg(client_data, straggler_prob, run_seed)
                        elif method == METHOD_ADAPTIVE_FEDPROX:
                            result = run_fedprox(client_data, straggler_prob, run_seed, adaptive=True)
                        else:
                            result = run_fedprox(client_data, straggler_prob, run_seed, adaptive=False)
                        for m in metrics_to_track:
                            run_values[m].append(float(result[m]))
                for m in metrics_to_track:
                    values = run_values[m]
                    mean_val = float(np.mean(values))
                    std_val = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
                    n_runs = len(values)
                    setting_rows.append({'method': method, 'metric': m, 'value': mean_val, 'std_dev': std_val, 'n_runs': n_runs, 'setting': setting_str})
                    key = (method, m)
                    if key not in method_metric_setting_means:
                        method_metric_setting_means[key] = []
                        method_metric_total_n_runs[key] = 0
                    method_metric_setting_means[key].append(mean_val)
                    method_metric_total_n_runs[key] += n_runs
    aggregate_rows: List[Dict[str, object]] = []
    for (method, metric), setting_means in method_metric_setting_means.items():
        mean_val = float(np.mean(setting_means))
        std_val = float(np.std(setting_means, ddof=1)) if len(setting_means) > 1 else 0.0
        n_runs = method_metric_total_n_runs[method, metric]
        aggregate_rows.append({'method': method, 'metric': metric, 'value': mean_val, 'std_dev': std_val, 'n_runs': n_runs, 'setting': ''})
    df = pd.DataFrame(setting_rows + aggregate_rows)
    df.to_csv('results.csv', index=False)
