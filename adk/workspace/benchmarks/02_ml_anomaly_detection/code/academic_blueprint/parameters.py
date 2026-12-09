"""Central module holding all research parameters for the anomaly detection experiment: sizes, seeds, repetitions, and detection thresholds."""
N_CHANNELS: int = 12
N_TIMESTEPS: int = 1000
N_ANOMALIES: int = 20
N_REPETITIONS: int = 3
SEEDS: list = [0, 1, 2]
SUBSPACE_SIZE: int = 6
N_ENSEMBLE_MEMBERS: int = 5
Z_THRESHOLD: float = 3.0
ENVELOPE_WINDOW: int = 60
