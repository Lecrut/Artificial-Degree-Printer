"""Definiuje wszystkie stałe badawcze dla eksperymentu detekcji anomalii, zapewniając powtarzalność konfiguracji danych, detektorów i metryk."""

N_CHANNELS: int = 3
SIGNAL_LENGTH: int = 1000
ANOMALY_RATIO: float = 0.05
N_ANOMALIES: int = 50
N_REPEATS: int = 10
N_SEEDS: int = 5
N_ESTIMATORS: int = 100
N_ESTIMATORS_PER_TREE: int = 20
SUBSPACE_RATIO: float = 0.5
Z_THRESHOLD: float = 3.0
F1_THRESHOLD: float = 0.5
ANOMALY_SIGMA_MIN: float = 2.0
ANOMALY_SIGMA_MAX: float = 4.0
NOISE_SIGMA: float = 1.0
DECISION_THRESHOLD: float = 0.5
