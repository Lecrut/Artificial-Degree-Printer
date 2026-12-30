"""Central repository of all research parameters, factor levels, smoke-test overrides and display labels for the anomaly detection experiment."""


N_CHANNELS: int = 8
N_CHANNELS_LEVELS: list[int] = [4, 8, 16]
SUBSPACE_FRACTION: float = 0.5
SUBSPACE_FRACTION_LEVELS: list[float] = [0.25, 0.5, 0.75]
N_SUBSPACES: int = 30
N_REPETITIONS: int = 5
SEEDS: list[int] = [42, 43, 44, 45, 46, 47, 48, 49, 50, 51]
ANOMALY_RATIO_LEVELS: list[float] = [0.01, 0.05, 0.1]
TRAIN_FRACTION: float = 0.7
DETECTOR_THRESHOLD: float = 5.0
N_SAMPLES: int = 50
SMOKE_OVERRIDES: dict[str, int] = {'N_REPETITIONS': 2, 'N_SAMPLES': 50, 'N_SUBSPACES': 5}
LABELS: dict[str, str] = {'precision': 'Dokładność (precision)', 'recall': 'Czułość (recall)', 'f1_score': 'F1-score', 'auc_roc': 'AUC-ROC', 'random_subspace_ensemble': 'Komitet losowych podprzestrzeni', 'zscore_detector': 'Detektor wartości Z', 'n_channels': 'Liczba kanałów', 'n_subspaces': 'Liczba podprzestrzeni', 'subspace_fraction': 'Frakcja podprzestrzeni', 'anomaly_ratio': 'Proporcja anomalii'}
