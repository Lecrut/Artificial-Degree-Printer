"""Stores the research parameters for the tabular Q-Learning Tic-Tac-Toe experiment, including hyperparameters and reward constants."""

ALPHA: float = 0.5
GAMMA: float = 0.9
EPS_START: float = 1.0
EPS_END: float = 0.1
EPS_DECAY: float = 0.995
TRAIN_EPISODES: int = 5000
EVAL_EPISODES: int = 200
NUM_SEEDS: int = 3
MAX_STEPS: int = 9
EPS_THRESHOLD: float = 0.1
WIN_REWARD: float = 1.0
DRAW_REWARD: float = 0.0
LOSS_REWARD: float = -1.0
ZERO_REWARD: float = 0.0
