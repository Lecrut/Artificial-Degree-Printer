"""Experiment settings and research parameters for the anomaly detection project."""
from typing import Final

# --- Dataset generation parameters ---
ANOMALY_AMPLITUDE_LOW: Final[float] = 2.0
ANOMALY_AMPLITUDE_HIGH: Final[float] = 5.0
MIN_ANOMALY_DURATION: Final[int] = 5
ANOMALY_PLACEMENT_RETRY_FACTOR: Final[int] = 20

# --- Experiment settings ---
RANDOM_SEED: Final[int] = 42
N_REPEATS: Final[int] = 10

# --- Signal parameters ---
N_CHANNELS: Final[int] = 4
N_SAMPLES: Final[int] = 256
N_ANOMALIES: Final[int] = 5
ANOMALY_TYPES: Final[tuple[str, ...]] = ('spike', 'drop', 'flatline', 'amplitude_shift')
NOISE_LEVEL: Final[float] = 0.3
FREQ_RANGE: Final[tuple[float, float]] = (0.5, 3.0)
