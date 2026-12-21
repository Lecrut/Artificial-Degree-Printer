"""Implements the tabular Q-Learning agent with epsilon-greedy exploration, configurable learning rate, discount factor, and epsilon parameter, supporting both training and greedy evaluation modes."""
import numpy as np
from typing import Callable
from parameters import SEED_BASE, LEARNING_RATES_LEVELS, EPSILONS_LEVELS, GAMMAS_LEVELS
DEFAULT_LEARNING_RATE: float = LEARNING_RATES_LEVELS[0]
DEFAULT_EPSILON: float = EPSILONS_LEVELS[0]
DEFAULT_GAMMA: float = GAMMAS_LEVELS[0]
INITIAL_Q_VALUE: float = 0.0

class QLearningAgent:
    """Tabular Q-Learning agent with epsilon-greedy exploration strategy. Maintains a Q-table mapping (state, action) pairs to estimated future discounted rewards, where state is a tuple of nine integers representing the tic-tac-toe board (each cell is 0 (EMPTY), 1 (AGENT_MARK), or -1 (OPPONENT_MARK)). Supports configurable learning rate, discount factor, and epsilon for exploration-exploitation trade-off. Two operational modes: training (epsilon-greedy action selection with Q-table updates) and evaluation (greedy action selection without exploration). Valid actions are supplied by the caller."""
    learning_rate: float
    epsilon: float
    gamma: float
    q_table: dict[tuple[tuple[int, ...], int], float] = {}
    _rng: np.random.Generator

    def __init__(self, learning_rate: float=DEFAULT_LEARNING_RATE, epsilon: float=DEFAULT_EPSILON, gamma: float=DEFAULT_GAMMA, seed: int=SEED_BASE) -> None:
        """Initializes the Q-Learning agent with the given hyperparameters and random seed. learning_rate: step size for Q-value updates in (0, 1]. epsilon: probability of random action selection in [0, 1]. gamma: discount factor for future rewards in [0, 1]. seed: integer seed for reproducible random action sampling; two agents constructed with the same seed and same action sequence will select identical actions. Sets q_table to an empty dictionary and initializes an internal numpy.random.Generator with the provided seed."""
        self.learning_rate: float = learning_rate
        self.epsilon: float = epsilon
        self.gamma: float = gamma
        self.q_table: dict[tuple[tuple[int, ...], int], float] = {}
        self._rng: np.random.Generator = np.random.default_rng(seed)

    def reset(self) -> None:
        """Clears the Q-table, resetting all learned values to zero. Called at the beginning of a new training run. Does not alter hyperparameters or the random state."""
        self.q_table = {}

    def select_action(self, state: tuple[int, ...], valid_actions: list[int]) -> int:
        """Selects an action for the given board state using the epsilon-greedy policy, restricted to the supplied valid_actions list. With probability epsilon, returns a uniformly random action chosen from valid_actions; with probability (1 - epsilon), returns the action among valid_actions that has the highest Q-value for the given state. When multiple actions tie for the highest Q-value, selects uniformly at random among the tied actions. If none of the valid actions have entries in the Q-table, all have implicit Q-value INITIAL_Q_VALUE and one is selected uniformly at random from valid_actions. The state parameter is a tuple of nine integers (each in {0, 1, -1}) representing the current board configuration where 0 means empty, 1 means agent mark, and -1 means opponent mark. valid_actions is a list of integer action indices (each in [0, 8]) corresponding to legal (unoccupied) cells; the caller is responsible for providing a non-empty list. Returns an integer in [0, 8] drawn from valid_actions. This method uses the agent's internal RNG, so calls are reproducible given the same seed and sequence of calls."""
        if self._rng.random() < self.epsilon:
            return int(self._rng.choice(valid_actions))
        q_values = [self.q_table.get((state, a), INITIAL_Q_VALUE) for a in valid_actions]
        max_q = max(q_values)
        best_actions = [valid_actions[i] for i in range(len(valid_actions)) if q_values[i] == max_q]
        return int(self._rng.choice(best_actions))

    def update(self, state: tuple[int, ...], action: int, reward: float, next_state: tuple[int, ...], done: bool) -> None:
        """Performs a single Q-Learning update using the Bellman equation: Q(s,a) <- Q(s,a) + learning_rate * (reward + gamma * max_a' Q(next_state, a') - Q(s,a)) when done is False, or Q(s,a) <- Q(s,a) + learning_rate * (reward - Q(s,a)) when done is True. state and next_state are tuples of nine integers (each in {0, 1, -1}) representing board configurations. action is an integer in [0, 8]. reward is a float. If (state, action) is not yet in the Q-table, the Q-value is initialized to INITIAL_Q_VALUE before the update. When computing the max over next_state actions in the non-terminal case, the agent iterates over all nine action indices (0 through 8) using their current Q-table values (defaulting to INITIAL_Q_VALUE if unvisited); this is an approximation that the environment's terminal-reward structure corrects. When done is True, the max over next_state actions is treated as 0 regardless of Q-table contents (terminal state). Modifies q_table in place. Returns None."""
        key = (state, action)
        current_q = self.q_table.get(key, INITIAL_Q_VALUE)
        if done:
            td_target = reward
        else:
            max_next_q = max((self.q_table.get((next_state, a), INITIAL_Q_VALUE) for a in range(len(state))))
            td_target = reward + self.gamma * max_next_q
        self.q_table[key] = current_q + self.learning_rate * (td_target - current_q)

    def greedy_policy(self, state: tuple[int, ...], valid_actions: list[int]) -> int:
        """Returns the action with the highest Q-value among the supplied valid_actions for the specified board state, ignoring exploration. If none of the valid actions have entries in the Q-table, returns the action with the lowest index among valid_actions. When multiple actions tie for the highest Q-value, returns the one with the lowest action index. valid_actions is a list of integer action indices (each in [0, 8]) corresponding to legal moves; the caller is responsible for providing a non-empty list. Returns an integer drawn from valid_actions. Does not consume from the RNG; the result is deterministic."""
        best_action: int = min(valid_actions)
        max_q: float = self.q_table.get((state, best_action), INITIAL_Q_VALUE)
        for a in valid_actions:
            q = self.q_table.get((state, a), INITIAL_Q_VALUE)
            if q > max_q:
                max_q = q
                best_action = a
        return best_action

    def greedy_policy_fn(self) -> Callable[[tuple[int, ...], list[int]], int]:
        """Returns a callable that wraps greedy_policy, suitable for passing to evaluation functions that expect a policy function. The returned callable accepts a board state (tuple of nine ints, each in {0, 1, -1}) and a list of valid actions (list[int]) and returns an action (int) by delegating to self.greedy_policy. The callable is deterministic and does not use the agent's RNG."""
        return self.greedy_policy
