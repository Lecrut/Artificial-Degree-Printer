"""Central module holding all research parameters (channels, noise levels, anomaly rates, ensemble size, repetitions) and random seeds."""

from typing import List

# --- Data Generation Parameters ---
N_SAMPLES: int = 1000
N_CHANNELS: int = 5
SEQ_LENGTH: int = 100
NOISE_STD: float = 0.1

# --- Anomaly Injection Parameters ---
ANOMALY_RATE: float = 0.05
ANOMALY_AMPLITUDE: float = 5.0

# --- Detector Configuration Parameters ---
SUBSPACE_DIM: int = 3
N_ESTIMATORS: int = 10

# --- Experiment Configuration Parameters ---
N_REPETITIONS: int = 30
RANDOM_SEEDS: List[int] = [42, 123, 456, 789, 101112]
