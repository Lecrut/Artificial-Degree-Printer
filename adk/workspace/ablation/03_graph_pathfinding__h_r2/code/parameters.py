"""Hold all research parameters: weight levels, grid sizes, densities, repetitions, seeds, smoke overrides, metric labels, and technical constants used across the experiment."""
import math

WEIGHT_LEVELS: list[float] = [1.0, 1.2, 1.5, 2.0, 3.0, 5.0]
GRID_SIZES: list[int] = [20, 50, 100]
DENSITY_LEVELS: list[float] = [0.1, 0.2, 0.3, 0.4, 0.5]
REPETITIONS: int = 5
SEEDS: list[int] = [42, 123, 256, 789, 1024]
SMOKE_OVERRIDES: dict[str, int] = {'REPETITIONS': 2}
LABELS: dict[str, str] = {
    'expansions': 'Liczba rozszerzonych węzłów',
    'path_cost': 'Koszt znalezionej ścieżki',
    'expansions_ratio': 'Stosunek rozszerzeń WA* do Dijkstry',
    'cost_ratio': 'Stosunek kosztu ścieżki WA* do kosztu optymalnego',
    'weighted_astar': 'Ważony A* (WA*)',
    'dijkstra': 'Algorytm Dijkstry',
    'weight': 'Waga heurystyki',
    'grid_size': 'Rozmiar siatki',
    'density': 'Gęstość przeszkód',
}
CARDINAL_COST: float = 1.0
DIAGONAL_COST: float = math.sqrt(2.0)
FIGURE_DPI: int = 300
FIGURE_FORMAT: str = 'png'
NO_SOLUTION_SENTINEL: float = -1.0
