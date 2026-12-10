"""Declares all research parameters for the Q-Learning tic-tac-toe experiment: learning hyper-parameters, training and evaluation budgets, repetition seeds, convergence window, and the seed stride constant for reproducible episode seeding."""
ALPHA: float = 0.1
GAMMA: float = 0.95
EPSILON_START: float = 1.0
EPSILON_END: float = 0.01
EPSILON_DECAY_RATE: float = 0.005
TRAIN_EPISODES: int = 500
EVAL_EPISODES: int = 100
N_REPEATS: int = 5
SEEDS: list[int] = [0, 1, 2, 3, 4]
CONVERGENCE_WINDOW: int = 50
N_STATES: int = 5478
SEED_STRIDE: int = 100
