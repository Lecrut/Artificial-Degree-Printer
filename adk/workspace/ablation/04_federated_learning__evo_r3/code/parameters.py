"""Define all research parameters for the federated learning experiment: Dirichlet heterogeneity levels, straggler fractions, training hyperparameters, round counts, repetitions, seeds, proximal regularization constants, smoke overrides, and display labels."""
from typing import Optional
NUM_CLIENTS: int = 10
NUM_CLASSES: int = 3
N_FEATURES: int = 10
SAMPLES_PER_CLASS: int = 100
TEST_FRACTION: float = 0.2
DIRICHLET_LEVELS: list[float] = [0.1, 0.5, 1.0]
STRAGGLER_FRACTIONS: list[float] = [0.0, 0.2, 0.4]
MU_LEVELS: list[float] = [0.001, 0.01, 0.1]
NUM_ROUNDS: int = 30
NUM_REPS: int = 5
SEEDS: list[int] = [42, 123, 456, 789, 1024]
LEARNING_RATE: float = 0.01
LOCAL_EPOCHS: int = 5
LOCAL_BATCH_SIZE: int = 20
DRIFT_THRESHOLD: float = 0.05
MU_ADJUSTMENT_FACTOR: float = 0.1
MU_MAX: float = 1.0
CONVERGENCE_THRESHOLD: float = 0.75
FIGURE_DPI: int = 300
SMOKE_OVERRIDES: dict[str, int] = {'NUM_ROUNDS': 5, 'NUM_REPS': 1, 'SAMPLES_PER_CLASS': 20, 'NUM_CLIENTS': 4}
LABELS: dict[str, str] = {'final_accuracy': 'Dokładność końcowa', 'final_loss': 'Strata końcowa', 'accuracy_std': 'Odchylenie standardowe dokładności', 'convergence_round': 'Runda zbieżności', 'fedavg': 'FedAvg', 'adaptive_fedprox': 'Adaptacyjny FedProx', 'dirichlet_alpha': 'Poziom niejednorodności (Dirichlet)', 'straggler_fraction': 'Frakcja odpadających klientów', 'mu': 'Współczynnik regularyzacji proksymalnej (mu)'}
METRICS: list[str] = ['final_accuracy', 'final_loss', 'accuracy_std', 'convergence_round']

def get_param(name: str, smoke: bool = False) -> Optional[int]:
    """Look up a workload constant by its name string, optionally applying smoke overrides.

    When smoke is True and the name appears in SMOKE_OVERRIDES, return the
    smaller smoke value. Otherwise return the module-level constant with that
    name read via the global namespace. Return None if the name does not
    correspond to any known module-level name.
    """
    if smoke and name in SMOKE_OVERRIDES:
        return SMOKE_OVERRIDES[name]
    return globals().get(name, None)
