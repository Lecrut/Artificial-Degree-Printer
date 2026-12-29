"""Central repository for all research parameters: grid sizes, obstacle densities, WA* weight levels, repetitions, seeds, smoke-test overrides, and human-readable labels for metrics and methods."""

GRID_SIZES: list[int] = [32, 64, 128]
DENSITY_LEVELS: list[float] = [0.1, 0.2, 0.3, 0.4]
WEIGHT_LEVELS: list[float] = [1.0, 1.1, 1.25, 1.5, 2.0]
NUM_REPEATS: int = 10
NUM_SEEDS: int = 10
SEEDS: list[int] = list(range(10))
SMOKE_OVERRIDES: dict[str, int] = {"NUM_REPEATS": 2, "NUM_SEEDS": 2}
LABELS: dict[str, str] = {
    "expansion_ratio": "Stosunek rozszerzonych węzłów (WA*/Dijkstra)",
    "cost_ratio": "Stosunek kosztu ścieżki (WA*/optymalny)",
    "weighted_astar": "Ważony A*",
    "dijkstra": "Algorytm Dijkstry",
    "density": "Gęstość przeszkód",
    "weight": "Waga heurystyki",
    "grid_size": "Rozmiar siatki",
}
