"""Implements a tabular Q-Learning agent with configurable learning rate, discount factor, and epsilon-greedy exploration for finite-state environments such as Tic-Tac-Toe."""
import numpy as np

class QLearningAgent:
    """Tabular Q-Learning agent that maintains a dictionary-based Q-table mapping (state, action) pairs to estimated values, using epsilon-greedy action selection restricted to legal actions derived from the board state and the Bellman update rule. The Q-table persists across episodes and is updated in-place. States are plain tuples (e.g. a 9-element tuple of ints representing the board), and actions are ints (index 0-8 for a 3x3 board). The agent is deterministic given the same Q-table contents and numpy RNG state: select_action uses np.random for epsilon-greedy exploration, so two calls with the same RNG state and same Q-table return the same action."""
    alpha: float
    gamma: float
    epsilon: float
    q_table: dict[tuple[int, ...], dict[int, float]]

    def __init__(self, alpha: float, gamma: float, epsilon: float) -> None:
        """Initialises the agent with learning rate alpha in (0, 1], discount factor gamma in [0, 1], and exploration rate epsilon in [0, 1]. Creates an empty Q-table (dict mapping state tuples to action-value dicts). All Q-values are initialised to 0.0 on first encounter with a state-action pair (lazy initialisation). Stores hyperparameters as public attributes for inspection."""
        self.alpha: float = alpha
        self.gamma: float = gamma
        self.epsilon: float = epsilon
        self.q_table: dict[tuple[int, ...], dict[int, float]] = {}

    def select_action(self, state: tuple[int, ...], epsilon: float) -> int:
        """Returns a single integer action chosen by the epsilon-greedy policy for the given state.

        With probability (1 - epsilon), returns the legal action with the highest Q-value
        (greedy); ties are broken by the lowest action index. With probability epsilon,
        returns a uniformly random action drawn from the legal actions only. Legal actions
        are derived internally from the state tuple: positions whose cell value is 0 (empty)
        are considered legal. The caller manages numpy RNG state externally for reproducibility.
        The epsilon parameter overrides the instance attribute for this call only. If the state
        has never been seen, all actions have Q-value 0.0 and the greedy branch picks the
        lowest-indexed legal action. Returns an int in [0, 8]. Raises ValueError if no legal
        actions exist (terminal state).
        """
        legal_actions = [i for i, cell in enumerate(state) if cell == 0]
        if not legal_actions:
            raise ValueError('No legal actions available (terminal state).')
        if np.random.random() < epsilon:
            return int(np.random.choice(legal_actions))
        q_values = self.q_table.get(state, {})
        best_action = min(legal_actions, key=lambda a: (-q_values.get(a, 0.0), a))
        return int(best_action)

    def update(self, state: tuple[int, ...], action: int, reward: float, next_state: tuple[int, ...], done: bool) -> None:
        """Performs one Q-Learning update using the Bellman equation: Q(s, a) ← Q(s, a) + alpha * (reward + gamma * max_a' Q(s', a') - Q(s, a)) when done is False, or Q(s, a) ← Q(s, a) + alpha * (reward - Q(s, a)) when done is True. Lazily initialises Q-values to 0.0 for any unseen (state, action) pair. For the greedy max over next_state actions, considers only legal actions derived from next_state (positions whose cell value is 0), consistent with select_action; if next_state has no legal actions (terminal), the max is 0.0. Modifies the internal Q-table in place. Returns None."""
        if state not in self.q_table:
            self.q_table[state] = {}
        current_q = self.q_table[state].get(action, 0.0)
        if done:
            target = reward
        else:
            if next_state not in self.q_table:
                self.q_table[next_state] = {}
            legal_actions = [i for i, cell in enumerate(next_state) if cell == 0]
            max_next_q = max((self.q_table[next_state].get(a, 0.0) for a in legal_actions)) if legal_actions else 0.0
            target = reward + self.gamma * max_next_q
        self.q_table[state][action] = current_q + self.alpha * (target - current_q)

    def get_q_table(self) -> dict[tuple[int, ...], dict[int, float]]:
        """Returns a reference to the internal Q-table dictionary. Keys are state tuples (e.g. (1, 0, 0, 0, 2, 1, 0, 0, 0)), values are dicts mapping action int to Q-value float. The returned dict is the live internal table (not a copy), so callers must not mutate it. An empty dict means no experience has been accumulated yet."""
        return self.q_table
