"""Implements a tabular Q-learning agent with configurable Q-value initialization strategies, epsilon-greedy exploration schedules (fixed or linear decay), and the standard off-policy update rule for finite-state environments."""
from parameters import LEARNING_RATE, DISCOUNT_FACTOR, INIT_LEVELS, EPSILON_SCHEDULE_LEVELS, LABELS
OPTIMISTIC_INIT_VALUE: float = 5.0
LINEAR_DECAY_START: float = 1.0
LINEAR_DECAY_END: float = 0.01
LINEAR_DECAY_EPISODES: int = 1000
DEFAULT_EPSILON: float = 0.1

class QLearningAgent:
    """Tabular Q-learning agent that maintains a dictionary of Q-values keyed by (state, action) pairs, supports three initialization strategies (zeros, optimistic, depth_based), and selects actions via an epsilon-greedy policy with either a fixed or linearly decaying exploration rate."""
    q_table: dict
    learning_rate: float
    discount_factor: float
    init_level: str
    seed: int
    epsilon: float

    def __init__(self, init_level: str, learning_rate: float, discount_factor: float, epsilon: float, seed: int) -> None:
        """Initializes the Q-learning agent with the given configuration."""
        import random
        if init_level not in INIT_LEVELS:
            raise ValueError(f'init_level must be one of {INIT_LEVELS}, got {init_level!r}')
        if not 0.0 < learning_rate <= 1.0:
            raise ValueError(f'learning_rate must be in (0, 1], got {learning_rate}')
        if not 0.0 <= discount_factor <= 1.0:
            raise ValueError(f'discount_factor must be in [0, 1], got {discount_factor}')
        if not 0.0 <= epsilon <= 1.0:
            raise ValueError(f'epsilon must be in [0, 1], got {epsilon}')
        self.init_level: str = init_level
        self.learning_rate: float = learning_rate
        self.discount_factor: float = discount_factor
        self.epsilon: float = epsilon
        self.seed: int = seed
        self.q_table: dict = {}
        self._current_state: str | None = None
        self._rng = random.Random(seed)
        self._schedule_type: str = 'fixed'
        self._schedule_epsilon: float = epsilon
        self._linear_decay_total_steps: int = LINEAR_DECAY_EPISODES
        self._linear_decay_start: float = LINEAR_DECAY_START
        self._linear_decay_end: float = LINEAR_DECAY_END

    def select_action(self, legal_actions: list, current_epsilon: float) -> int:
        """Selects an action from legal_actions using the epsilon-greedy policy with the given exploration rate. With probability current_epsilon, selects uniformly at random among legal_actions. Otherwise (probability 1 - current_epsilon), selects the action with the highest Q-value for the current state; ties are broken by choosing the action with the smallest integer key (deterministic tie-breaking). The current state is tracked internally via update() calls; if no state has been set yet (first call before any update), returns a random legal action. legal_actions must be a non-empty list of integer action indices. Returns the chosen action as an int. Deterministic when the internal RNG state is controlled by seed and current_epsilon is the same across calls."""
        if self._rng.random() < current_epsilon:
            return self._rng.choice(legal_actions)
        if self._current_state is None:
            return self._rng.choice(legal_actions)
        best_action: int = min(legal_actions)
        best_value: float = -float('inf')
        for action in sorted(legal_actions):
            q_val = self.q_table.get((self._current_state, action), 0.0)
            if q_val > best_value:
                best_value = q_val
                best_action = action
        return best_action

    def set_state(self, state: str) -> None:
        """Sets the current state of the environment so that select_action can use it for Q-value lookup.

    state is the string encoding returned by TicTacToeGame.encode_state().
    Must be called before each call to select_action within an episode to keep
    the agent in sync with the environment.
    """
        self._current_state = state

    def update(self, state: str, action: int, next_state: str, reward: float, done: bool) -> None:
        """Performs the standard Q-learning update: Q(s,a) <- Q(s,a) + learning_rate * (reward + discount_factor * max_a' Q(s',a') - Q(s,a)). If done is True, the target is simply reward (no bootstrapping). If the (state, action) pair or any next-state entries do not yet exist in q_table, they are created using the initialization rule matching self.init_level. reward is a float (typically +1, -1, or 0). done indicates whether next_state is terminal. This method mutates q_table in place and returns None."""
        if (state, action) in self.q_table:
            current_q = self.q_table[state, action]
        else:
            current_q = self._get_default_q_value(state)
        if done:
            target = reward
        else:
            next_q_values = self._get_next_q_values(next_state)
            if next_q_values:
                max_next_q = max(next_q_values.values())
            else:
                max_next_q = self._get_default_q_value(next_state)
            target = reward + self.discount_factor * max_next_q
        self.q_table[state, action] = current_q + self.learning_rate * (target - current_q)

    def get_state_value(self, state: str) -> float:
        """Returns the estimated value of state, computed as the maximum Q-value over all actions recorded in q_table for that state. If the state has no entries in q_table, returns the default value determined by init_level: 0.0 for 'zeros', OPTIMISTIC_INIT_VALUE for 'optimistic', and a depth-based heuristic for 'depth_based'. The return type is float."""
        q_values = self._get_next_q_values(state)
        if q_values:
            return float(max(q_values.values()))
        if self.init_level == 'zeros':
            return 0.0
        if self.init_level == 'optimistic':
            return OPTIMISTIC_INIT_VALUE
        return self._depth_based_value(state)

    def set_schedule(self, schedule_level: str, total_steps: int) -> None:
        """Configures the epsilon schedule for the agent. schedule_level must be one of the names in EPSILON_SCHEDULE_LEVELS (e.g. 'fixed_0.05', 'fixed_0.1', 'fixed_0.2', 'linear_decay'). For fixed schedules, epsilon is set to the corresponding constant value and remains unchanged. For 'linear_decay', epsilon decreases linearly from LINEAR_DECAY_START to LINEAR_DECAY_END over total_steps training steps. total_steps is the expected total number of select_action calls during training; the agent computes the per-step decrement internally. After calling this method, the epsilon attribute reflects the initial value; callers should use get_current_epsilon(step) to obtain the correct value at each step for linear decay. Returns None."""
        matched = None
        for name, value in EPSILON_SCHEDULE_LEVELS:
            if name == schedule_level:
                matched = (name, value)
                break
        if matched is None:
            raise ValueError(f'schedule_level must be one of {[e[0] for e in EPSILON_SCHEDULE_LEVELS]}, got {schedule_level!r}')
        name, fixed_value = matched
        if name == 'linear_decay':
            self._schedule_type = 'linear_decay'
            self._linear_decay_total_steps = total_steps
            self._linear_decay_start = LINEAR_DECAY_START
            self._linear_decay_end = LINEAR_DECAY_END
            self.epsilon = LINEAR_DECAY_START
            self._schedule_epsilon = LINEAR_DECAY_START
        else:
            self._schedule_type = 'fixed'
            assert fixed_value is not None
            self.epsilon = fixed_value
            self._schedule_epsilon = fixed_value

    def get_current_epsilon(self, step: int) -> float:
        """Returns the exploration rate epsilon to use at the given training step. For fixed schedules, always returns the constant epsilon regardless of step. For linear_decay, returns a value linearly interpolated between LINEAR_DECAY_START (at step 0) and LINEAR_DECAY_END (at step equal to the total_steps passed to set_schedule), clamped to [LINEAR_DECAY_END, LINEAR_DECAY_START] outside that range. The returned value is a float in [0, 1]."""
        if self._schedule_type == 'fixed':
            return self._schedule_epsilon
        if self._linear_decay_total_steps <= 0:
            return self._linear_decay_end
        fraction = step / self._linear_decay_total_steps
        epsilon = self._linear_decay_start + fraction * (self._linear_decay_end - self._linear_decay_start)
        return max(self._linear_decay_end, min(self._linear_decay_start, epsilon))

    def _get_next_q_values(self, state: str) -> dict:
        """Returns a dictionary of all recorded (action, q_value) pairs for the given state."""
        return {action: q_val for (s, action), q_val in self.q_table.items() if s == state}

    def _depth_based_value(self, state: str) -> float:
        """Returns a depth-based heuristic value for an unseen state.

Counts the number of empty cells ('0') in the state string (9 cells).
The bonus is proportional to the number of empty cells, giving higher
initial value to less-developed positions (more exploration potential).
Scaled by DEPTH_HEURISTIC_SCALE from parameters.
Returns a float representing the estimated value.
"""
        from parameters import DEPTH_HEURISTIC_SCALE
        empty_count = state.count('0')
        return empty_count * DEPTH_HEURISTIC_SCALE

    def _get_default_q_value(self, state: str) -> float:
        """Returns the default Q-value for an unseen (state, action) pair based on the initialization strategy."""
        if self.init_level == 'zeros':
            return 0.0
        if self.init_level == 'optimistic':
            return OPTIMISTIC_INIT_VALUE
        return self._depth_based_value(state)
