"""Implements a tabular Q-learning agent with configurable learning rate, discount factor, and fixed or dynamic epsilon-greedy exploration strategy."""
from parameters import EPSILON_START, EPSILON_END, DEFAULT_ALPHA, DEFAULT_GAMMA, TRAINING_EPISODES
EPSILON_FIXED_0_1: float = 0.1
EPSILON_FIXED_0_2: float = 0.2

class QLearningAgent:
    """Tabular Q-learning agent with configurable learning rate alpha, discount factor gamma, and epsilon-greedy exploration strategy (fixed or dynamic). Maintains an internal Q-table and updates it via the Bellman equation. Supports training (epsilon-greedy exploration) and evaluation (greedy exploitation) modes."""
    alpha: float
    gamma: float
    epsilon_strategy: str
    training_episodes: int
    q_table: dict[tuple[int, ...], dict[int, float]]
    episode_count: int

    def __init__(self, alpha: float=DEFAULT_ALPHA, gamma: float=DEFAULT_GAMMA, epsilon_strategy: str='dynamic', training_episodes: int=TRAINING_EPISODES) -> None:
        """Initialises the agent with the given hyperparameters. alpha is the learning rate in (0, 1]. gamma is the discount factor in [0, 1]. epsilon_strategy is one of 'fixed_0.1', 'fixed_0.2', or 'dynamic': the first two use a constant epsilon (0.1 or 0.2 respectively), the third linearly decays epsilon from EPSILON_START to EPSILON_END over the course of training_episodes episodes. training_episodes is the total number of planned training episodes, used as the denominator for dynamic epsilon decay. Raises ValueError if epsilon_strategy is not one of the three recognised strings. Creates an empty Q-table and initialises the internal episode counter to zero. The Q-table maps state-action pairs (tuple, int) to float Q-values; all Q-values start at 0.0."""
        valid_strategies = ('fixed_0.1', 'fixed_0.2', 'dynamic')
        if epsilon_strategy not in valid_strategies:
            raise ValueError(f"epsilon_strategy must be one of {valid_strategies}, got '{epsilon_strategy}'")
        self.alpha: float = alpha
        self.gamma: float = gamma
        self.epsilon_strategy: str = epsilon_strategy
        self.training_episodes: int = training_episodes
        self.q_table: dict[tuple[int, ...], dict[int, float]] = {}
        self.episode_count: int = 0

    def reset(self) -> None:
        """Clears the Q-table and resets the internal episode counter to zero. Called at the start of a new training run. After reset, the agent behaves as freshly constructed: all Q-values are 0.0 and the epsilon (if dynamic) restarts from EPSILON_START. Does not affect alpha, gamma, epsilon_strategy, or training_episodes."""
        self.q_table = {}
        self.episode_count = 0

    def select_action(self, state: tuple, legal_actions: list[int], training: bool) -> int:
        """Selects an action using epsilon-greedy policy over legal_actions. When training is True, explores with probability epsilon (epsilon-greedy: with probability epsilon, select a uniformly random action from legal_actions; otherwise select the action with the highest Q-value in the Q-table for the given state). When training is False, acts greedily (selects the action with the highest Q-value). For the dynamic epsilon strategy, epsilon is computed as EPSILON_START - (EPSILON_START - EPSILON_END) * (episode_count / self.training_episodes), clamped to [EPSILON_END, EPSILON_START]. When all Q-values for a state are zero (unvisited state), the first element of legal_actions is chosen as a deterministic tie-break. Raises ValueError if legal_actions is empty. Returns an integer action from legal_actions."""
        import random
        if not legal_actions:
            raise ValueError('legal_actions must not be empty')
        epsilon = self._compute_epsilon()
        if training and random.random() < epsilon:
            return random.choice(legal_actions)
        state_q = self.q_table.get(state, {})
        return max(legal_actions, key=lambda a: state_q.get(a, 0.0))

    def increment_episode(self) -> None:
        """Increments the internal episode counter by one. Called by the trainer at the end of each training episode. Used by the dynamic epsilon strategy to compute the current exploration rate. Has no effect on fixed epsilon strategies. Safe to call any number of times."""
        self.episode_count += 1

    def update(self, state: tuple, action: int, reward: float, next_state: tuple, done: bool) -> None:
        """Updates the Q-table using the Bellman equation: Q(s, a) <- Q(s, a) + alpha * (reward + gamma * max_a' Q(next_state, a') - Q(s, a)). If done is True, the max over next_state Q-values is treated as 0 (terminal state, no future reward). If done is False and next_state has no Q-value entries yet, the max is 0.0 (pessimistic initialisation). Reward is +1.0 for a win, 0.0 for a draw, -1.0 for a loss, as experienced by this agent's player role. Missing Q-table entries for unseen state-action pairs are initialised to 0.0 before the update. Modifies the internal Q-table in place."""
        if state not in self.q_table:
            self.q_table[state] = {}
        if action not in self.q_table[state]:
            self.q_table[state][action] = 0.0
        if done:
            max_next_q = 0.0
        else:
            next_q = self.q_table.get(next_state, {})
            max_next_q = max(next_q.values()) if next_q else 0.0
        current_q = self.q_table[state][action]
        target = reward + self.gamma * max_next_q
        self.q_table[state][action] = current_q + self.alpha * (target - current_q)

    def get_q_table(self) -> dict[tuple[int, ...], dict[int, float]]:
        """Returns a reference to the internal Q-table. The outer dict is keyed by state (a tuple of 9 integers, each 0 for empty, 1 for X, 2 for O). Each inner dict maps action index (int, 0-8 representing the cell position on the 3x3 board) to a float Q-value. Returns an empty dict if no updates have been performed. The returned dict is the live internal table, not a copy."""
        return self.q_table

    def _compute_epsilon(self) -> float:
        """Returns the current exploration rate based on the agent's epsilon strategy."""
        if self.epsilon_strategy == 'fixed_0.1':
            return EPSILON_FIXED_0_1
        elif self.epsilon_strategy == 'fixed_0.2':
            return EPSILON_FIXED_0_2
        else:
            epsilon = EPSILON_START - (EPSILON_START - EPSILON_END) * (self.episode_count / self.training_episodes)
            return max(EPSILON_END, min(EPSILON_START, epsilon))
