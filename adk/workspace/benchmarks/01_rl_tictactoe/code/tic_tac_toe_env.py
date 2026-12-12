"""Provides a Gymnasium-compatible tic-tac-toe environment where each step() applies exactly one move for the current player, with get_legal_actions for enumerating empty cells, board_to_state for encoding boards as integer keys for Q-Learning, and random_legal_action for selecting a uniform random legal move; all reward and game constants are read from parameters.py."""
import gymnasium as gym
import numpy as np
from gymnasium import spaces
from parameters import NUM_CELLS, BOARD_SIZE, REWARD_WIN, REWARD_LOSE, REWARD_DRAW
_EMPTY: int = 0
_PLAYER_X: int = 1
_PLAYER_O: int = -1
_MAX_STEPS: int = BOARD_SIZE ** 2
_DEFAULT_AGENT_PLAYER: int = 1
_WIN_LINES: list[tuple[int, int, int]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

class TicTacToeEnv(gym.Env):
    """Gymnasium-compatible 3x3 tic-tac-toe environment where each step() applies exactly one move for the current player, with automatic turn alternation, terminal detection, and a configurable agent-player designation so the learning agent can play as either side."""
    action_space: spaces.Discrete
    observation_space: spaces.Box
    agent_player: int
    current_player: int
    last_reward: float

    def __init__(self) -> None:
        """Initialises the environment with an empty board (all NUM_CELLS cells equal to _EMPTY=0), sets observation_space to gymnasium.spaces.Box with shape (9,) and dtype np.int8, sets action_space to gymnasium.spaces.Discrete(NUM_CELLS), sets agent_player to _DEFAULT_AGENT_PLAYER (_PLAYER_X=1), sets current_player to _PLAYER_X (X moves first), sets last_reward to 0.0, and sets the internal step counter to 0. The board state is stored as a private 1-D numpy array of shape (9,) with int8 dtype. Does not accept a seed; determinism is controlled via reset(seed). Calling __init__ does not start any random opponent logic."""
        super().__init__()
        self.observation_space = spaces.Box(low=_EMPTY, high=max(_PLAYER_X, _PLAYER_O), shape=(NUM_CELLS,), dtype=np.int8)
        self.action_space = spaces.Discrete(NUM_CELLS)
        self.agent_player = _DEFAULT_AGENT_PLAYER
        self.current_player = _PLAYER_X
        self.last_reward = 0.0
        self._step_count = 0
        self._board = np.zeros(NUM_CELLS, dtype=np.int8)

    def reset(self, *, seed: int | None=None, options: dict | None=None) -> tuple[np.ndarray, dict]:
        """Resets the environment to the initial empty-board state and returns a tuple (observation, info).

    observation is a numpy array of shape (9,) with int8 dtype where every element is _EMPTY (0).
    info is an empty dict {}.

    If seed is not None, the environment's internal random state is seeded with it for reproducibility of any internally random decisions (though in single-step design the opponent is driven externally).

    The internal step counter is reset to 0, current_player is set to _PLAYER_X (X always moves first), and last_reward is reset to 0.0.

    Calling reset on a fresh or previously terminated environment always succeeds. Options is accepted for API compatibility but is unused."""
        super().reset(seed=seed)
        self._board = np.zeros(NUM_CELLS, dtype=np.int8)
        self._step_count = 0
        self.current_player = _PLAYER_X
        self.last_reward = 0.0
        observation = self._board.copy()
        info: dict = {}
        return (observation, info)

    def step(self, action: int) -> tuple[np.ndarray, float, bool, bool, dict]:
        """Applies exactly one move for the current player and returns a 5-tuple.

        Args:
            action: Integer cell index in [0, NUM_CELLS) to place the mark.

        Returns:
            Tuple of (observation, reward, terminated, truncated, info).
        """
        if not 0 <= action < NUM_CELLS:
            raise ValueError(f'Invalid action {action}: must be in [0, {NUM_CELLS})')
        if self._board[action] != _EMPTY:
            raise ValueError(f'Cell {action} is already occupied')
        self._board[action] = self.current_player
        self._step_count += 1
        terminated = False
        reward = 0.0
        winner = self._check_winner()
        if winner is not None:
            terminated = True
            if winner == self.agent_player:
                reward = REWARD_WIN
            else:
                reward = REWARD_LOSE
        elif self._step_count >= _MAX_STEPS:
            terminated = True
            reward = REWARD_DRAW
        self.current_player = -self.current_player
        self.last_reward = reward
        return (self._board.copy(), reward, terminated, False, {})

    def get_legal_actions(self) -> list[int]:
        """Returns a list of integer cell indices corresponding to all currently empty cells on the board.

        Each element is an int in [0, NUM_CELLS-1]. The list is ordered by ascending cell index. The list length equals the number of unoccupied cells (between 0 and NUM_CELLS inclusive; empty when the board is full).

        Returns an empty list [] if the board is completely filled (all cells occupied).
        Does not modify any internal state."""
        return [int(i) for i in range(NUM_CELLS) if self._board[i] == _EMPTY]

    def is_terminal(self) -> bool:
        """Returns True if the game is over, False otherwise.

The game is considered terminal if any of the _WIN_LINES is fully occupied by one player (_PLAYER_X=1 or _PLAYER_O=-1), or if all NUM_CELLS cells are occupied (draw), or if the internal step counter has reached _MAX_STEPS.
Does not modify any internal state. Public wrapper around the internal terminal check so consumers can query termination without accessing private methods."""
        for a, b, c in _WIN_LINES:
            val = self._board[a]
            if val != _EMPTY and val == self._board[b] and (val == self._board[c]):
                return True
        if not np.any(self._board == _EMPTY):
            return True
        if self._step_count >= _MAX_STEPS:
            return True
        return False

    def _check_winner(self) -> int | None:
        """Returns _PLAYER_X or _PLAYER_O if that player has a complete _WIN_LINES row, else None."""
        for a, b, c in _WIN_LINES:
            val = self._board[a]
            if val != _EMPTY and val == self._board[b] and (val == self._board[c]):
                return int(val)
        return None

def num_actions() -> int:
    """Returns the total number of discrete actions (cell indices 0 through NUM_CELLS-1) available in a tic-tac-toe game. Always returns NUM_CELLS (9). Takes no arguments and has no side effects."""
    return NUM_CELLS

def random_legal_action(legal_actions: list[int], rng: np.random.Generator) -> int:
    """Selects one action uniformly at random from the supplied list of legal actions using the provided numpy random Generator.

    legal_actions is a non-empty list[int] of valid cell indices (each in [0, NUM_CELLS-1]).
    rng is a numpy.random.Generator instance whose state is controlled by the caller (e.g. seeded externally for reproducibility).

    Returns a single int drawn uniformly from legal_actions (each element has equal probability 1/len(legal_actions)).
    Raises ValueError if legal_actions is empty."""
    if not legal_actions:
        raise ValueError('legal_actions must be non-empty')
    return int(rng.choice(legal_actions))

def board_to_state(board: np.ndarray, agent_player: int) -> int:
    """Encodes a tic-tac-toe board into a unique integer key suitable for use as a Q-table dictionary key.

    board is a 1-D numpy array of shape (9,) with int8 dtype where each element is _EMPTY (0), _PLAYER_X (1), or _PLAYER_O (-1).
    agent_player is the player symbol (1 or -1) identifying the learning agent's side, used so that the encoding is perspective-aware and the same physical board produces a consistent key regardless of which player is the agent.

    Returns a non-negative int that uniquely represents the board configuration. The encoding treats cells symmetrically: a cell occupied by the agent is encoded as 1 and a cell occupied by the opponent as 2, with empty cells as 0; the resulting base-3 integer is returned. Two different boards always produce different integers. Raises ValueError if board has wrong shape or contains invalid values, or if agent_player is not 1 or -1."""
    if agent_player not in (_PLAYER_X, _PLAYER_O):
        raise ValueError(f'agent_player must be {_PLAYER_X} or {_PLAYER_O}, got {agent_player}')
    if board.shape != (NUM_CELLS,):
        raise ValueError(f'board must have shape ({NUM_CELLS},), got {board.shape}')
    opponent_player = -agent_player
    opponent = int(opponent_player)
    valid = {int(_EMPTY), _PLAYER_X, _PLAYER_O}
    state = 0
    for i in range(NUM_CELLS):
        cell = int(board[i])
        if cell not in valid:
            raise ValueError(f'Invalid cell value {cell} at index {i}')
        if cell == int(_EMPTY):
            digit = 0
        elif cell == agent_player:
            digit = 1
        else:
            digit = 2
        state = state * 3 + digit
    return state
