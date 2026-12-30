"""Holds all research parameters for the federated learning experiment: Dirichlet heterogeneity levels, round counts, client counts, learning rates, proximal regularization strength, smoke-run overrides, and figure/table labels."""
N_ROUNDS: int = 30
N_CLIENTS: int = 10
N_REPS: int = 3
SEEDS: list[int] = [42, 123, 7]
N_CLASSES: int = 3
N_SAMPLES: int = 500
N_FEATURES: int = 5
LOCAL_EPOCHS: int = 3
LEARNING_RATE: float = 0.01
PROX_MUT: float = 0.1
DIRICHLET_LEVELS: list[float] = [0.1, 0.5, 1.0]
STRAGGLER_RATE: float = 0.3
SMOKE_OVERRIDES: dict[str, int] = {'N_ROUNDS': 5, 'N_REPS': 1, 'N_SAMPLES': 100}
LABELS: dict[str, str] = {'final_accuracy': 'Final-round test accuracy', 'mean_round_accuracy': 'Mean round test accuracy', 'accuracy_variance': 'Accuracy variance across rounds', 'final_loss': 'Final-round test loss', 'fed_avg': 'FedAvg (baseline)', 'fed_prox': 'FedProx (proximal)', 'dirichlet_alpha': 'Dirichlet concentration (alpha)', 'straggler_rate': 'Straggler dropout rate', 'rounds': 'Communication rounds', 'clients': 'Clients', 'accuracy': 'Accuracy', 'loss': 'Loss'}
INIT_WEIGHT_SCALE: float = 0.02
