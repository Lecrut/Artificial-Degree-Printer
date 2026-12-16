"""Implements the tic-tac-toe game environment following the Gymnasium API, with board states encoded as base-3 integers in [0, N_STATES-1], 9 fixed positional actions, single-player turn model (X acts, O auto-responds with uniform-random move selection), terminal detection and zero-sum rewards."""
from typing import Optional
import numpy as np
ACTION_SIZE: int = 9
N_STATES: int = 19683
INVALID_ACTION_REWARD: float = -10.0
WIN_REWARD: float = 1.0
LOSS_REWARD: float = -1.0
DRAW_REWARD: float = 0.0

class TicTacToeEnv:
    """Gymnasium-compatible tic-tac-toe environment where the acting player (agent) is X (encoded as 1) and the auto-responding opponent is O (encoded as 2). Board states are encoded as base-3 integers in the range [0, N_STATES-1] with no gaps."""
    ACTION_SIZE: int = ACTION_SIZE
    n_states: int = N_STATES

    def __init__(self) -> None:
        """Initializes the environment with an empty board and a fresh NumPy RNG for O opponent moves."""
        self._winning_triples: list[tuple[int, int, int]] = []
        for row in range(3):
            self._winning_triples.append((row * 3, row * 3 + 1, row * 3 + 2))
        for col in range(3):
            self._winning_triples.append((col, col + 3, col + 6))
        self._winning_triples.append((0, 4, 8))
        self._winning_triples.append((2, 4, 6))
        self._current_board: list[int] = [0] * 9
        self._rng: np.random.Generator = np.random.default_rng()
        self._terminated: bool = False

    def _encode(self) -> int:
        """Encodes the current board as a base-3 integer."""
        return sum((self._current_board[i] * 3 ** i for i in range(9)))

    def _decode(self, state: int) -> list[int]:
        """Decodes a base-3 integer state into a list of 9 cell values."""
        return [state // 3 ** i % 3 for i in range(9)]

    def _has_winning_line(self, board: list[int], player: int) -> bool:
        """Checks if the given player has a winning line on the board."""
        return any((board[a] == player and board[b] == player and (board[c] == player) for a, b, c in self._winning_triples))

    def reset(self, seed: Optional[int]=None, options: Optional[dict]=None) -> tuple[int, dict]:
        """Resets the environment to an empty board and returns (observation, info)."""
        if seed is not None:
            self._rng = np.random.default_rng(seed)
        self._current_board = [0] * 9
        self._terminated = False
        return (0, {})

    def step(self, action: int) -> tuple[int, float, bool, bool, dict]:
        """Applies an action for X, then auto-places a random O move. Returns (obs, reward, terminated, truncated, info)."""
        if self._terminated:
            return (self._encode(), 0.0, True, False, {})
        if action < 0 or action >= ACTION_SIZE:
            raise ValueError(f'Invalid action: {action}. Must be in [0, {ACTION_SIZE - 1}].')
        if self._current_board[action] != 0:
            current_terminated = self._has_winning_line(self._current_board, 1) or self._has_winning_line(self._current_board, 2) or 0 not in self._current_board
            return (self._encode(), LOSS_REWARD, current_terminated, False, {})
        self._current_board[action] = 1
        if self._has_winning_line(self._current_board, 1):
            self._terminated = True
            return (self._encode(), WIN_REWARD, True, False, {})
        empty_cells = [i for i in range(9) if self._current_board[i] == 0]
        if len(empty_cells) == 0:
            self._terminated = True
            return (self._encode(), DRAW_REWARD, True, False, {})
        chosen_idx = self._rng.integers(len(empty_cells))
        o_cell = empty_cells[chosen_idx]
        self._current_board[o_cell] = 2
        if self._has_winning_line(self._current_board, 2):
            self._terminated = True
            return (self._encode(), LOSS_REWARD, True, False, {})
        if 0 not in self._current_board:
            self._terminated = True
            return (self._encode(), DRAW_REWARD, True, False, {})
        return (self._encode(), 0.0, False, False, {})

    @property
    def action_space_size(self) -> int:
        """Returns the number of discrete positional actions available (9)."""
        return ACTION_SIZE
