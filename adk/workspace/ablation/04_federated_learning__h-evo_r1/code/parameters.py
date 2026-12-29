"""Store all experiment parameters as module-level constants: training settings, heterogeneity factors, smoke-run overrides, and human-readable labels for figures and tables."""

N_ROUNDS: int = 30
N_REPETITIONS: int = 5
SEEDS: list[int] = [42, 123, 7, 2024, 999]
N_CLIENTS: int = 10
CLIENT_FRACTION: float = 0.5
LOCAL_EPOCHS: int = 5
LOCAL_BATCH_SIZE: int = 32
LEARNING_RATE: float = 0.01
DIRICHLET_LEVELS: list[float] = [0.1, 0.5, 1.0]
DROPOUT_RATES: list[float] = [0.0, 0.1, 0.2]
FIXED_MU_VALUES: list[float] = [0.001, 0.01, 0.1, 1.0]
ADAPTIVE_SENSITIVITY: float = 0.1
STRAGGLER_RATE: float = 0.1
N_FEATURES: int = 10
N_CLASSES: int = 3
SAMPLES_PER_CLASS: int = 200
TEST_SIZE: float = 0.2

SMOKE_OVERRIDES: dict[str, int] = {
    'N_ROUNDS': 3,
    'N_REPETITIONS': 2,
    'N_CLIENTS': 4,
    'LOCAL_EPOCHS': 2,
    'N_FEATURES': 5,
    'SAMPLES_PER_CLASS': 30,
}

LABELS: dict[str, str] = {
    'final_test_accuracy': 'Final test accuracy',
    'cross_client_loss_variance': 'Cross-client loss variance',
    'adaptive_fedprox': 'Adaptive FedProx',
    'fedavg': 'FedAvg',
    'fedprox_fixed': 'FedProx (fixed \u03bc)',
    'dirichlet_alpha': 'Dirichlet \u03b1',
    'mu': 'Proximal weight \u03bc',
    'setting': 'Condition',
    'method': 'Method',
    'metric': 'Metric',
    'value': 'Value',
    'std_dev': 'Std. deviation',
    'n_runs': 'Number of runs',
    'round': 'Round',
    'accuracy': 'Test accuracy',
    'dropout_rate': 'Dropout rate',
    'straggler_rate': 'Straggler rate',
}

METHODS: list[str] = ['fedavg', 'fedprox_fixed', 'adaptive_fedprox']
METRICS: list[str] = ['final_test_accuracy', 'cross_client_loss_variance']
