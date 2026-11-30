"""Definiuje parametry badawcze, rozmiary danych, parametry detektorów oraz powtórzenia eksperymentu."""
NUM_CHANNELS: int = 5
NUM_SAMPLES: int = 500
ANOMALY_RATES: list = [0.01, 0.05, 0.1]
ANOMALY_MAGNITUDES: list = [2.0, 5.0]
ANOMALY_DURATION: int = 3
NUM_REPEATS: int = 5
SEEDS: list = [0, 1, 2, 3, 4]
NOISE_STD: float = 1.0
SUBSPACE_DIM: int = 2
NUM_SUBSPACES: int = 10
Z_THRESHOLD: float = 3.0
ISOLATION_FOREST_PARAMS: dict = {'n_estimators': 100, 'contamination': 0.05, 'max_samples': 256}
ENSEMBLE_THRESHOLD: float = 0.5
