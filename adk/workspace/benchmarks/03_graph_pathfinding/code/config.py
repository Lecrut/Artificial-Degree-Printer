"""Central repository of all research parameters including grid sizes, obstacle densities, epsilon weight values, repetition counts, random seeds, success threshold, and result filenames used across the experiment."""

SEED: int = 42
GRID_SIZE: int = 32
GRID_SIZES: tuple[int, ...] = (16, 32, 64)
OBSTACLE_DENSITY: float = 0.2
EPSILON_VALUES: tuple[float, ...] = (1.0, 1.2, 1.5, 2.0, 3.0)
NUM_REPETITIONS: int = 5
NUM_SEEDS: int = 3
RESULTS_FILE: str = "results.csv"
SUCCESS_THRESHOLD: float = 1.1
