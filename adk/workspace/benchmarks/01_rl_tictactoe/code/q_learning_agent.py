"""Implements a tabular Q-Learning agent with configurable hyperparameters (alpha, gamma, epsilon) and an epsilon-greedy exploration strategy for finite-state environments such as tic-tac-toe; the Q-table is exactly (n_states, n_actions) with no padding, and out-of-range state indices raise IndexError."""
import numpy as np

class QLearningAgent:
    """Tabular Q-Learning agent that maintains a Q-table of shape (n_states, n_actions) initialized to zeros, updates it via the Bellman equation after each environment transition, and selects actions using an epsilon-greedy policy driven by the supplied numpy random number generator."""
    q_table: np.ndarray
    alpha: float
    gamma: float
    epsilon: float

    def __init__(self, n_states: int, n_actions: int, alpha: float, gamma: float, epsilon: float, rng: np.random.Generator) -> None:
        """Initializes the Q-table as a numpy array of shape (n_states, n_actions) filled with zeros, stores the hyperparameters, and saves the provided numpy Generator for reproducible action sampling."""
        self._n_states: int = n_states
        self._n_actions: int = n_actions
        self.q_table: np.ndarray = np.zeros((n_states, n_actions), dtype=np.float64)
        self.alpha: float = alpha
        self.gamma: float = gamma
        self.epsilon: float = epsilon
        self._rng: np.random.Generator = rng

    def _validate_index(self, index: int, n: int) -> None:
        """Raises IndexError if index is outside [0, n)."""
        if not isinstance(index, (int, np.integer)):
            raise IndexError(f'Index {index} is not an integer.')
        index = int(index)
        if index < 0 or index >= n:
            raise IndexError(f'Index {index} is out of range for size {n}.')

    def select_action(self, state: int) -> int:
        """Selects an action for the given state using the epsilon-greedy strategy.

    With probability epsilon a uniformly random action is chosen;
    otherwise the action with the highest Q-value is returned.
    Returns an integer action index in [0, n_actions-1].
    """
        self._validate_index(state, self.q_table.shape[0])
        if self._rng.random() < self.epsilon:
            return int(self._rng.integers(0, self._n_actions))
        q_values = self.q_table[state, :]
        max_q = q_values.max()
        best_actions = np.flatnonzero(q_values == max_q)
        return int(best_actions[self._rng.integers(0, len(best_actions))])

    def update(self, state: int, action: int, reward: float, next_state: int, done: bool) -> None:
        """Updates Q[state, action] using the Q-Learning update rule."""
        self._validate_index(state, self.q_table.shape[0])
        self._validate_index(next_state, self.q_table.shape[0])
        self._validate_index(action, self._n_actions)
        current_q = self.q_table[state, action]
        if done:
            target = reward
        else:
            target = reward + self.gamma * np.max(self.q_table[next_state])
        self.q_table[state, action] = current_q + self.alpha * (target - current_q)

    def reset(self) -> None:
        """Resets the Q-table to all zeros without changing hyperparameters or RNG."""
        self.q_table = np.zeros((self.q_table.shape[0], self._n_actions), dtype=np.float64)
