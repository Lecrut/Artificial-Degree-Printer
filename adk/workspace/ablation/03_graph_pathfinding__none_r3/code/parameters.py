"""Hold every research parameter — grid sizes, obstacle densities, weight levels, repetitions, seeds, metric labels, smoke overrides and human-readable table/chart labels — as named constants imported by all other modules."""
from typing import Any, Dict, List

GRID_SIZES: list[int] = [50, 100, 200]
DENSITY_LEVELS: list[float] = [0.1, 0.2, 0.3, 0.4]
WEIGHT_LEVELS: list[float] = [1.0, 1.2, 1.5, 2.0, 3.0, 5.0]
N_REPEATS: int = 10
SEEDS: list[int] = [42, 43, 44, 45, 46, 47, 48, 49, 50, 51]
START_FRACTION: float = 0.1
GOAL_FRACTION: float = 0.9
SMOKE_OVERRIDES: dict[str, Any] = {'GRID_SIZES': [20], 'N_REPEATS': 2, 'SEEDS': [42]}
LABELS: dict[str, str] = {
    'dijkstra': 'Dijkstra',
    'weighted_astar': 'WA*',
    'nodes_expanded': 'Liczba rozwiniętych węzłów',
    'cost_ratio': 'Stosunek kosztów C/C*',
    'path_length': 'Długość ścieżki',
    'success_rate': 'Wskaźnik sukcesu',
    'density': 'Gęstość przeszkód',
    'weight': 'Waga heurystyki',
    'grid_size': 'Rozmiar siatki',
}
RESULTS_FILENAME: str = 'results.csv'
FIGURES_DIR: str = 'figures'
SMOKE_RESULTS_FILENAME: str = 'results_smoke.csv'
