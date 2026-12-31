"""Punkt wejścia eksperymentu: orkiestracja pełnego przebiegu badania — generowanie danych syntetycznej wielokanałowej telemetrii fizjologicznej, uruchamianie detektorów (DIF i komitet losowych podprzestrzeni), ocena i zapis wyników do results.csv."""
import pandas as pd
import numpy as np
from parameters import N_CHANNELS, T_NORMAL, ANOMALY_RATIO, RANDOM_SEEDS, N_SUBSPACES_LEVELS, SUBSPACE_FRACTION_LEVELS, N_REPETITIONS_LEVELS, SMOKE_OVERRIDES, ZSCORE_THRESHOLD
from data_generator import generate_multi_anomaly_dataset
from baseline_dif import DeepIsolationForest
from ensemble import RandomSubspaceEnsemble
from evaluation import compute_metrics, aggregate_metrics, PRECISION, RECALL, F1_SCORE, F1_STD
DIF_THRESHOLD: float = 0.55
METRIC_NAMES: list[str] = [PRECISION, RECALL, F1_SCORE]
RESULT_COLUMNS: list[str] = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
RESULTS_PATH: str = 'results.csv'

def run_experiment() -> None:
    """Orchestrate the full experiment on synthetic multi-channel physiological telemetry and write results.csv to the workspace root."""
    from parameters import N_ANOMALY_TYPES
    t_length: int = T_NORMAL
    if 'T_NORMAL' in SMOKE_OVERRIDES:
        t_length = SMOKE_OVERRIDES['T_NORMAL']
    dif_runs: list[dict] = []
    rs_runs: list[dict] = []
    for n_repetitions in N_REPETITIONS_LEVELS:
        dif_setting = f'n_repetitions={n_repetitions}'
        for seed in RANDOM_SEEDS:
            for rep_idx in range(n_repetitions):
                rep_seed = seed * 1000 + rep_idx
                rng = np.random.default_rng(rep_seed)
                data, ground_truth = generate_multi_anomaly_dataset(n_channels=N_CHANNELS, t_length=t_length, anomaly_ratio=ANOMALY_RATIO, n_types=N_ANOMALY_TYPES, rng=rng)
                transposed = data.T
                train_mask = ground_truth == 0
                train_data = transposed[train_mask]
                test_data = transposed
                dif_model = DeepIsolationForest(random_state=rep_seed)
                dif_model.fit(train_data)
                dif_scores = dif_model.score(test_data)
                dif_metrics = compute_metrics(dif_scores, ground_truth, DIF_THRESHOLD)
                dif_metrics['method'] = 'dif'
                dif_metrics['setting'] = dif_setting
                dif_runs.append(dif_metrics)
    for n_repetitions in N_REPETITIONS_LEVELS:
        for n_subspaces in N_SUBSPACES_LEVELS:
            for subspace_fraction in SUBSPACE_FRACTION_LEVELS:
                setting = f'n_subspaces={n_subspaces};subspace_fraction={subspace_fraction};n_repetitions={n_repetitions}'
                for seed in RANDOM_SEEDS:
                    for rep_idx in range(n_repetitions):
                        rep_seed = seed * 1000 + rep_idx
                        rng = np.random.default_rng(rep_seed)
                        data, ground_truth = generate_multi_anomaly_dataset(n_channels=N_CHANNELS, t_length=t_length, anomaly_ratio=ANOMALY_RATIO, n_types=N_ANOMALY_TYPES, rng=rng)
                        transposed = data.T
                        train_mask = ground_truth == 0
                        train_data = transposed[train_mask]
                        test_data = transposed
                        rs_model = RandomSubspaceEnsemble(n_subspaces=n_subspaces, subspace_fraction=subspace_fraction, rng_seed=rep_seed)
                        rs_model.fit(train_data)
                        rs_scores = rs_model.score(test_data)
                        rs_metrics = compute_metrics(rs_scores, ground_truth, ZSCORE_THRESHOLD)
                        rs_metrics['method'] = 'random_subspace'
                        rs_metrics['setting'] = setting
                        rs_runs.append(rs_metrics)
    all_agg = aggregate_metrics(dif_runs + rs_runs)
    for method in ('dif', 'random_subspace'):
        f1_std_value: str = ''
        for row in all_agg:
            if row['method'] == method and row['metric'] == F1_SCORE and (row['setting'] == ''):
                f1_std_value = row['std_dev']
                break
        all_agg.append({'method': method, 'metric': F1_STD, 'value': f1_std_value, 'std_dev': '', 'n_runs': '', 'setting': ''})
    df = pd.DataFrame(all_agg, columns=RESULT_COLUMNS)
    df.to_csv(RESULTS_PATH, index=False)
