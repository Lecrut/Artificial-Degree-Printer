"""Central repository of all research parameters, experiment conditions, factor levels, and smoke-test overrides used across the project."""

# --- Data generation parameters ------------------------------------------------
N_CHANNELS: int = 8
N_TIME_STEPS: int = 200
N_NORMAL_SAMPLES: int = 300

# --- Experiment factor levels ---------------------------------------------------
ANOMALY_RATIO_LEVELS: list[float] = [0.01, 0.05, 0.1, 0.15, 0.2]
ANOMALY_TYPE_LEVELS: list[str] = ['point', 'drift', 'correlation']

# --- Reproducibility and repetition ---------------------------------------------
RANDOM_SEEDS: list[int] = [42, 123, 456, 789, 1024, 2048, 3072, 4096, 5120, 6144]
N_REPETITIONS: int = 10

# --- Random Subspace Ensemble (RSS) parameters ----------------------------------
N_SUBSPACES: int = 100
SUBSPACE_FRACTION: float = 0.5

# --- Isolation Forest parameters ------------------------------------------------
IF_ESTIMATORS: int = 100
IF_CONTAMINATION: float = 0.1

# --- CraftIIF (robust variant) contamination parameter ---------------------------
CRAFTIIF_CONTAMINATION: float = 0.1

# --- Baseline Z-Score detector parameters ----------------------------------------
ZSCORE_THRESHOLD: float = 3.0
ZSCORE_WINDOW: int = 50

# --- Smoke-test overrides --------------------------------------------------------
SMOKE_N_CHANNELS: int = 4
SMOKE_N_TIME_STEPS: int = 50
SMOKE_N_NORMAL_SAMPLES: int = 60
SMOKE_ANOMALY_RATIO_LEVELS: list[float] = [0.01, 0.1, 0.2]
SMOKE_ANOMALY_TYPE_LEVELS: list[str] = ['point', 'drift', 'correlation']
SMOKE_RANDOM_SEEDS: list[int] = [42]
SMOKE_N_REPETITIONS: int = 2
SMOKE_N_SUBSPACES: int = 10
SMOKE_IF_ESTIMATORS: int = 10
SMOKE_IF_CONTAMINATION: float = 0.2
SMOKE_CRAFTIIF_CONTAMINATION: float = 0.1
SMOKE_ZSCORE_WINDOW: int = 20

SMOKE_OVERRIDES: dict[str, int | float] = {
    'N_CHANNELS': SMOKE_N_CHANNELS,
    'N_TIME_STEPS': SMOKE_N_TIME_STEPS,
    'N_NORMAL_SAMPLES': SMOKE_N_NORMAL_SAMPLES,
    'ANOMALY_RATIO_LEVELS': SMOKE_ANOMALY_RATIO_LEVELS,
    'ANOMALY_TYPE_LEVELS': SMOKE_ANOMALY_TYPE_LEVELS,
    'RANDOM_SEEDS': SMOKE_RANDOM_SEEDS,
    'N_REPETITIONS': SMOKE_N_REPETITIONS,
    'N_SUBSPACES': SMOKE_N_SUBSPACES,
    'SUBSPACE_FRACTION': SUBSPACE_FRACTION,
    'IF_ESTIMATORS': SMOKE_IF_ESTIMATORS,
    'IF_CONTAMINATION': SMOKE_IF_CONTAMINATION,
    'CRAFTIIF_CONTAMINATION': SMOKE_CRAFTIIF_CONTAMINATION,
    'ZSCORE_WINDOW': SMOKE_ZSCORE_WINDOW,
}
