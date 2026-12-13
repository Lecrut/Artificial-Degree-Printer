"""Holds every research parameter as a named constant for the anomaly-detection experiment and thesis."""

# --- Dataset generation ---
N_CHANNELS: int = 8
N_SIGNAL_LENGTH: int = 500
N_SIGNALS_PER_DATASET: int = 5
N_DATASETS: int = 3
N_REPETITIONS: int = 5
RANDOM_SEEDS: tuple[int, ...] = (101, 102, 103, 104, 105)
ANOMALY_PROPORTION: float = 0.1
ANOMALY_TYPES: tuple[str, ...] = ('point', 'contextual', 'collective')

# --- Ensemble configuration ---
N_SUBSPACES_STATIC: int = 100
N_SUBSPACES_ADAPTIVE: int = 100

# --- Correlation filter ---
CORRELATION_THRESHOLD: float = 0.5

# --- Z-score detector thresholds ---
Z_SCORE_THRESHOLD_STATIC: float = 2.5
Z_SCORE_THRESHOLD_ADAPTIVE: float = 2.5

# --- Voting strategy ---
VOTE_STRATEGY: str = 'majority'

# --- Subspace fraction levels (low / mid / high) ---
SUBSPACE_FRACTION_LOW: float = 0.25
SUBSPACE_FRACTION_MID: float = 0.5
SUBSPACE_FRACTION_HIGH: float = 0.75

# --- Subspace fraction adaptive boundary ---
SUBSPACE_FRACTION_BOUND: float = 0.1

# --- Contextual anomaly contour ---
CONTOUR_WIDTH: float = 0.15

# --- Signal generation noise and drift ---
NOISE_STD_FLOOR: float = 0.05
NOISE_STD_FRACTION: float = 0.1
BASELINE_DRIFT_RATE: float = 0.001

# --- Anomaly magnitude and length ranges ---
POINT_ANOMALY_MAGNITUDE_RANGE: tuple[float, float] = (2.0, 5.0)
COLLECTIVE_ANOMALY_MAGNITUDE_RANGE: tuple[float, float] = (1.5, 4.0)
COLLECTIVE_ANOMALY_LENGTH_RANGE: tuple[int, int] = (10, 30)
CONTEXTUAL_ANOMALY_SCALE_RANGE: tuple[float, float] = (1.5, 3.5)
CONTEXTUAL_ANOMALY_LENGTH_RANGE: tuple[int, int] = (5, 20)

# --- Figure output ---
FIGURE_DPI: int = 150
FIGURE_FORMAT: str = 'png'
