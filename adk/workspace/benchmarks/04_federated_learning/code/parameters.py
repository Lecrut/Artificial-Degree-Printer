"""Holds every research parameter as a named constant for the federated learning experiment."""

# ── Federated topology ──────────────────────────────────────────────
N_CLIENTS: int = 10
N_ROUNDS: int = 30
N_REPETITIONS: int = 3
SEEDS: tuple[int, ...] = (42, 43, 44)

# ── Synthetic data generation ───────────────────────────────────────
N_SAMPLES: int = 1000
N_FEATURES: int = 5
N_CLASSES: int = 3

# ── Non-IID partitioning (Dirichlet) ────────────────────────────────
DIRICHLET_ALPHAS: tuple[float, ...] = (0.1, 0.5, 1.0)

# ── Straggler simulation ────────────────────────────────────────────
STRAGGLER_RATES: tuple[float, ...] = (0.0, 0.25, 0.5)

# ── Optimiser hyperparameters ───────────────────────────────────────
LEARNING_RATE: float = 0.01
LOCAL_EPOCHS: int = 5

# ── FedProx proximal term ───────────────────────────────────────────
MU_VALUES: tuple[float, ...] = (0.01, 0.1)
MU_ADAPTIVE: bool = True
MU_ADAPTIVE_BETA: float = 0.05

# ── Evaluation ──────────────────────────────────────────────────────
TARGET_ACCURACY: float = 0.85
TEST_FRACTION: float = 0.2
