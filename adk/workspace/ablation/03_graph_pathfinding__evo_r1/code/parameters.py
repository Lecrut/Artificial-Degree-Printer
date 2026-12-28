"""Hold all research parameters: grid sizes, obstacle densities, WA* weight levels, repetitions, seeds, smoke overrides, metrics list, and display labels for figures and tables."""
GRID_SIZE_LEVELS: list[int] = [32, 64, 128]
DENSITY_LEVELS: list[float] = [0.1, 0.3, 0.5]
WEIGHT_LEVELS: list[float] = [1.0, 1.2, 1.5, 2.0, 3.0, 5.0, 10.0]
N_REPEATS: int = 5
SEEDS: list[int] = [42, 123, 456, 789, 1024]
SMOKE_OVERRIDES: dict[str, object] = {'N_REPEATS': 2, 'SEEDS': [42]}
METRICS: list[str] = ['expansion_ratio', 'cost_ratio']
LABELS: dict[str, str] = {'expansion_ratio': 'Node expansion ratio (WA* / Dijkstra)', 'cost_ratio': 'Path cost ratio (WA* / Dijkstra)', 'weighted_astar': 'Weighted A*', 'dijkstra': 'Dijkstra', 'grid_size': 'Grid size', 'density': 'Obstacle density', 'weight': 'WA* weight'}
