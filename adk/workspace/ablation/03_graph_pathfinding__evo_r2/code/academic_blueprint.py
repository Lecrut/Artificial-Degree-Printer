"""Hold all research parameters for the weighted octile A* pathfinding experiment: factor levels for grid size, obstacle density and weight W, repetition and seed counts, display labels for metrics and methods, smoke-run overrides, the results file path, figure DPI, and the suboptimality threshold for cost ratio plots."""
from pathlib import Path
GRID_SIZE_LEVELS: list[int] = [5, 10, 20, 40]
DENSITY_LEVELS: list[float] = [0.0, 0.1, 0.2, 0.3]
WEIGHT_LEVELS: list[float] = [1.0, 1.2, 1.5, 2.0]
N_SEEDS: int = 5
N_REPEATS: int = 5
SMOKE_OVERRIDES: dict[str, object] = {'N_REPEATS': 1, 'N_SEEDS': 1}
LABELS: dict[str, str] = {'grid_size': 'Rozmiar siatki', 'density': 'Gęstość przeszkód', 'weight': 'Współczynnik ważenia W', 'expansion_ratio': 'Stunek liczby rozwijanych węzłów do Dijkstry', 'path_cost_ratio': 'Stunek kosztu ścieżki do optymalnego (C/C*)', 'dijkstra': 'Algorytm Dijkstry', 'weighted_astar': 'Ważony algorytm A*', 'n_repeats': 'Liczba powtórzeń', 'n_seeds': 'Liczba ziaren losowości'}
RESULTS_PATH: Path = Path('results.csv')
FIGURE_DPI: int = 150
SUBOPTIMALITY_THRESHOLD: float = 1.05
