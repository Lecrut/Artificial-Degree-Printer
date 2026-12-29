"""Baseline agent that selects uniformly at random among legal moves, serving as both the training opponent and the evaluation baseline."""
import numpy as np
from tic_tac_toe_env import EMPTY, TicTacToeEnv

def _has_three_in_a_row(state: tuple[int, ...], player: int) -> bool:
    """Returns True if the given player has three in a row on the board."""
    lines: list[tuple[int, int, int]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
    for a, b, c in lines:
        if state[a] == player and state[b] == player and (state[c] == player):
            return True
    return False

def _is_board_terminal(state: tuple[int, ...]) -> bool:
    """Returns True if any player has three in a row or the board is full (no legal actions remain)."""
    return _has_three_in_a_row(state, 1) or _has_three_in_a_row(state, 2) or all((cell != EMPTY for cell in state))

class RandomAgent:
    """An agent that chooses uniformly at random among the legal moves derived from the board state passed to select_action, used as both the training opponent for the Q-Learning agent and the baseline for evaluation."""
    env: TicTacToeEnv
    rng: np.random.Generator

    def __init__(self, env: TicTacToeEnv, rng: np.random.Generator) -> None:
        """Initialises the random agent with a reference to the environment and a numpy random Generator for reproducible action selection."""
        self.env = env
        self.rng = rng

    def select_action(self, state: tuple[int, ...]) -> int:
        """Returns a single integer action chosen uniformly at random from the set of legal actions for the given board state.

        Derives legality solely from the passed-in state. Raises ValueError if no
        legal actions exist (terminal state or full board).
        """
        if _is_board_terminal(state):
            raise ValueError('No legal actions available.')
        legal_actions = [i for i in range(len(state)) if state[i] == EMPTY]
        if not legal_actions:
            raise ValueError('No legal actions available.')
        return int(self.rng.choice(legal_actions))
