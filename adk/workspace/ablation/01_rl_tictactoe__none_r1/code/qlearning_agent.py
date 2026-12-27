"""Tabular Q-Learning agent with configurable epsilon-greedy exploration (constant, exponential decay, linear decay), Q-table stored as a dictionary, Bellman update, and greedy action selection for exploitation during evaluation."""
import numpy as np
from parameters import ALPHA_LEARNING_RATE, GAMMA_DISCOUNT, TRAINING_EPISODES

class QLearningAgent:
    """Tabular Q-Learning agent that maintains a dictionary-based Q-table, selects actions via an epsilon-greedy strategy with a configurable exploration schedule (constant, exponential_decay, linear_decay), and updates Q-values via the Bellman equation after each environment step."""
    epsilon_strategy: str
    alpha: float = ALPHA_LEARNING_RATE
    gamma: float = GAMMA_DISCOUNT
    total_episodes: int = TRAINING_EPISODES

    def __init__(self, epsilon_strategy: str, alpha: float=ALPHA_LEARNING_RATE, gamma: float=GAMMA_DISCOUNT, total_episodes: int=TRAINING_EPISODES):
        """Initialise a QLearningAgent. epsilon_strategy must be one of 'constant', 'exponential_decay', or 'linear_decay' (matching the values in parameters.EPSILON_STRATEGY_LEVELS); raises ValueError for any other string. alpha is the learning rate (float in (0, 1]); gamma is the discount factor (float in [0, 1]); total_episodes is the number of episodes over which the exploration schedule is designed (used to compute the decay rate for decay strategies). The internal Q-table is an empty dict, populated lazily as states are encountered during training. The current episode counter is initialised to 0. The internal current-state field is initialised to None (no state known yet)."""
        _VALID_STRATEGIES = {'constant', 'exponential_decay', 'linear_decay'}
        if epsilon_strategy not in _VALID_STRATEGIES:
            raise ValueError(f"epsilon_strategy must be one of {_VALID_STRATEGIES}, got '{epsilon_strategy}'")
        self.epsilon_strategy = epsilon_strategy
        self.alpha = alpha
        self.gamma = gamma
        self.total_episodes = total_episodes
        self._q_table: dict[str, dict[int, float]] = {}
        self._current_state: str | None = None
        self._current_episode: int = 0

    def select_action(self, legal_actions: list[int], rng: np.random.Generator) -> int:
        """Select an action using epsilon-greedy policy based on current episode and strategy."""
        if not legal_actions:
            raise ValueError('legal_actions must not be empty')
        epsilon = self._compute_epsilon()
        if rng.random() < epsilon:
            return int(rng.choice(legal_actions))
        if self._current_state is None:
            return legal_actions[0]
        state_q_values = self._q_table.get(self._current_state, {})
        if not state_q_values:
            return legal_actions[0]
        best_action = legal_actions[0]
        best_q_value = float('-inf')
        for action in legal_actions:
            q_value = state_q_values.get(action, 0.0)
            if q_value > best_q_value:
                best_q_value = q_value
                best_action = action
        return best_action

    def set_current_state(self, state_key: str) -> None:
        """Set the agent's internal current-state field to the given state_key string so that select_action can look up Q-values for the epsilon-greedy decision. The state_key must be a string of length 9, consistent with the key format produced by TicTacToeGame.state_key(). This method is called by the trainer before each call to select_action during an episode."""
        self._current_state = state_key

    def update(self, state_key: str, action: int, reward: float, next_state_key: str, next_legal_actions: list[int]) -> None:
        """Perform a Q-learning Bellman update: Q(s,a) ← Q(s,a) + alpha * [reward + gamma * max_a' Q(s',a') - Q(s,a)], where s = state_key, a = action, s' = next_state_key. If next_legal_actions is empty (terminal state), the max Q-value term is 0. Q-values for unseen (state, action) pairs are initialised to 0.0 on first access. After the update, set the agent's internal current-state field to next_state_key (for the next select_action call). The state_key and next_state_key strings must be valid keys as produced by TicTacToeGame.state_key(). The action must be an int in legal_actions of the respective state. This method mutates the Q-table in place and returns None."""
        if state_key not in self._q_table:
            self._q_table[state_key] = {}
        current_q = self._q_table[state_key].get(action, 0.0)
        if next_legal_actions:
            next_state_q_values = self._q_table.get(next_state_key, {})
            if next_state_q_values:
                max_next_q = max((next_state_q_values.get(a, 0.0) for a in next_legal_actions))
            else:
                max_next_q = 0.0
        else:
            max_next_q = 0.0
        new_q = current_q + self.alpha * (reward + self.gamma * max_next_q - current_q)
        self._q_table[state_key][action] = new_q
        self._current_state = next_state_key

    def q_table(self) -> dict:
        """Return a reference to the internal Q-table dictionary. The dictionary maps state_key (str) to an inner dictionary that maps action (int) to Q-value (float). Each inner dictionary contains only the actions that have been visited at least once. Returns an empty dict if no updates have been performed. The returned dict is the actual internal object (not a copy); mutating it will affect the agent."""
        return self._q_table

    def set_episode(self, episode: int) -> None:
        """Set the current episode index (0-based) used by the epsilon-greedy strategy to compute the current exploration rate. For 'constant' strategy, the episode value does not affect epsilon. For 'exponential_decay', epsilon = max(epsilon_min, decay_rate^episode). For 'linear_decay', epsilon = max(epsilon_min, initial_epsilon - slope * episode). The trainer calls this at the beginning of each episode before any select_action calls. epsilon_min is an internal private constant set to 0.01."""
        self._current_episode = episode

    def _compute_epsilon(self) -> float:
        """Compute current epsilon value based on strategy and episode progress."""
        _EPSILON_MIN = 0.01
        if self.epsilon_strategy == 'constant':
            return 0.1
        if self.epsilon_strategy == 'exponential_decay':
            _INITIAL_EPSILON = 1.0
            decay_rate = _EPSILON_MIN ** (1.0 / max(self.total_episodes, 1))
            return max(_EPSILON_MIN, decay_rate ** self._current_episode)
        if self.epsilon_strategy == 'linear_decay':
            _INITIAL_EPSILON = 1.0
            slope = (_INITIAL_EPSILON - _EPSILON_MIN) / max(self.total_episodes, 1)
            return max(_EPSILON_MIN, _INITIAL_EPSILON - slope * self._current_episode)
        return _EPSILON_MIN
