"""Implements a uniform-random baseline agent and an episode-level evaluation routine that measures win-rates for both players given two agent callables in Tic-Tac-Toe."""
from typing import Callable
import numpy as np
from tic_tac_toe import TicTacToeEnv, EMPTY, PLAYER_X, PLAYER_O

class RandomAgent:
    """Baseline agent that selects uniformly at random among the legal moves on the current Tic-Tac-Toe board, using a tuple observation."""
    _rng: np.random.Generator

    def __init__(self, seed: int=0) -> None:
        """Initialises the agent with a NumPy random Generator seeded by the given integer. Two instances with the same seed produce the same sequence of random moves given identical board states and identical call sequences. The agent holds no game-state memory between calls."""
        self._rng = np.random.default_rng(seed)

    def select_action(self, observation: tuple[int, ...], current_player: int) -> int:
        """Returns a uniformly random legal move (an integer in 0..8 representing a board cell index) for the given board observation. The observation is a tuple of 9 integers (each in {EMPTY, PLAYER_X, PLAYER_O}) in row-major order; the method identifies all EMPTY cells via the observation directly and selects one uniformly at random using the agent's internal NumPy Generator. The current_player parameter is accepted for interface compatibility with other agents (e.g., QLearningAgent) but is not used to determine legality, since legality depends only on which cells are empty. Raises ValueError if the board has no legal moves (terminal state). Two calls with the same board state on the same agent instance consume the RNG sequentially and may return different actions."""
        legal_moves: list[int] = [i for i in range(9) if observation[i] == EMPTY]
        if not legal_moves:
            raise ValueError('No legal moves available (terminal state).')
        return int(self._rng.choice(legal_moves))

def _encode_board(board: tuple[int, ...]) -> int:
    """Encodes a board observation (tuple of 9 integers, each in {0, 1, 2}) into a single integer using base-3 positional encoding: the cell at index i contributes board[i] * 3^i. The resulting integer is unique for every possible board configuration and lies in [0, 3^9). This is a private helper used by _rollout to convert between tuple observations and the integer state convention shared with QLearningAgent."""
    return sum((board[i] * 3 ** i for i in range(len(board))))

def _decode_board(state_int: int) -> tuple[int, ...]:
    """Decodes a base-3 encoded board integer back into a tuple of 9 integers in row-major order. Inverse of _encode_board. The input must be a non-negative integer in [0, 3^9); the result is a tuple of 9 ints each in {0, 1, 2}. This is a private helper used by RandomAgent.select_action."""
    result: list[int] = []
    remaining: int = state_int
    for _ in range(9):
        result.append(remaining % 3)
        remaining //= 3
    return tuple(result)

def _rollout(env: TicTacToeEnv, agent_x_select: Callable[[tuple[int, ...], int], int], agent_o_select: Callable[[tuple[int, ...], int], int], rng: np.random.Generator) -> int:
    """Plays a single game of Tic-Tac-Toe. Resets the environment via env.reset(), obtaining the initial observation (tuple of 9 ints) and current_player (int, PLAYER_X). Then alternates between agent_x_select and agent_o_select: the callable assigned to the current player is invoked with (observation, current_player) and must return an int (the chosen action, a cell index 0..8). The returned action is passed to env.step(action). The loop continues until the game terminates (terminated is True) or at most 9 moves have been played. Returns 1 if PLAYER_X wins (the acting player formed a winning line and the acting player was PLAYER_X), 2 if PLAYER_O wins, 0 for a draw or if the maximum number of moves is reached. Raises RuntimeError if env.step raises (e.g., illegal action). This is a private helper intended for use by evaluate_random_as_agent."""
    observation, current_player = env.reset()
    for _ in range(9):
        if current_player == PLAYER_X:
            action = agent_x_select(observation, current_player)
        else:
            action = agent_o_select(observation, current_player)
        acting_player = current_player
        observation, current_player, reward, terminated, truncated, info = env.step(action)
        if terminated:
            winner = info.get('winner', EMPTY)
            if winner == PLAYER_X:
                return 1
            elif winner == PLAYER_O:
                return 2
            return 0
    return 0

def evaluate_random_as_agent(env: TicTacToeEnv, agent_x_select: Callable[[tuple[int, ...], int], int], agent_o_select: Callable[[tuple[int, ...], int], int], n_episodes: int, seed: int) -> tuple[float, float, float]:
    """Runs n_episodes independent games of Tic-Tac-Toe in the given environment, where agent_x_select plays as PLAYER_X (first mover) and agent_o_select plays as PLAYER_O (second mover). Both callables must accept (observation: tuple[int, ...], current_player: int) and return an int (the chosen action, a cell index 0..8). Each episode is played via the private _rollout helper; a shared NumPy random Generator seeded with the given seed is available for internal randomness (though the game itself is deterministic given the agents' choices). Returns a 3-tuple (win_rate_x, win_rate_o, draw_rate) of floats, where each value is in [0.0, 1.0] and the three values sum to 1.0 (approximately, up to floating-point rounding). If n_episodes is 0, returns (0.0, 0.0, 0.0). Two calls with the same seed and the same agent callables produce identical results."""
    if n_episodes == 0:
        return (0.0, 0.0, 0.0)
    rng = np.random.default_rng(seed)
    wins_x: int = 0
    wins_o: int = 0
    draws: int = 0
    for _ in range(n_episodes):
        result = _rollout(env, agent_x_select, agent_o_select, rng)
        if result == 1:
            wins_x += 1
        elif result == 2:
            wins_o += 1
        else:
            draws += 1
    win_rate_x: float = wins_x / n_episodes
    win_rate_o: float = wins_o / n_episodes
    draw_rate: float = draws / n_episodes
    return (win_rate_x, win_rate_o, draw_rate)
