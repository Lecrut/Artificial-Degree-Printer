"""Store every research parameter: experiment dimensions, repetitions, seeds, detector configurations, factor levels for factorial sweeps, smoke-run overrides and human-readable labels for tables and figures."""


N_CHANNELS: int = 10
N_SAMPLES: int = 500
N_REPEATS: int = 10
SEEDS: list[int] = [42, 43, 44, 45, 46, 47, 48, 49, 50, 51]
N_SUBSPACES: int = 20
SUBSPACE_DIM_LEVELS: list[int] = [1, 2, 3, 5, 8, 10]
SUBSPACE_DIM: int = 3
ANOMALY_TYPES: list[str] = ['spike', 'level_shift', 'dropout', 'oscillation']
ANOMALY_TYPE: str = 'spike'
ANOMALY_RATE_LEVELS: list[float] = [0.01, 0.05, 0.1, 0.15, 0.2]
ANOMALY_RATE: float = 0.05
ANOMALY_DURATION: int = 20
Z_THRESHOLD_LEVELS: list[float] = [2.0, 2.5, 3.0, 3.5, 4.0]
Z_THRESHOLD: float = 3.0
SMOKE_OVERRIDES: dict[str, int] = {'N_SAMPLES': 30, 'N_REPEATS': 1, 'N_SUBSPACES': 5}
LABELS: dict[str, str] = {'auroc': 'Area Under ROC Curve', 'auprc': 'Area Under Precision-Recall Curve', 'f1_score': 'F1 Score', 'precision': 'Precision', 'recall': 'Recall', 'random_subspace': 'Random Subspace Ensemble', 'zscore': 'Z-Score Baseline', 'subspace_dim': 'Subspace Dimension', 'anomaly_rate': 'Anomaly Rate', 'z_threshold': 'Z-Threshold', 'spike': 'Spike', 'level_shift': 'Level Shift', 'dropout': 'Dropout', 'oscillation': 'Oscillation'}
SUBSPACE_DIM_LABELS: dict[int, str] = {1: 'dim=1', 2: 'dim=2', 3: 'dim=3', 5: 'dim=5', 8: 'dim=8', 10: 'dim=10'}
ANOMALY_RATE_LABELS: dict[float, str] = {0.01: '1%', 0.05: '5%', 0.1: '10%', 0.15: '15%', 0.2: '20%'}
Z_THRESHOLD_LABELS: dict[float, str] = {2.0: '2.0σ', 2.5: '2.5σ', 3.0: '3.0σ', 3.5: '3.5σ', 4.0: '4.0σ'}
