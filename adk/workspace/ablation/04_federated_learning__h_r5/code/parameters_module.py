"""Experiment parameters: constants for federated learning simulation including client selection, straggler simulation, and training configuration."""
import os

# --- Client Selection ---
FRACTION_SELECTED: float = 0.5
FULL_SELECTION_THRESHOLD: float = 1.0
MIN_CLIENTS_SELECTED: int = 1

# --- Straggler Simulation ---
STRAGGLER_RATE: float = 0.2
STRAGGLER_RATE_ZERO: float = 0.0
MIN_SURVIVING_CLIENTS: int = 1

# --- Experiment Configuration ---
NUM_CLIENTS: int = 10
NUM_ROUNDS: int = 20
NUM_REPEATS: int = 5
SEED_BASE: int = 42

# --- Data Generation (Dirichlet Non-IID) ---
DIRICHLET_ALPHA: float = 0.5
N_SAMPLES_PER_CLIENT: int = 100
N_FEATURES: int = 4
N_CLASSES: int = 3

# --- Model Training ---
LEARNING_RATE: float = 0.01
EPOCHS_LOCAL: int = 5
REG_LAMBDA_FEDPROX: float = 0.01

# --- Smoke-test overrides (reduced workload for fast CI checks) ---
SMOKE_OVERRIDES: dict[str, object] = {
    "NUM_CLIENTS": 4,
    "NUM_ROUNDS": 3,
    "NUM_REPEATS": 2,
    "N_SAMPLES_PER_CLIENT": 20,
    "EPOCHS_LOCAL": 2,
}

# Apply smoke overrides when the environment variable is set
if os.environ.get("SMOKE_TEST") == "1":
    NUM_CLIENTS = int(SMOKE_OVERRIDES["NUM_CLIENTS"])  # type: ignore[assignment]
    NUM_ROUNDS = int(SMOKE_OVERRIDES["NUM_ROUNDS"])  # type: ignore[assignment]
    NUM_REPEATS = int(SMOKE_OVERRIDES["NUM_REPEATS"])  # type: ignore[assignment]
    N_SAMPLES_PER_CLIENT = int(SMOKE_OVERRIDES["N_SAMPLES_PER_CLIENT"])  # type: ignore[assignment]
    EPOCHS_LOCAL = int(SMOKE_OVERRIDES["EPOCHS_LOCAL"])  # type: ignore[assignment]

# --- Axis and Legend Labels (Polish, for thesis figures) ---
LABELS: dict[str, str] = {
    "round": "Runda",
    "test_accuracy": "Dokładność testowa",
    "accuracy_variance": "Wariancja dokłady",
    "method": "Metoda",
    "client": "Klient",
    "time": "Czas",
    "FedAvg": "FedAvg",
    "FedProx": "FedProx",
    "straggler_rate": "Współczynnik odpadania",
    "fraction_selected": "Frakcja wybranych klientów",
}
