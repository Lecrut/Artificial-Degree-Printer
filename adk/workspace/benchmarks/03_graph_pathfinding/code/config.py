"""Central module holding all research parameters for the weighted A* vs Dijkstra pathfinding experiment, including grid sizes, obstacle densities, weight sweep values, seed lists, repetition counts, and rationale strings for traceability."""

SEED: int = 42
GRID_SIZE: int = 100
OBSTACLE_DENSITY: float = 0.2
GRID_SIZES: list[int] = [50, 100, 150, 200]
OBSTACLE_DENSITIES: list[float] = [0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4]
WEIGHT_VALUES: list[float] = [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.2, 2.4, 2.6, 2.8, 3.0, 3.5, 4.0, 4.5, 5.0]
SEEDS_PER_PROFILE: int = 5
NUM_REPETITIONS: int = 3
DEFAULT_GRID_SIZE: int = 100
DEFAULT_OBSTACLE_DENSITY: float = 0.2
START_PROBABILITY: float = 0.05
PATH_COST_SUBOPTIMALITY_THRESHOLD: float = 1.05
PARAMETER_JUSTIFICATION: dict[str, str] = {
    "GRID_SIZE": "Default single grid dimension of 100 carried over from the existing codebase; used as a fallback when no sweep is active.",
    "OBSTACLE_DENSITY": "Default obstacle density of 0.20 carried over from the existing codebase; a moderate density producing non-trivial paths without making the grid nearly impassable.",
    "GRID_SIZES": "Range 50-200 covers small-to-medium grids used in robotics path planning benchmarks; larger grids would exceed the 180s experiment time budget when combined with full parameter sweep.",
    "OBSTACLE_DENSITIES": "10-40% spans sparse to moderately dense obstacle layouts; densities above 40% frequently make start-goal pairs unreachable, which would confound node-expansion metrics with connectivity failures.",
    "WEIGHT_VALUES": "20 values from 1.0 to 5.0 in a dense sweep near 1.0 (step 0.1) and coarser above (step 0.5) to resolve the inflection point epsilon* where suboptimality growth overtakes expansion reduction.",
    "SEEDS_PER_PROFILE": "5 independent seeds per configuration provide enough samples for the paired Wilcoxon signed-rank test while keeping total experiment combinations tractable.",
    "NUM_REPETITIONS": "3 repetitions (different start/goal placements per seed) stabilise mean estimates without excessive runtime.",
    "DEFAULT_GRID_SIZE": "100x100 is a representative middle-ground grid size for illustrating single-run behaviour and debugging.",
    "DEFAULT_OBSTACLE_DENSITY": "0.20 is a moderate density that produces non-trivial paths without making the grid nearly impassable.",
    "START_PROBABILITY": "5% chance that any free cell is chosen as start (and likewise goal) keeps placements varied across repetitions while biasing toward non-edge cells.",
    "PATH_COST_SUBOPTIMALITY_THRESHOLD": "1.05 (5% suboptimality) is the acceptance criterion from the thesis statement: WA* must keep path cost within 5% of optimal for the weight to be considered practically useful.",
    "SEED": "Global base seed (42) for reproducible random-number generation across the experiment.",
}
