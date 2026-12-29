"""Holds every research parameter as a named constant: client count, Dirichlet alpha levels, straggler fractions, training rounds, repetitions, seeds, FedProx mu values, learning rate, local epochs, batch size, total samples, train fraction, smoke override workload constants, smoke factor levels, smoke override mapping, and display labels for the federated learning optimization experiment."""

N_FEATURES: int = 10
N_CLASSES: int = 3
N_CLIENTS: int = 10
N_ROUNDS: int = 50
N_SEEDS: int = 5
LOCAL_EPOCHS: int = 1
LEARNING_RATE: float = 0.01
BATCH_SIZE: int = 32
TOTAL_SAMPLES: int = 1000
TRAIN_FRACTION: float = 0.8
MU_VALUE: float = 0.1
MU_LEVELS: list[float] = [0.0, 0.01, 0.1, 0.5, 1.0]
ALPHA_LEVELS: list[float] = [0.1, 0.5, 1.0, 10.0]
STRAGGLER_FRACTION: float = 0.2
STRAGGLER_LEVELS: list[float] = [0.0, 0.2, 0.5]
SMOKE_ALPHA_LEVELS: list[float] = [0.1, 0.5, 10.0]
SMOKE_MU_LEVELS: list[float] = [0.0, 0.1, 1.0]
SMOKE_STRAGGLER_LEVELS: list[float] = [0.0, 0.2, 0.5]
SMOKE_TOTAL_SAMPLES: int = 200
SMOKE_N_SEEDS: int = 2
SMOKE_OVERRIDES: dict[str, int] = {'TOTAL_SAMPLES': SMOKE_TOTAL_SAMPLES, 'N_SEEDS': SMOKE_N_SEEDS}
LABELS: dict[str, str] = {'test_accuracy': 'Test accuracy', 'convergence_variance': 'Convergence variance (std of round accuracy)', 'fedprox': 'FedProx', 'fedavg': 'FedAvg', 'mu': 'Proximal regularization (mu)', 'alpha': 'Dirichlet concentration (alpha)', 'straggler_fraction': 'Straggler fraction'}
