"""Central declaration of all experimental parameters: grid sizes, obstacle densities, heuristic weights, number of repetitions, random seeds, and retry limits."""
GRID_SIZES: tuple[int, ...] = (8, 16, 32, 64)
OBSTACLE_DENSITIES: tuple[float, ...] = (0.1, 0.2, 0.3, 0.4)
WEIGHTS: tuple[float, ...] = (1.0, 1.5, 2.0, 3.0)
NUM_SEEDS: int = 5
NUM_REPETITIONS: int = 3
SEEDS: tuple[int, ...] = (42, 43, 44, 45, 46)
REPEATED_SEEDS: tuple[int, ...] = (42, 43, 44)
MAX_PATH_RETRIES: int = 50
