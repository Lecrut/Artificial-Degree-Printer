"""Implements a Q-Learning agent with an epsilon-greedy policy and a tabular Q-value update mechanism."""
import random
from config import DISCOUNT_GAMMA, LEARNING_RATE, EXPLORATION_RATE_MIN, ACTION_SPACE_SIZE

class QLearningAgent:
    """A Q-Learning agent that stores state-action values in a dictionary and selects actions using an epsilon-greedy policy."""
    q_table: dict[str, list[float]]
    _epsilon: float

    def __init__(self, epsilon: float=1.0) -> None:
        """Initializes the Q-table with zeros for all possible states (keys are board strings) and the current exploration rate. If epsilon is below EXPLORATION_RATE_MIN, it is clamped to the minimum."""
        self.q_table: dict[str, list[float]] = {}
        self._epsilon: float = max(epsilon, EXPLORATION_RATE_MIN)

    def get_action(self, state: list[int], epsilon: float) -> int:
        """Selects an action using the epsilon-greedy policy. With probability epsilon, returns a random valid action (0-8). Otherwise, returns the action with the highest Q-value for the given state. If multiple actions tie for the highest value, a random one among the tied actions is returned. The state parameter (a list of 9 integers) is converted to its string representation to look up the q_table. Returns an integer in [0, 8]."""
        if random.random() < epsilon:
            return random.randint(0, ACTION_SPACE_SIZE - 1)
        state_key = ''.join(map(str, state))
        q_values = self.q_table.get(state_key, [0.0] * ACTION_SPACE_SIZE)
        max_q = max(q_values)
        best_actions = [i for i, q in enumerate(q_values) if q == max_q]
        return random.choice(best_actions)

    def update(self, state: list[int], action: int, reward: float, next_state: list[int], done: int) -> None:
        """Updates the Q-value for (state, action) using the standard Q-learning update rule. The state and next_state (lists of 9 integers) are converted to string keys for the q_table lookup. If done is non-zero (True), the future value is treated as 0. The update uses LEARNING_RATE and DISCOUNT_GAMMA from config."""
        state_key = ''.join(map(str, state))
        if state_key not in self.q_table:
            self.q_table[state_key] = [0.0] * ACTION_SPACE_SIZE
        if done:
            target = reward
        else:
            next_state_key = ''.join(map(str, next_state))
            next_q_values = self.q_table.get(next_state_key, [0.0] * ACTION_SPACE_SIZE)
            target = reward + DISCOUNT_GAMMA * max(next_q_values)
        self.q_table[state_key][action] += LEARNING_RATE * (target - self.q_table[state_key][action])
