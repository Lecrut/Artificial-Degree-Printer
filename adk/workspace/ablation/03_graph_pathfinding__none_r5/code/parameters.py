"""Central repository of all research parameters for the grid pathfinding experiment: factor levels, repetitions, seeds, cost constants, labels, and smoke overrides."""

OCTILE_SQRT2: float = 1.4142135623730951
DIAGONAL_COST: float = 1.4142135623730951
GRID_SIZES: list[int] = [30, 60, 100]
DENSITY_LEVELS: list[float] = [0.1, 0.25, 0.4]
WEIGHT_LEVELS: list[float] = [0.5, 1.0, 1.25, 1.5, 2.0, 3.0, 5.0]
N_REPEATS: int = 5
SEEDS: list[int] = [42, 123, 456, 789, 1024]
SMOKE_OVERRIDES: dict[str, int] = {"N_REPEATS": 2}
LABELS: dict[str, str] = {
    "expansion_ratio": "Stosunek liczby rozwiniętych węzłów (WA*/Dijkstra)",
    "cost_ratio": "Stosunek kosztu ścieżki (WA*/Dijkstra)",
    "optimality_rate": "Odsetek optymalnych rozwiązań",
    "mean_expansions": "Średnia liczba rozwiniętych węzłów",
    "weighted_astar": "Ważony algorytm A*",
    "dijkstra": "Algorytm Dijkstry",
    "weight": "Waga heurystyki (w)",
    "density": "Gęstość przeszkód",
    "grid_size": "Rozmiar siatki (N×N)",
}
OPTIMALITY_TOLERANCE: float = 0.05
