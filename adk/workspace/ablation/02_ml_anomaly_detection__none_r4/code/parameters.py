"""Hold every research parameter, experiment factor levels, smoke overrides and display labels for the anomaly detection experiment."""

N_CHANNELS: int = 8
N_SAMPLES: int = 500
N_SUBSPACES: int = 15
N_TREES: int = 100
SUBSAMPLE_SIZE: int = 256
DEVIATION_WEIGHT: float = 0.5
Z_THRESHOLD: float = 2.5
ANOMALY_FRACTION: float = 0.1
N_REPEATS: int = 10
SEEDS: list[int] = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
ANOMALY_SUBSET_LEVELS: list[int] = [1, 2, 4, 8]
ANOMALY_SUBSET_LABELS: dict[str, str] = {'1': '1 kanał', '2': '2 kanały', '4': '4 kanały', '8': '8 kanałów (wszystkie)'}
SMOKE_OVERRIDES: dict[str, int] = {'N_SAMPLES': 80, 'N_REPEATS': 2, 'N_SUBSPACES': 5, 'N_TREES': 25, 'SUBSAMPLE_SIZE': 64}
LABELS: dict[str, str] = {'AUROC': 'Area Under ROC Curve', 'AUPRC': 'Area Under Precision-Recall Curve', 'F1': 'F1 Score', 'random_subspace': 'Komitet losowych podprzestrzeni', 'zscore': 'Detektor wartości Z'}
