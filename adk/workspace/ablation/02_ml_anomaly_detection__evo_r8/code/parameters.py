"""Centralny moduł parametrów badawczych: wszystkie stałe konfiguracyjne eksperymentu, poziomy czynników, nadpisania dla testu dymnego i etykiety wykresów."""

N_CHANNELS: int = 5
T_NORMAL: int = 500
N_ANOMALY_TYPES: int = 3
ANOMALY_LENGTH_MIN: int = 5
ANOMALY_LENGTH_MAX: int = 50
ANOMALY_RATIO: float = 0.1
N_SUBSPACES_LEVELS: list[int] = [5, 10, 20]
SUBSPACE_FRACTION_LEVELS: list[float] = [0.3, 0.5, 0.8]
N_REPETITIONS_LEVELS: list[int] = [3, 5, 10]
RANDOM_SEEDS: list[int] = [42, 43, 44, 45, 46]
N_RANDOM_NETS: int = 5
N_ITREES: int = 100
SUBSAMPLE_SIZE: int = 256
DEVIATION_WEIGHT: float = 0.3
ZSCORE_THRESHOLD: float = 3.0
SMOKE_OVERRIDES: dict = {'T_NORMAL': 100, 'N_RANDOM_NETS': 2, 'N_ITREES': 25, 'SUBSAMPLE_SIZE': 64}
LABELS: dict = {'precision': 'Precyzja', 'recall': 'Czułość', 'f1_score': 'F1-score', 'f1_std': 'Odchylenie standardowe F1', 'dif': 'Deep Isolation Forest', 'random_subspace': 'Komitet losowych podprzestrzeni', 'n_subspaces': 'Liczba podprzestrzeni', 'subspace_fraction': 'Frakcja kanałów', 'n_repetitions': 'Liczba powtórzeń'}
ANOMALY_AMPLITUDE_SCALES: dict = {0: 1.0, 1: 0.5, 2: 1.0}
MAX_ANOMALY_ATTEMPTS: int = 200
CHANNEL_SPECS: list = [(8.0, 4.5, 2.0, 1.5, 6.0, 0.5), (12.0, 3.0, 1.5, 8.0, 2.0, 1.0), (3.5, 6.0, 4.0, 1.0, 3.0, 2.0), (2.0, 5.0, 3.0, 7.0, 1.0, 1.5), (6.0, 8.0, 5.0, 2.0, 4.0, 0.8)]
CONTEXT_ANOMALY_PARAM_RANGE: dict = {'freq_factor': (1.5, 4.0), 'amp_factor': (1.5, 3.0), 'phase_offset_scale': (1.0, 3.0)}
SPIKE_AMPLITUDE_RANGE: tuple = (4.0, 10.0)
GLOBAL_SHIFT_RANGE: tuple = (3.0, 6.0)
