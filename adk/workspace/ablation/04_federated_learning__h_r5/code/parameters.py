"""Central repository of every research constant: client count, communication rounds, repetitions, random seeds, Dirichlet concentration levels, straggler rate, client selection fraction, local training epochs and learning rate, logistic-regression model dimensions, FedProx and adaptive-mu hyperparameters, experimental factor levels, smoke-run overrides, and display labels for figures and tables."""

N_CLIENTS: int = 30
N_ROUNDS: int = 20
N_REPS: int = 10
SEEDS: list[int] = [42, 123, 456, 789, 1024, 2048, 4096, 8192, 16384, 32768]
DIRICHLET_ALPHA_LEVELS: list[float] = [0.1, 0.5, 1.0]
STRAGGLER_RATE: float = 0.2
FRACTION_SELECTED: float = 0.5
LOCAL_EPOCHS: int = 5
LOCAL_LR: float = 0.01
N_CLASSES: int = 3
N_FEATURES: int = 10
N_SAMPLES_PER_CLASS: int = 200
TEST_FRACTION: float = 0.2
MU_FEDPROX_VALUE: float = 0.1
ADAPTIVE_MU_INIT: float = 0.01
ADAPTIVE_MU_GAMMA: float = 1.5
ADAPTIVE_MU_DECAY: float = 0.8
ADAPTIVE_MU_THRESHOLD: float = 0.5
ADAPTIVE_MU_MIN: float = 0.001
ADAPTIVE_MU_MAX: float = 1.0
METHOD_LEVELS: list[str] = ["fedavg", "fedprox_fixed", "adaptive_fedprox"]
SMOKE_OVERRIDES: dict[str, int] = {"N_ROUNDS": 5, "N_REPS": 2, "N_CLIENTS": 5}
LABELS: dict[str, str] = {
    "test_accuracy": "Test accuracy",
    "accuracy_variance": "Inter-repetition variance of test accuracy",
    "fedavg": "FedAvg (mu = 0)",
    "fedprox_fixed": "FedProx (fixed mu)",
    "adaptive_fedprox": "Adaptive FedProx",
    "method": "Method",
    "metric": "Metric",
    "value": "Value",
    "std_dev": "Std deviation",
    "n_runs": "Number of runs",
    "setting": "Setting",
    "alpha": "Dirichlet alpha",
}
SMOKE_N_ROUNDS: int = 5
SMOKE_N_REPS: int = 2
SMOKE_N_CLIENTS: int = 5
SMOKE_SEEDS: list[int] = [42, 123]
