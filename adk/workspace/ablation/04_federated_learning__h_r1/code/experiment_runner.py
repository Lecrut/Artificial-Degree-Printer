"""Orchestrate the full federated learning experiment: iterate over Dirichlet alpha levels, methods, straggler fractions, and repetition seeds, run the simulation loop, record per-round test accuracy, gradient disagreement, and wall-clock timing, and collect all results into a tidy DataFrame containing both per-round rows (communication_round >= 0) and aggregate rows (communication_round == -1)."""
import time
import numpy as np
import pandas as pd
from parameters import NUM_CLIENTS, FRACTION_CLIENTS_PER_ROUND, LOCAL_EPOCHS, LOCAL_LEARNING_RATE, N_SAMPLES, N_FEATURES, N_CLASSES, N_TEST_SAMPLES, DIRICHLET_ALPHA_LEVELS, STRAGGLER_FRACTIONS, MU_FIXED_LEVELS, NUM_ROUNDS, NUM_REPETITIONS, SEEDS, ADAPTIVE_MU_MIN
from data_generator import generate_dataset, dirichlet_partition
from model import init_weights, forward, accuracy
import fedavg
import fedprox
import adaptive_fedprox
_METHOD_FEDAVG: str = 'fedavg'
_METHOD_FEDPROX_FIXED: str = 'fedprox_fixed'
_METHOD_ADAPTIVE_FEDPROX: str = 'adaptive_fedprox'
_ROUND_AGGREGATE: int = -1

def run_experiment() -> pd.DataFrame:
    """Run the full federated learning experiment and return a tidy results DataFrame."""
    import parameters
    seeds = parameters.SEEDS[:parameters.NUM_REPETITIONS]
    all_rows: list[dict] = []
    for alpha in parameters.DIRICHLET_ALPHA_LEVELS:
        for straggler_frac in parameters.STRAGGLER_FRACTIONS:
            for seed in seeds:
                X_train, y_train, X_test, y_test = generate_dataset(parameters.N_SAMPLES, parameters.N_FEATURES, parameters.N_CLASSES, seed)
                client_data = dirichlet_partition(X_train, y_train, parameters.NUM_CLIENTS, alpha, seed)
                W_init, b_init = init_weights(parameters.N_FEATURES, parameters.N_CLASSES, seed)
                rng_fedavg = np.random.default_rng(seed)
                _run_single_method(all_rows, W_init, b_init, client_data, straggler_frac, rng_fedavg, X_test, y_test, _METHOD_FEDAVG, float(alpha), float(straggler_frac), 0.0)
                for mu_level in parameters.MU_FIXED_LEVELS:
                    rng_fedprox = np.random.default_rng(seed)
                    _run_single_method(all_rows, W_init, b_init, client_data, straggler_frac, rng_fedprox, X_test, y_test, _METHOD_FEDPROX_FIXED, float(alpha), float(straggler_frac), float(mu_level))
                rng_adaptive = np.random.default_rng(seed)
                _run_single_method(all_rows, W_init, b_init, client_data, straggler_frac, rng_adaptive, X_test, y_test, _METHOD_ADAPTIVE_FEDPROX, float(alpha), float(straggler_frac), 0.0)
    return _build_dataframe(all_rows)

def _run_single_method(all_rows: list[dict], W_init: np.ndarray, b_init: np.ndarray, client_data: list[tuple[np.ndarray, np.ndarray]], straggler_frac: float, rng: np.random.Generator, X_test: np.ndarray, y_test: np.ndarray, method: str, alpha: float, straggler_val: float, mu_level: float) -> None:
    """Run one method for one seed and append per-round and per-seed rows to all_rows."""
    import parameters
    W, b = (W_init.copy(), b_init.copy())
    round_accuracies: list[float] = []
    round_times: list[float] = []
    round_disagreements: list[float] = []
    round_mu_values: list[float] = []
    total_time: float = 0.0
    disagreement_prev: float = 0.0
    setting = _setting_str(alpha, straggler_val, mu_level, method)
    for r in range(parameters.NUM_ROUNDS):
        t0 = time.monotonic()
        if method == _METHOD_ADAPTIVE_FEDPROX:
            W, b, mu_used, disagreement = adaptive_fedprox.run_round(W, b, client_data, parameters.NUM_CLIENTS, parameters.FRACTION_CLIENTS_PER_ROUND, straggler_frac, parameters.LOCAL_LEARNING_RATE, parameters.LOCAL_EPOCHS, rng, disagreement_prev)
            disagreement_prev = disagreement
            round_mu_values.append(float(mu_used))
            round_disagreements.append(float(disagreement))
        elif method == _METHOD_FEDAVG:
            W, b = fedavg.run_round(W, b, client_data, parameters.NUM_CLIENTS, parameters.FRACTION_CLIENTS_PER_ROUND, straggler_frac, parameters.LOCAL_LEARNING_RATE, parameters.LOCAL_EPOCHS, 0.0, rng)
        else:
            W, b = fedprox.run_round(W, b, client_data, parameters.NUM_CLIENTS, parameters.FRACTION_CLIENTS_PER_ROUND, straggler_frac, parameters.LOCAL_LEARNING_RATE, parameters.LOCAL_EPOCHS, mu_level, rng)
        round_time = time.monotonic() - t0
        total_time += round_time
        probs = forward(W, b, X_test)
        acc = float(accuracy(probs, y_test))
        round_accuracies.append(acc)
        round_times.append(round_time)
        all_rows.append({'method': method, 'metric': 'test_accuracy', 'value': acc, 'std_dev': float('nan'), 'n_runs': np.nan, 'setting': setting, 'communication_round': r, 'mu': float(mu_level), 'dirichlet_alpha': alpha, 'straggler_fraction': straggler_val, '_row_type': 'per_round'})
        if method == _METHOD_ADAPTIVE_FEDPROX:
            all_rows.append({'method': method, 'metric': 'gradient_disagreement', 'value': float(disagreement), 'std_dev': float('nan'), 'n_runs': np.nan, 'setting': setting, 'communication_round': r, 'mu': float(round_mu_values[-1]), 'dirichlet_alpha': alpha, 'straggler_fraction': straggler_val, '_row_type': 'per_round'})
    final_acc = round_accuracies[-1]
    acc_std = float(np.std(round_accuracies, ddof=1)) if parameters.NUM_ROUNDS > 1 else 0.0
    total_gd = round_disagreements[-1] if round_disagreements else float('nan')
    all_rows.append({'method': method, 'metric': 'test_accuracy', 'value': final_acc, 'std_dev': float('nan'), 'n_runs': np.nan, 'setting': setting, 'communication_round': -2, 'mu': float(mu_level), 'dirichlet_alpha': alpha, 'straggler_fraction': straggler_val, '_row_type': 'per_seed'})
    all_rows.append({'method': method, 'metric': 'accuracy_std', 'value': acc_std, 'std_dev': float('nan'), 'n_runs': np.nan, 'setting': setting, 'communication_round': -2, 'mu': float(mu_level), 'dirichlet_alpha': alpha, 'straggler_fraction': straggler_val, '_row_type': 'per_seed'})
    all_rows.append({'method': method, 'metric': 'wall_clock_seconds', 'value': total_time, 'std_dev': float('nan'), 'n_runs': np.nan, 'setting': setting, 'communication_round': -2, 'mu': float(mu_level), 'dirichlet_alpha': alpha, 'straggler_fraction': straggler_val, '_row_type': 'per_seed'})
    if method == _METHOD_ADAPTIVE_FEDPROX:
        all_rows.append({'method': method, 'metric': 'gradient_disagreement', 'value': total_gd, 'std_dev': float('nan'), 'n_runs': np.nan, 'setting': setting, 'communication_round': -2, 'mu': float(round_mu_values[-1]), 'dirichlet_alpha': alpha, 'straggler_fraction': straggler_val, '_row_type': 'per_seed'})

def _setting_str(alpha: float, straggler_frac: float, mu: float, method: str) -> str:
    """Encode a setting string from experimental condition values."""
    parts = [f'dirichlet_alpha={alpha}', f'straggler_fraction={straggler_frac}']
    if method == _METHOD_FEDPROX_FIXED and mu != 0.0:
        parts.append(f'mu_fixed={mu}')
    return ';'.join(parts)

def _build_dataframe(all_rows: list[dict]) -> pd.DataFrame:
    """Build the tidy results DataFrame with per-round and aggregate rows from collected row dicts."""
    df = pd.DataFrame(all_rows)
    per_round_df = df[df['_row_type'] == 'per_round'].drop(columns=['_row_type']).reset_index(drop=True)
    per_seed_df = df[df['_row_type'] == 'per_seed'].drop(columns=['_row_type'])
    agg_rows: list[dict] = []
    group_keys = ['method', 'metric', 'dirichlet_alpha', 'straggler_fraction', 'mu']
    for group_key, group in per_seed_df.groupby(group_keys):
        method, metric, alpha_val, straggler_val, mu_val_group = group_key
        values = group['value'].tolist()
        n_runs = len(values)
        mean_val = float(np.mean(values))
        std_val = float(np.std(values, ddof=1)) if n_runs > 1 else float('nan')
        mu_out = float(mu_val_group)
        agg_rows.append({'method': method, 'metric': metric, 'value': mean_val, 'std_dev': std_val, 'n_runs': n_runs, 'setting': '', 'communication_round': _ROUND_AGGREGATE, 'mu': mu_out})
    agg_df = pd.DataFrame(agg_rows)
    columns = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting', 'communication_round', 'mu']
    per_round_df = per_round_df[columns]
    result = pd.concat([per_round_df, agg_df[columns]], ignore_index=True)
    return result
