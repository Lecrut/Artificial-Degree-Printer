"""Implementations of the Q-Learning agent and the random baseline agent for the Tic-Tac-Toe environment."""
import numpy as np
DEFAULT_EPSILON: float = 0.1

class QLearningAgent:
    """Tabular Q-Learning agent that maintains a Q-table and selects actions using an epsilon-greedy policy."""
    q_table: np.ndarray
    alpha: float
    gamma: float
    rng: np.random.RandomState

    def __init__(self, state_size: int, action_size: int, alpha: float, gamma: float, seed: int=0) -> None:
        """Initializes the Q-table to zeros, sets the learning rate and discount factor, and initializes the random number generator. The Q-table has shape (state_size, action_size). The rng is deterministic for a given seed."""
        self.q_table: np.ndarray = np.zeros((state_size, action_size), dtype=np.float64)
        self.alpha: float = alpha
        self.gamma: float = gamma
        self.rng: np.random.RandomState = np.random.RandomState(seed)

    def choose_action(self, state: int, epsilon: float) -> int:
        """Selects an action using an epsilon-greedy strategy. With probability epsilon, it returns a uniformly random valid action. Otherwise, it returns the action with the highest Q-value for the given state; ties are broken randomly. Returns an int in [0, action_size)."""
        if self.rng.rand() < epsilon:
            return int(self.rng.randint(self.q_table.shape[1]))
        q_values = self.q_table[state]
        max_q = np.max(q_values)
        best_actions = np.where(q_values == max_q)[0]
        if len(best_actions) == 1:
            return int(best_actions[0])
        return int(self.rng.choice(best_actions))

    def learn(self, state: int, action: int, reward: float, next_state: int, done: bool) -> None:
        """Updates the Q-value for the given (state, action) pair using the standard Q-Learning update rule. If done is True, the future reward term is zero. If done is False, it uses the maximum Q-value in next_state."""
        if done:
            target: float = float(reward)
        else:
            target = float(reward) + self.gamma * float(np.max(self.q_table[next_state]))
        self.q_table[state, action] = (1.0 - self.alpha) * float(self.q_table[state, action]) + self.alpha * target

class RandomAgent:
    """Baseline agent that selects actions uniformly at random from the valid action space."""
    rng: np.random.RandomState
    action_size: int

    def __init__(self, action_size: int, seed: int=0) -> None:
        """Initializes the random number generator and the action space size. The agent's behavior is deterministic for a given seed."""
        self.rng: np.random.RandomState = np.random.RandomState(seed)
        self.action_size: int = action_size

    def choose_action(self, state: int, epsilon: float) -> int:
        """Returns a uniformly random action from the valid action space. The state and epsilon parameters are accepted for interface compatibility with QLearningAgent but do not affect the random selection. Returns an int in [0, action_size)."""
        return int(self.rng.randint(self.action_size))
