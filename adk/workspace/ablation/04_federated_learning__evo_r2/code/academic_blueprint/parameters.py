"""Holds all research parameters: simulation settings, factor lists, smoke overrides, and metric/method labels."""

# --- Dataset and model dimensions ---
N_CLIENTS: int = 20
N_SAMPLES: int = 2000
N_FEATURES: int = 10
N_CLASSES: int = 3

# --- Federated simulation settings ---
N_ROUNDS: int = 30
N_REPETITIONS: int = 5
SEEDS: list[int] = [42, 123, 456, 789, 1024]
DIRICHLET_LEVELS: list[float] = [0.1, 0.5, 1.0, 10.0, 100.0]
STRAGGLER_FRACTIONS: list[float] = [0.0, 0.1, 0.2, 0.4]
FEDPROX_MU_GRID: list[float] = [0.001, 0.01, 0.1, 1.0]
LEARNING_RATE: float = 0.01
LOCAL_EPOCHS: int = 5
BATCH_SIZE: int = 32
CLIENT_FRACTION: float = 0.5
VAL_FRACTION: float = 0.15
DIRICHLET_ALPHA_IID: float = 1000000.0
ACTIVE_CLIENTS_PER_ROUND: int = 10

# --- Smoke overrides for reduced workloads ---
SMOKE_OVERRIDES: dict[str, int] = {
    'N_ROUNDS': 5,
    'N_REPETITIONS': 2,
    'N_SAMPLES': 300,
    'N_CLIENTS': 5,
    'SEEDS': [42, 123],
}

# --- Metric and method names ---
METRIC_NAMES: list[str] = [
    'test_accuracy_mean',
    'test_accuracy_std_across_seeds',
    'client_loss_variance_mean',
    'test_accuracy_per_round',
]

SETTINGS_LEVELS: dict[str, list] = {
    'alpha': DIRICHLET_LEVELS,
    'straggler_fraction': STRAGGLER_FRACTIONS,
}

# --- Human-readable labels for figures and tables (Polish) ---
LABELS: dict[str, str] = {
    'test_accuracy_mean': 'Średnia dokładność testowa',
    'test_accuracy_std_across_seeds': 'Odchylenie standardowe dokładności (między ziarnami)',
    'client_loss_variance_mean': 'Średnia wariancja straty klienckiej',
    'test_accuracy_per_round': 'Dokładność testowa w funkcji rund',
    'fedavg': 'FedAvg',
    'fedprox': 'FedProx',
    'alpha': 'Parametr Dirichleta α',
    'straggler_fraction': 'Frakcja odpadających klientów',
    'mu': 'Parametr proksymalny μ',
    'method': 'Metoda',
    'metric': 'Metryka',
    'value': 'Wartość',
    'std_dev': 'Odchylenie standardowe',
    'n_runs': 'Liczba powtórzeń',
    'setting': 'Konfiguracja',
    'round': 'Runda',
}
