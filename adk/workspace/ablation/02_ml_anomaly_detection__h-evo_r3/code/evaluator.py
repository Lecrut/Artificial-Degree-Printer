"""Entrypoint module that orchestrates the full anomaly detection experiment: iterates over all factor levels and repetitions, generates synthetic data, fits and predicts with both the random subspace ensemble and the Z-score baseline, computes precision, recall, f1_score and auc_roc, and writes tidy results.csv."""
import numpy as np
import pandas as pd
from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score
from parameters import N_SAMPLES, N_CHANNELS_LEVELS, ANOMALY_RATIO_LEVELS, SUBSPACE_FRACTION_LEVELS, N_SUBSPACES, N_REPETITIONS, SEEDS, TRAIN_FRACTION, DETECTOR_THRESHOLD, SMOKE_OVERRIDES
from data_generator import generate_data
from baseline_zscore import ZScoreDetector
from random_subspace import RandomSubspaceEnsemble

RESULTS_CSV_PATH: str = 'results.csv'


def run_experiment() -> None:
    """Entrypoint that runs the complete experiment and writes results.csv to the workspace root."""
    import parameters

    n_repetitions = SMOKE_OVERRIDES.get('N_REPETITIONS', parameters.N_REPETITIONS)
    n_samples = SMOKE_OVERRIDES.get('N_SAMPLES', parameters.N_SAMPLES)
    n_subspaces = SMOKE_OVERRIDES.get('N_SUBSPACES', parameters.N_SUBSPACES)

    channels_levels = parameters.N_CHANNELS_LEVELS
    anomaly_ratio_levels = parameters.ANOMALY_RATIO_LEVELS
    subspace_fraction_levels = parameters.SUBSPACE_FRACTION_LEVELS
    seeds = parameters.SEEDS
    train_fraction = parameters.TRAIN_FRACTION
    threshold = parameters.DETECTOR_THRESHOLD

    metric_names: list[str] = ['precision', 'recall', 'f1_score', 'auc_roc']
    methods: list[str] = ['random_subspace_ensemble', 'zscore_detector']

    records: list[dict] = []

    for n_ch in channels_levels:
        for a_ratio in anomaly_ratio_levels:
            for s_frac in subspace_fraction_levels:
                setting = f'n_channels={n_ch};anomaly_ratio={a_ratio};subspace_fraction={s_frac}'
                for rep in range(n_repetitions):
                    seed_val = seeds[rep % len(seeds)]

                    data, ground_truth = generate_data(n_ch, n_samples, a_ratio, seed_val)

                    split_idx = int(train_fraction * n_samples)
                    train_data = data[:split_idx]
                    test_data = data[split_idx:]
                    gt_test = ground_truth[split_idx:]

                    # ZScoreDetector: fit/predict expect list[dict] with key "signal"
                    zscore_det = ZScoreDetector(threshold=threshold)
                    zscore_det.fit([{'signal': train_data}])
                    zscore_pred_list = zscore_det.predict([{'signal': test_data}])
                    zscore_pred = zscore_pred_list[0]
                    zscore_scores_list = zscore_det.score_samples([{'signal': test_data}])
                    zscore_scores = zscore_scores_list[0]

                    # RandomSubspaceEnsemble: fit/predict accept 2-D ndarray directly
                    rs_ensemble = RandomSubspaceEnsemble(
                        n_subspaces=n_subspaces,
                        subspace_fraction=s_frac,
                        threshold=threshold,
                        seed=seed_val,
                    )
                    rs_ensemble.fit(train_data)
                    rs_pred = rs_ensemble.predict(test_data)

                    # AUC-ROC with edge-case handling
                    unique_labels = np.unique(gt_test)
                    if len(unique_labels) == 2:
                        z_auc = float(roc_auc_score(gt_test, zscore_scores))
                        r_auc = float(roc_auc_score(gt_test, rs_pred))
                    elif len(unique_labels) == 1 and unique_labels[0] == 0:
                        z_auc = 1.0
                        r_auc = 1.0
                    else:
                        z_auc = 0.0
                        r_auc = 0.0

                    records.append({
                        'method': 'zscore_detector',
                        'precision': float(precision_score(gt_test, zscore_pred, zero_division=1)),
                        'recall': float(recall_score(gt_test, zscore_pred, zero_division=1)),
                        'f1_score': float(f1_score(gt_test, zscore_pred, zero_division=1)),
                        'auc_roc': z_auc,
                        'setting': setting,
                    })
                    records.append({
                        'method': 'random_subspace_ensemble',
                        'precision': float(precision_score(gt_test, rs_pred, zero_division=1)),
                        'recall': float(recall_score(gt_test, rs_pred, zero_division=1)),
                        'f1_score': float(f1_score(gt_test, rs_pred, zero_division=1)),
                        'auc_roc': r_auc,
                        'setting': setting,
                    })

    # Build tidy CSV rows: per-setting aggregates + overall aggregate per method/metric
    all_rows: list[dict] = []
    unique_settings = sorted(set(r['setting'] for r in records))

    for method in methods:
        for metric in metric_names:
            # Per-setting aggregate rows
            for setting in unique_settings:
                vals = [
                    r[metric] for r in records
                    if r['method'] == method and r['setting'] == setting
                ]
                if vals:
                    all_rows.append({
                        'method': method,
                        'metric': metric,
                        'value': float(np.mean(vals)),
                        'std_dev': float(np.std(vals, ddof=0)),
                        'n_runs': len(vals),
                        'setting': setting,
                    })
            # Overall aggregate row (empty setting)
            vals_all = [
                r[metric] for r in records if r['method'] == method
            ]
            if vals_all:
                all_rows.append({
                    'method': method,
                    'metric': metric,
                    'value': float(np.mean(vals_all)),
                    'std_dev': float(np.std(vals_all, ddof=0)),
                    'n_runs': len(vals_all),
                    'setting': '',
                })

    df = pd.DataFrame(all_rows)
    df.to_csv(RESULTS_CSV_PATH, index=False)
