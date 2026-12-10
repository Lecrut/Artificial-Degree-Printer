"""Implements the baseline random agent that selects uniformly among legal moves on the Tic-Tac-Toe board, serving as the comparison opponent and training partner."""
import numpy as np
from game import PLAYER_X, PLAYER_O, EMPTY
BOARD_SIZE: int = 9
PLAYER_MARK: int = PLAYER_X

class RandomAgent:
    """A baseline agent that selects a uniformly random legal action on the Tic-Tac-Toe board, using the same base-3 state encoding as the environment."""
    rng: np.random.Generator

    def __init__(self, rng: np.random.Generator):
        """Initialises the RandomAgent with the given numpy random Generator, which is stored for reproducible action selection. The Generator determines the sequence of random choices; two RandomAgent instances sharing the same Generator state produce the same action sequences."""
        self.rng = rng

    def select_action(self, state: int) -> int:
        """Selects and returns a uniformly random legal action from the board state encoded as a base-3 integer in [0, N_STATES)."""
        legal = [i for i in range(BOARD_SIZE) if state // 3 ** i % 3 == EMPTY]
        chosen = self.rng.choice(legal)
        return int(chosen)
