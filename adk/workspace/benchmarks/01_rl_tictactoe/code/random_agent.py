"""Implements a baseline agent that selects actions uniformly at random among legal moves, serving as the comparison baseline for Q-Learning evaluation."""
import numpy as np

class RandomAgent:
    """Baseline agent that selects a legal action uniformly at random; used as the opponent baseline in Q-Learning evaluation."""
    _rng: np.random.Generator

    def __init__(self, seed: int=0) -> None:
        """Creates a RandomAgent backed by a numpy random-number generator seeded with `seed`. Two agents constructed with the same seed and receiving the same sequence of observations produce identical action sequences. The default seed is 0."""
        self._rng = np.random.default_rng(seed)

    def select_action(self, observation: np.ndarray) -> int:
        """Selects and returns a single integer action chosen uniformly at random from the set of legal moves derivable from `observation`. The observation is a numpy array returned by `TicTacToeEnv.reset` or `TicTacToeEnv.step`, encoding the board state where each cell holds 0 (empty), 1 (player X), or -1 (player O). Legal actions are indices of cells whose value is 0. The method internally scans the observation to build the list of legal move indices and picks one uniformly at random using the internal RNG. The return value is an integer in the range [0, 9) corresponding to an empty cell on the 3x3 board. Each call advances the internal RNG state. If all cells are occupied (game over / no legal moves), the method raises a RuntimeError. Calling this method does not modify the observation."""
        legal_actions = np.flatnonzero(observation == 0)
        if legal_actions.size == 0:
            raise RuntimeError('No legal moves available: all cells on the board are occupied.')
        return int(self._rng.choice(legal_actions))

    def reset(self, seed: int) -> None:
        """Resets the internal random-number generator to a known state by re-seeding it with `seed`. After a call to reset, subsequent calls to select_action (with the same sequence of observations) reproduce the same action sequence as after a fresh construction with that seed. This allows reproducibility within an experiment run."""
        self._rng = np.random.default_rng(seed)
