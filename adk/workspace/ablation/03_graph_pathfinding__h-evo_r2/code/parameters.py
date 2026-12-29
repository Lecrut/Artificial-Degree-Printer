"""Hold every research parameter for the weighted Octile A* vs. Dijkstra experiment: factor levels, repetitions, seeds, smoke overrides, and human-readable labels."""

GRID_SIZES_LEVELS: list[int] = [50, 100, 200]
DENSITY_LEVELS: list[float] = [0.1, 0.3, 0.5]
WEIGHT_LEVELS: list[float] = [1.0, 1.5, 2.0, 5.0]
NUM_REPETITIONS: int = 10
SEED_BASE: int = 42
SEED_MULTIPLIER: int = 100
COST_RATIO_TOL: float = 1e-09
SMOKE_OVERRIDES: dict[str, int] = {'NUM_REPETITIONS': 2, 'SEED_BASE': 42}
LABELS: dict[str, str] = {'expansion_count': 'Liczba rozwiniętych węzłów', 'cost_ratio': 'Stunek kosztu ścieżki do optymalnej', 'optimal_found': 'Odsetek znalezienia ścieżki optymalnej', 'path_length': 'Długość znalezionej ścieżki', 'weighted_astar': 'Ważony A* (oktylowa heurystyka)', 'dijkstra': 'Algorytm Dijkstry', 'grid_size': 'Rozmiar siatki', 'density': 'Gęstość przeszkód', 'weight': 'Waga heurystyki W'}
