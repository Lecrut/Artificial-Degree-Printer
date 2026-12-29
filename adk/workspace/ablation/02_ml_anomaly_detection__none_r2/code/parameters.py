"""Holds every research parameter for the anomaly-detection experiment: data generation settings, anomaly types, detector hyperparameters, experiment repetitions, seeds, factor levels for the anomaly_fraction sweep, smoke overrides and display labels."""

# --- Data generation settings ---
N_CHANNELS: int = 8
BASELINE_LENGTH: int = 200

# --- Experiment repetitions and seeds ---
N_REPETITIONS: int = 10
SEEDS: list[int] = [42, 43, 44, 45, 46, 47, 48, 49, 50, 51]

# --- Factor levels for anomaly_fraction sweep ---
N_ANOMALY_FRACTIONS: int = 3
ANOMALY_FRACTION_LEVELS: list[float] = [0.1, 0.3, 0.5]

# --- Anomaly types ---
ANOMALY_TYPES: list[str] = ['amplitude_shift', 'variance_change', 'signal_dropout']

# --- RSE detector hyperparameters ---
RSE_N_SUBSPACES: int = 20
RSE_SUBSPACE_DIM: int = 3

# --- Shared Z-score threshold ---
ZSCORE_THRESHOLD: float = 3.0

# --- AAG detector hyperparameters ---
AAG_N_CLUSTERS: int = 3
AAG_TC_THRESHOLD: float = 0.5
AAG_MERGE_STOP_PCT: float = 25.0

# --- Smoke overrides for quick iteration ---
SMOKE_OVERRIDES: dict[str, int] = {'N_REPETITIONS': 2, 'BASELINE_LENGTH': 50}

# --- Display labels for thesis and figures ---
LABELS: dict[str, str] = {
    'f1_score': 'F1-score (harmonic mean of precision and recall)',
    'precision': 'Precision (share of flagged anomalies that are true positives)',
    'recall': 'Recall (share of true anomalies correctly detected)',
    'f1_std': 'Standard deviation of F1 across repetitions',
    'rse': 'Random Subspace Ensemble (RSE)',
    'aag': 'Agglomerative Attribute Grouping (AAG)',
    'anomaly_fraction': 'Fraction of channels with injected anomalies',
}

# --- Figure settings ---
FIGURE_DPI: int = 150
FIGURE_FORMAT: str = 'png'
