"""Implements a uniform random agent that selects actions uniformly at random from the valid moves available in the tic-tac-toe environment, serving as the baseline opponent for Q-Learning evaluation."""
import numpy as np
import numpy.random as _nprand

class RandomAgent:
    """A baseline agent that selects a uniformly random action from the valid moves given the current tic-tac-toe board state, using a deterministic numpy Generator for reproducibility."""

    def __init__(self, rng: _nprand.Generator):
        """Initializes the agent with a numpy Generator for reproducible random action selection. The rng parameter is a numpy.random.Generator instance whose seed controls all randomness in action selection. Two RandomAgent instances constructed with generators seeded identically and queried in the same order will produce the same sequence of actions for the same sequence of states."""
        self._rng = rng

    def select_action(self, state: int) -> int:
        """Returns a uniformly random valid action given the current board state."""
        board = np.zeros(9, dtype=int)
        for i in range(9):
            digit = state // 3 ** i % 3
            if digit > 0:
                board[i] = digit
        valid_actions = np.where(board == 0)[0]
        return int(self._rng.choice(valid_actions))
