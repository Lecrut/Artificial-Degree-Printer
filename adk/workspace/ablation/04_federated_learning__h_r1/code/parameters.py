"""Hold every research parameter: factor levels, hyperparameter values, smoke overrides, and chart labels used by all other modules."""


NUM_CLIENTS: int = 10
FRACTION_CLIENTS_PER_ROUND: float = 0.5
LOCAL_EPOCHS: int = 3
LOCAL_LEARNING_RATE: float = 0.01
N_SAMPLES: int = 1000
N_FEATURES: int = 10
N_CLASSES: int = 3
N_TEST_SAMPLES: int = 200
DIRICHLET_ALPHA_LEVELS: list[float] = [0.1, 1.0, 10.0]
STRAGGLER_FRACTIONS: list[float] = [0.0, 0.2, 0.5]
MU_FIXED_LEVELS: list[float] = [0.001, 0.01, 0.1, 0.5, 1.0]
ADAPTIVE_MU_MIN: float = 0.001
ADAPTIVE_MU_MAX: float = 1.0
ADAPTIVE_MU_SCALE: float = 1.0
NUM_ROUNDS: int = 50
NUM_REPETITIONS: int = 5
SEEDS: list[int] = [0, 1, 2, 3, 4]
SMOKE_OVERRIDES: dict[str, int | list[int]] = {"NUM_ROUNDS": 5, "NUM_REPETITIONS": 3, "N_SAMPLES": 500, "N_TEST_SAMPLES": 200, "SEEDS": [0, 1, 2, 3, 4]}
LABELS: dict[str, str] = {"test_accuracy": "Test accuracy", "accuracy_std": "Accuracy std dev", "gradient_disagreement": "Gradient disagreement", "fedavg": "FedAvg", "fedprox_fixed": "FedProx (fixed \u03bc)", "adaptive_fedprox": "Adaptive FedProx", "dirichlet_alpha": "Dirichlet \u03b1", "communication_round": "Communication round", "straggler_fraction": "Straggler fraction", "mu": "Proximal parameter \u03bc", "wall_clock_seconds": "Wall-clock time (s)"}
