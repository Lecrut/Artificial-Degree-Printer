"""Implements a tabular Q-Learning agent with epsilon-greedy exploration, configurable hyperparameters (alpha, gamma, epsilon), epsilon-decay scheduling via parameters.EPSILON_DECAY, and Q-table persistence."""
import json
import numpy as np
import parameters
DEFAULT_ALPHA: float = parameters.ALPHA
DEFAULT_GAMMA: float = parameters.GAMMA
DEFAULT_EPSILON: float = parameters.EPSILON
DEFAULT_SEED: int = parameters.RANDOM_SEEDS[0]

_N_ACTIONS: int = 3 * 3

class QLearningAgent:
    """Tabular Q-Learning agent that maintains a Q-value lookup table and selects actions via an epsilon-greedy policy with exponential epsilon-decay using parameters.EPSILON_DECAY."""
    alpha: float
    gamma: float
    epsilon: float
    q_table: dict[int, dict[int, float]]

    def __init__(self, alpha: float=DEFAULT_ALPHA, gamma: float=DEFAULT_GAMMA, epsilon: float=DEFAULT_EPSILON, seed: int=DEFAULT_SEED) -> None:
        """Initialises the agent with the given Q-Learning hyperparameters and epsilon-greedy exploration schedule."""
        self.alpha: float = alpha
        self.gamma: float = gamma
        self.epsilon: float = epsilon
        self._rng = np.random.default_rng(seed)
        self.q_table: dict[int, dict[int, float]] = {}

    def select_action(self, observation: int) -> int:
        """Selects an action for the given observation using the epsilon-greedy policy."""
        if observation not in self.q_table:
            self.q_table[observation] = {a: 0.0 for a in range(_N_ACTIONS)}
        if self._rng.random() < self.epsilon:
            return int(self._rng.integers(0, _N_ACTIONS))
        q_values = self.q_table[observation]
        max_q = max(q_values.values())
        best = [a for a, q in q_values.items() if q == max_q]
        return int(self._rng.choice(best))

    def update(self, state: int, action: int, reward: float, next_state: int, done: bool) -> None:
        """Performs the Q-Learning update rule."""
        if state not in self.q_table:
            self.q_table[state] = {a: 0.0 for a in range(_N_ACTIONS)}
        if next_state not in self.q_table and (not done):
            self.q_table[next_state] = {a: 0.0 for a in range(_N_ACTIONS)}
        current_q = self.q_table[state][action]
        if done:
            target = reward
        else:
            target = reward + self.gamma * max(self.q_table[next_state].values())
        self.q_table[state][action] = current_q + self.alpha * (target - current_q)

    def decay_epsilon(self) -> None:
        """Applies one multiplicative decay step to epsilon using parameters.EPSILON_DECAY as the decay factor."""
        self.epsilon = max(0.0, self.epsilon * parameters.EPSILON_DECAY)

    def reset(self, seed: int=DEFAULT_SEED) -> None:
        """Re-seeds the internal numpy random number generator with the given seed."""
        self._rng = np.random.default_rng(seed)

    def save_q_table(self, path: str) -> None:
        """Serialises the q_table dict to the file at the given path using json."""
        serialisable: dict[str, dict[str, float]] = {str(state): {str(action): float(q_val) for action, q_val in actions.items()} for state, actions in self.q_table.items()}
        with open(path, 'w') as f:
            json.dump(serialisable, f, indent=2)

    def load_q_table(self, path: str) -> None:
        """Deserialises a Q-table from the JSON file at the given path and replaces the current q_table."""
        with open(path, 'r') as f:
            raw = json.load(f)
        self.q_table = {int(state): {int(action): float(q_val) for action, q_val in actions.items()} for state, actions in raw.items()}
