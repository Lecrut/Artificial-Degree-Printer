"""Implements a tabular Q-Learning agent with an epsilon-greedy action selection policy for finite-state environments."""
import numpy as np
from typing import Optional

class QLearningAgent:
    """Represents an agent that learns optimal policies using the tabular Q-Learning algorithm."""
    n_states: int
    n_actions: int
    alpha: float
    gamma: float
    epsilon: float
    q_table: np.ndarray

    def __init__(self, n_states: int, n_actions: int, alpha: float, gamma: float, epsilon: float) -> None:
        """Initializes the Q-Learning agent with the specified parameters.

        Creates a numpy Q-table of shape (n_states, n_actions) initialized to zero. The initial epsilon
        is set to the provided value and is used as a default for action selection if no specific value is passed.
        """
        self.n_states: int = n_states
        self.n_actions: int = n_actions
        self.alpha: float = alpha
        self.gamma: float = gamma
        self.epsilon: float = epsilon
        self.q_table: np.ndarray = np.zeros((n_states, n_actions), dtype=float)

    def _get_state_index(self, state: int) -> int:
        """Maps a state identifier to a valid row index in the Q-table."""
        if isinstance(state, (int, np.integer)):
            return int(state) % self.n_states
        return 0

    def select_action(self, state: int, epsilon: Optional[float] = None) -> int:
        """Selects an action using the epsilon-greedy policy based on the current state.

        With probability epsilon, a random valid action is selected to encourage exploration.
        With probability (1 - epsilon), the action with the highest Q-value for the given state
        is selected to encourage exploitation. If multiple actions share the maximum Q-value,
        the first one in index order is selected. If the Q-values for the state are all zero
        (initial state), a random action is selected.
        """
        if epsilon is None:
            epsilon = self.epsilon
        
        if np.random.rand() < epsilon:
            return int(np.random.randint(0, self.n_actions))
            
        state_idx = self._get_state_index(state)
        state_q_values = self.q_table[state_idx]
        
        max_q_value = np.max(state_q_values)
        if max_q_value == 0.0:
            return int(np.random.randint(0, self.n_actions))

        # Find all indices with the maximum value and select the first one
        max_indices = np.where(state_q_values == max_q_value)[0]
        return int(max_indices[0])

    def learn(self, state: int, action: int, reward: float, next_state: int, terminal: bool) -> None:
        """Updates the Q-value for the given state-action pair using the Q-Learning update rule.

        The update formula is Q(s, a) = Q(s, a) + alpha * [reward + gamma * max_a'(Q(s', a')) - Q(s, a)].
        If the next state is terminal, the bootstrap term (gamma * max Q) is treated as 0.
        """
        state_idx = self._get_state_index(state)
        current_q = self.q_table[state_idx, action]
        
        if terminal:
            target = reward
        else:
            next_state_idx = self._get_state_index(next_state)
            max_next_q = np.max(self.q_table[next_state_idx])
            target = reward + self.gamma * max_next_q
            
        self.q_table[state_idx, action] = current_q + self.alpha * (target - current_q)
