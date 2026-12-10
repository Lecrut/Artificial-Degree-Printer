"""Implements the Tic-Tac-Toe game as a Gymnasium-compatible environment with a 3x3 board, discrete state-action encoding, step logic returning the full 5-tuple, terminal detection and reward calculation."""
import gymnasium as gym
from gymnasium import spaces
import numpy as np
EMPTY: int = 0
PLAYER_X: int = 1
PLAYER_O: int = 2
N_STATES: int = 5478
N_ACTIONS: int = 9
WIN_REWARD: float = 1.0
LOSE_REWARD: float = -1.0
DRAW_REWARD: float = 0.0
STEP_PENALTY: float = 0.0
ALL_WINNING_LINES: tuple[tuple[int, ...], ...] = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))

class TicTacToeEnv(gym.Env):
    """A Gymnasium-compatible 3x3 Tic-Tac-Toe environment where a single agent (PLAYER_X) acts against an implicit random opponent (PLAYER_O)."""
    N_STATES: int = 5478
    N_ACTIONS: int = 9

    def __init__(self, render_mode: str | None=None):
        """Initialises the TicTacToeEnv with observation and action spaces."""
        self.render_mode: str | None = render_mode
        super().__init__()
        self.observation_space: spaces.Discrete = spaces.Discrete(N_STATES)
        self.action_space: spaces.Discrete = spaces.Discrete(N_ACTIONS)
        self.board: np.ndarray = np.zeros(9, dtype=int)
        self.rng: np.random.Generator = np.random.default_rng()
        self._terminated: bool = False

    def reset(self, seed: int | None=None, options: dict | None=None) -> tuple[int, dict]:
        """Resets the board to all EMPTY cells and returns (state, info)."""
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        self.board = np.zeros(9, dtype=int)
        self._terminated = False
        actual_seed = int(seed) if seed is not None else None
        return (self._board_to_state(), {'seed': actual_seed})

    def step(self, action: int) -> tuple[int, float, bool, bool, dict]:
        """Applies the agent's action (PLAYER_X), then a random opponent move (PLAYER_O), returning the full 5-tuple."""
        if self._terminated:
            raise RuntimeError('Cannot step: episode is already terminal.')
        if not 0 <= action < N_ACTIONS:
            raise ValueError(f'Action {action} is out of range [0, {N_ACTIONS}).')
        info: dict = {}
        chosen_action: int = action
        if self.board[action] != EMPTY:
            legal = self.get_legal_actions()
            if not legal:
                self._terminated = True
                return (self._board_to_state(), DRAW_REWARD, True, False, {'winner': None, 'board': tuple(self.board), 'illegal_action': False})
            chosen_action = int(self.rng.choice(legal))
            info['illegal_action'] = True
            info['chosen_action'] = chosen_action
        else:
            info['illegal_action'] = False
        self.board[chosen_action] = PLAYER_X
        winner = self._is_winner()
        if winner == PLAYER_X:
            self._terminated = True
            info['winner'] = 'X'
            info['board'] = tuple(self.board)
            return (self._board_to_state(), WIN_REWARD, True, False, info)
        if self._is_full():
            self._terminated = True
            info['winner'] = None
            info['board'] = tuple(self.board)
            return (self._board_to_state(), DRAW_REWARD, True, False, info)
        legal = self.get_legal_actions()
        idx: int = int(self.rng.integers(low=0, high=len(legal)))
        self.board[legal[idx]] = PLAYER_O
        winner = self._is_winner()
        if winner == PLAYER_O:
            self._terminated = True
            info['winner'] = 'O'
            info['board'] = tuple(self.board)
            return (self._board_to_state(), LOSE_REWARD, True, False, info)
        if self._is_full():
            self._terminated = True
            info['winner'] = None
            info['board'] = tuple(self.board)
            return (self._board_to_state(), DRAW_REWARD, True, False, info)
        info['winner'] = None
        info['board'] = tuple(self.board)
        return (self._board_to_state(), STEP_PENALTY, False, False, info)

    def get_random_action(self) -> int:
        """Returns a uniformly random legal action from the current board."""
        legal = [i for i in range(N_ACTIONS) if self.board[i] == EMPTY]
        if not legal:
            raise RuntimeError('No legal actions available: the board is full.')
        return int(self.rng.choice(legal))

    def get_legal_actions(self) -> tuple[int, ...]:
        """Returns a tuple of all legal action indices in ascending order."""
        return tuple((i for i in range(N_ACTIONS) if self.board[i] == EMPTY))

    def _is_winner(self) -> int:
        """Returns 0 if no winner, 1 if PLAYER_X won, or 2 if PLAYER_O won."""
        for line in ALL_WINNING_LINES:
            a, b, c = line
            val = self.board[a]
            if val != EMPTY and val == self.board[b] and (val == self.board[c]):
                return int(val)
        return 0

    def _is_full(self) -> bool:
        """Returns True if all 9 cells on the board are occupied."""
        return not np.any(self.board == EMPTY)

    def _board_to_state(self) -> int:
        """Converts the 9-cell board to a base-3 integer state index."""
        state = 0
        for i in range(9):
            state += int(self.board[i]) * 3 ** i
        return state

    def _state_to_board(self, state: int) -> tuple[int, ...]:
        """Converts a base-3 integer state back to a 9-element board tuple."""
        board: list[int] = []
        remaining = state
        for _ in range(9):
            board.append(remaining % 3)
            remaining //= 3
        return tuple(board)
