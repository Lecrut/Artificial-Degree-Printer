"""Implements the tic-tac-toe game environment as a Gymnasium-compatible class with a random-move opponent for training and evaluation."""
from parameters import SEED_BASE
import numpy as np
BOARD_SIZE: int = 3
N_CELLS: int = 9
EMPTY: int = 0
AGENT_MARK: int = 1
OPPONENT_MARK: int = -1
N_ACTIONS: int = 9

class TicTacToeEnv:
    """A Gymnasium-compatible tic-tac-toe environment where the agent plays against an integrated random opponent, with rewards of +1 for agent win, -1 for agent loss, and 0 otherwise."""
    n_actions: int = N_ACTIONS
    agent_mark: int = AGENT_MARK
    opponent_mark: int = OPPONENT_MARK

    def reset(self, seed: int=SEED_BASE, options: dict[str, int]=None) -> tuple[tuple[int, ...], dict[str, bool]]:
        """Resets the environment to the initial empty board state and returns (observation, info). Observation is a tuple[int, ...] of length N_CELLS (9) where each cell is 0 (EMPTY), AGENT_MARK (1), or OPPONENT_MARK (-1), stored in row-major order. The opponent (marked with OPPONENT_MARK) always moves first. Info is a dict with key 'terminal' of type bool, always False after reset. Two calls with the same seed produce the same sequence of subsequent opponent moves. If seed is None, a random seed is drawn from OS entropy and used internally so the resulting sequence is reproducible for that episode."""
        if seed is None:
            import os
            seed = int.from_bytes(os.urandom(4), 'little')
        self._rng = np.random.default_rng(seed)
        self._board = np.zeros(N_CELLS, dtype=np.int8)
        self._terminated = False
        empty_indices = np.arange(N_CELLS)
        opponent_first_cell = int(self._rng.choice(empty_indices))
        self._board[opponent_first_cell] = OPPONENT_MARK
        observation = tuple(self._board.tolist())
        info: dict[str, bool] = {'terminal': False}
        return (observation, info)

    def step(self, action: int) -> tuple[tuple[int, ...], float, bool, bool, dict[str, bool]]:
        """Executes the agent's move (action: int in range(0, N_CELLS)), then the opponent automatically selects a uniformly random empty cell. Returns (observation, reward, terminated, truncated, info). Observation is a tuple[int, ...] of length N_CELLS representing the board after both moves. Reward is a float: +1.0 if the agent wins, -1.0 if the opponent wins, 0.0 otherwise (evaluated after both moves). Terminated is True if the game ended in a win or loss or draw after both moves. Truncated is always False. Info is a dict with key 'terminal' of type bool. Calling step on a terminal environment raises RuntimeError. If the agent's move fills the last empty cell, a draw is detected immediately and the opponent does not move."""
        if self._terminated:
            raise RuntimeError('Cannot step on a terminated environment. Call reset() first.')
        self._board[action] = AGENT_MARK
        if _check_win(self._board, AGENT_MARK):
            self._terminated = True
            observation = tuple(self._board.tolist())
            return (observation, 1.0, True, False, {'terminal': True})
        if not np.any(self._board == EMPTY):
            self._terminated = True
            observation = tuple(self._board.tolist())
            return (observation, 0.0, True, False, {'terminal': True})
        empty_indices = np.where(self._board == EMPTY)[0]
        opponent_cell = int(self._rng.choice(empty_indices))
        self._board[opponent_cell] = OPPONENT_MARK
        if _check_win(self._board, OPPONENT_MARK):
            self._terminated = True
            observation = tuple(self._board.tolist())
            return (observation, -1.0, True, False, {'terminal': True})
        if not np.any(self._board == EMPTY):
            self._terminated = True
            observation = tuple(self._board.tolist())
            return (observation, 0.0, True, False, {'terminal': True})
        observation = tuple(self._board.tolist())
        return (observation, 0.0, False, False, {'terminal': False})

    def get_valid_actions(self, observation: tuple[int, ...]) -> list[int]:
        """Returns a sorted list[int] of cell indices (0 to N_CELLS - 1) that are currently empty (value 0) in the given observation tuple. Returns an empty list if the board is full."""
        return [i for i, cell in enumerate(observation) if cell == EMPTY]

    def render(self) -> str:
        """Returns a string representation of the current board state for debugging. The board is displayed as three rows separated by newlines, with 'X' for AGENT_MARK, 'O' for OPPONENT_MARK, and '.' for EMPTY. Does not modify internal state. Calling render before reset or on a terminal environment still returns the current board layout without error."""
        symbol_map = {EMPTY: '.', AGENT_MARK: 'X', OPPONENT_MARK: 'O'}
        rows = []
        for r in range(3):
            row = ' '.join((symbol_map[int(self._board[r * 3 + c])] for c in range(3)))
            rows.append(row)
        return '\n'.join(rows)

class RandomOpponent:
    """A stateless opponent that selects a uniformly random action from the set of valid (empty) cells, used as a fixed adversary during training and evaluation."""
    _rng: np.random.Generator

    def __init__(self, seed: int=SEED_BASE) -> None:
        """Initializes the opponent with a deterministic RNG seeded by the given integer."""
        self._rng = np.random.default_rng(seed)

    def get_action(self, observation: tuple[int, ...]) -> int:
        """Returns a uniformly random int in [0, N_CELLS - 1] chosen from the indices of empty cells (value 0) in the observation tuple. If the board has no empty cells, raises RuntimeError. Deterministic when the random state is controlled by a prior seed setting."""
        empty_indices = [i for i, cell in enumerate(observation) if cell == EMPTY]
        if not empty_indices:
            raise RuntimeError('No valid actions available: the board is full.')
        return int(self._rng.choice(empty_indices))

def _check_win(board: np.ndarray, mark: int) -> bool:
    """Returns True if the given mark occupies all cells of any row, column, or diagonal."""
    b = board.reshape(3, 3)
    for i in range(3):
        if all((b[i, j] == mark for j in range(3))):
            return True
        if all((b[j, i] == mark for j in range(3))):
            return True
    if b[0, 0] == mark and b[1, 1] == mark and (b[2, 2] == mark):
        return True
    if b[0, 2] == mark and b[1, 1] == mark and (b[2, 0] == mark):
        return True
    return False
