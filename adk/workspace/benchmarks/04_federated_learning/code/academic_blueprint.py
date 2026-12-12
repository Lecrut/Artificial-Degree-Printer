"""Holds every research parameter as a named constant: client count, rounds, repetitions, seeds, Dirichlet alpha values, straggler probabilities, proximal coefficient mu (fixed and adaptive), learning rate, local epochs, batch size, sample sizes, and thresholds."""
from typing import Final, List

N_CLIENTS: Final[int] = 10
ROUNDS: Final[int] = 20
REPETITIONS: Final[int] = 3
SEEDS: Final[List[int]] = [42, 123, 456]
DIRICHLET_ALPHAS: Final[List[float]] = [0.1, 0.5, 1.0]
STRAGGLER_PROBS: Final[List[float]] = [0.0, 0.3, 0.5]
MU_FIXED: Final[float] = 0.01
MU_ADAPTIVE_INITIAL: Final[float] = 0.01
MU_ADAPTIVE_MIN: Final[float] = 0.0
MU_ADAPTIVE_MAX: Final[float] = 1.0
MU_ADAPTIVE_STEP: Final[float] = 0.005
LEARNING_RATE: Final[float] = 0.01
LOCAL_EPOCHS: Final[int] = 5
BATCH_SIZE: Final[int] = 16
N_SAMPLES: Final[int] = 500
N_FEATURES: Final[int] = 10
N_CLASSES: Final[int] = 5
GRADIENT_NORM_THRESHOLD: Final[float] = 1.0
METHOD_ADAPTIVE_FEDPROX: Final[str] = "adaptive_fedprox"
METHOD_FIXED_FEDPROX: Final[str] = "fixed_fedprox"
METHOD_FEDAVG: Final[str] = "fedavg"
