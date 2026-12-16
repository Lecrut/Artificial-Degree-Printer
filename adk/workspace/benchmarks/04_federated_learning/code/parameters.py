"""Centralize all experiment settings, swept factor levels, smoke overrides, algorithm parameters and technical constants for the federated learning study."""

# --- Federation topology ---
N_CLIENTS: int = 10
FRACTION_PARTICIPATION: float = 0.5

# --- Training schedule ---
ROUNDS: int = 50
LOCAL_EPOCHS: int = 1
LEARNING_RATE: float = 0.01
BATCH_SIZE: int = 32

# --- Data heterogeneity (Dirichlet non-IID partitioning) ---
DIRICHLET_ALPHAS: list[float] = [0.1, 0.5, 1.0]
N_CLASSES: int = 3
N_FEATURES: int = 20
N_SAMPLES_PER_CLIENT: int = 100

# --- Straggler simulation ---
STRAGGLER_RATES: list[float] = [0.0, 0.3]

# --- Adaptive FedProx ---
DRIFT_THRESHOLD: float = 0.5
MU_ADAPT_RATE: float = 0.1
MAX_MU: float = 10.0

# --- Swept factor levels ---
MU_LEVELS: list[float] = [0.0, 0.01, 0.1, 0.5, 1.0, 5.0, 10.0]

# --- Reproducibility ---
SEEDS: int = 5

# --- Smoke-test overrides (reduced workload for quick validation) ---
SMOKE_ROUNDS: int = 5
SMOKE_SEEDS: int = 1

# --- Technical constants (not research parameters) ---
FIGURE_DPI: int = 150
FIGURE_FIGSIZE: tuple[int, int] = (10, 6)
TOLERANCE: float = 1e-06

# --- Smoke override dictionary ---
SMOKE_OVERRIDES: dict[str, int] = {"ROUNDS": 5, "SEEDS": 1, "N_SAMPLES_PER_CLIENT": 20}
