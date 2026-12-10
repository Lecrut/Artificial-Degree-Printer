"""Central parameters for the robust anomaly detection experiment."""

# ── Signal geometry ──────────────────────────────────────────────────────────
N_CHANNELS: int = 8
SIGNAL_LENGTH: int = 1000

# ── Anomaly model ────────────────────────────────────────────────────────────
ANOMALY_TYPES: list[str] = ['spike', 'drift', 'dropout']
ANOMALY_RATES: dict[str, float] = {'spike': 0.15, 'drift': 0.1, 'dropout': 0.05}
CONTAMINATION_RATE: float = 0.1
MIN_ANOMALY_DURATION: int = 10
MAX_ANOMALY_DURATION: int = 50
SPIKE_MIN_MAG: float = 3.0
SPIKE_MAX_MAG: float = 6.0
SPIKE_ADJ_AMPLITUDE: float = 0.3
DRIFT_MIN_SLOPE: float = 0.05
DRIFT_MAX_SLOPE: float = 0.15
DRIFT_ADJ_AMPLITUDE: float = 0.2

# ── Signal generation ────────────────────────────────────────────────────────
NOISE_STD: float = 0.05
ARTIFACT_PROPORTION: float = 0.01

# ── Random subspace ensemble detector ────────────────────────────────────────
N_ESTIMATORS: int = 50
SUBSPACE_FRACTION: float = 0.5

# ── Experiment protocol ──────────────────────────────────────────────────────
N_REPETITIONS: int = 20
SEEDS: list[int] = list(range(20))

# ── Baseline z-score detector ────────────────────────────────────────────────
ZSCORE_THRESHOLD: float = 3.0
ROLLING_WINDOW: int = 100

# ── Relational coherence detector ────────────────────────────────────────────
MAD_SCALE_FACTOR: float = 1.4826
RANK_CALIBRATION_BINS: int = 10
RELATIONAL_WEIGHT_FLOOR: float = 0.01
COHERENCE_POWER: float = 2.0
COHERENCE_WEIGHT_FLOOR: float = 0.05
CALIBRATED_THRESHOLD: float = 3.0

# ── Evaluation ───────────────────────────────────────────────────────────────
WINDOW_SIZE: int = 50
