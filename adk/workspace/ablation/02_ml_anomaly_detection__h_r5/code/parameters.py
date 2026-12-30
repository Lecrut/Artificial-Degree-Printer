"""Central experiment configuration: constants, levels, smoke overrides and labels."""

N_CHANNELS: int = 8
TIMESTEPS: int = 1000
N_ANOMALY_TYPES: int = 3
SUBSPACE_FRACTION: float = 0.5
ENSEMBLE_SIZE: int = 100
ZSCORE_THRESHOLD: float = 3.0
ANOMALY_RATIO: float = 0.1
N_REPETITIONS: int = 10
SEEDS: list[int] = [42, 123, 456, 789, 1011, 1213, 1415, 1617, 1819, 2021]
SUBSPACE_FRACTION_LEVELS: list[float] = [0.125, 0.25, 0.5, 0.75, 1.0]
ANOMALY_TYPE_LEVELS: list[str] = ['point', 'contextual', 'collective']
SIGNAL_TRAIN_RATIO: float = 0.5
ECG_FREQ: float = 1.2
PPG_FREQ: float = 1.0
RESP_FREQ: float = 0.25
TEMP_DRIFT: float = 0.01
BASE_NOISE_STD: float = 0.15
SHARED_WALK_WEIGHT: float = 0.3
POINT_ANOMALY_STD_MULT: float = 5.0
CONTEXTUAL_ANOMALY_DURATION: int = 15
CONTEXTUAL_ANOMALY_STD_MULT: float = 3.0
COLLECTIVE_MIN_SPREAD: int = 2
WINDOW_OVERLAP_FRACTION: float = 0.5
SMOKE_OVERRIDES: dict[str, int] = {'TIMESTEPS': 20, 'N_REPETITIONS': 2}
LABELS: dict[str, str] = {'f1_score': 'F1 score', 'precision': 'Precision', 'recall': 'Recall', 'auroc': 'AUROC', 'point': 'Punktowe', 'contextual': 'Kontekstowe', 'collective': 'Zbiorowe', 'method': 'Metoda', 'metric': 'Metryka', 'setting': 'Ustawienie', 'anomaly_type': 'Typ anomalii', 'subspace_fraction': 'Udział podprzestrzeni', 'ensemble_detector': 'Komitet podprzestrzeni losowych', 'zscore_baseline': 'Detektor wartości Z'}
