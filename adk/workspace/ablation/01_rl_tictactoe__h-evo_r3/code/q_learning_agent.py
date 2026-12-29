"""Implements a tabular Q-Learning agent with configurable learning rate, discount factor, epsilon-greedy exploration, and an incrementally updated Q-table stored as a dictionary keyed by (state, action) pairs."""
import random

class QLearningAgent:
    """A tabular Q-Learning agent that maintains a Q-table as a dictionary mapping (state, action) pairs to estimated Q-values and selects actions via an epsilon-greedy strategy during training or purely greedily during evaluation. The agent is constructed with fixed hyperparameters (alpha, gamma, epsilon) and a seed; two calls with identical constructor arguments produce agents that select identical actions given the same legal moves, provided the Q-table state is also identical. Two independent random.Random streams are derived from the seed: one for epsilon-greedy exploration (used only when training=True) and one kept unused for potential caller determinism."""
    alpha: float
    gamma: float
    epsilon: float
    q_table: dict[tuple[tuple[int, ...], int], float]

    def __init__(self, alpha: float, gamma: float, epsilon: float, seed: int):
        """Constructs a QLearningAgent with the given hyperparameters and randomness seed.

        alpha is the learning rate in (0, 1], controlling how much newly observed reward
        information overrides existing Q-values. gamma is the discount factor in [0, 1],
        determining the weight of future rewards relative to immediate ones. epsilon is the
        exploration probability in [0, 1] used exclusively when select_action is called with
        training=True; during evaluation (training=False) the agent always acts greedily.
        seed initialises two independent random.Random streams: one for epsilon-greedy action
        selection and one reserved for caller-driven determinism. The Q-table (q_table) is
        initialised as an empty dictionary; all (state, action) Q-values are effectively 0.0
        until first visited. Stores alpha, gamma, epsilon, and seed as public attributes for
        external inspection. Initialises _current_state to an empty tuple.
        """
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.seed = seed
        self.q_table: dict[tuple[tuple[int, ...], int], float] = {}
        self._rng = random.Random(seed)
        self._eval_rng = random.Random(seed + 1)
        self._current_state: tuple = ()

    def select_action(self, legal_moves: list, training: bool, state: tuple=None) -> int:
        """Selects and returns a single action (int) from the provided legal_moves list.

    When state is provided (a flat tuple of 9 ints), uses that state as the key for
    Q-table lookup. When state is None, uses self._current_state. When training is True,
    applies the epsilon-greedy strategy: with probability self.epsilon returns a uniformly
    random action from the internal random.Random stream; otherwise returns the action with
    the highest Q-value among the legal moves for the given state (ties broken by lowest
    action index). When training is False, always returns the action with the highest Q-value
    for the given state (ties broken by lowest action index). For any action not yet in the
    Q-table, its Q-value is treated as 0.0. Raises ValueError if legal_moves is empty.
    Returns an int present in legal_moves.
    """
        if not legal_moves:
            raise ValueError('legal_moves must be non-empty')
        if training and self._rng.random() < self.epsilon:
            return self._rng.choice(legal_moves)
        lookup_state = state if state is not None else self._current_state
        q_values = [self.q_table.get((lookup_state, a), 0.0) for a in legal_moves]
        max_q = max(q_values)
        best_actions = [a for a, qv in zip(legal_moves, q_values) if qv == max_q]
        return min(best_actions)

    def update(self, state: tuple, action: int, reward: float, next_state: tuple, done: bool) -> None:
        """Performs a single Q-Learning update using the Bellman equation.

        When done is True:
            Q(s, a) <- Q(s, a) + alpha * [reward - Q(s, a)]
        When done is False:
            Q(s, a) <- Q(s, a) + alpha * [reward + gamma * max_a' Q(next_state, a') - Q(s, a)]

        state is the flat tuple of 9 ints representing the board before the transition.
        action is the int cell index that was taken. reward is the float received after
        the transition. next_state is the flat tuple of 9 ints after the transition.
        done is True if next_state is terminal. Missing Q-values are treated as 0.0.
        For the bootstrap max, iterates over all cell indices 0-8 and uses only those
        that are EMPTY on next_state as legal next actions. Modifies the Q-table in place;
        returns None. Sets self._current_state to next_state after the update.
        """
        from tic_tac_toe import EMPTY, N_CELLS
        current_q = self.q_table.get((state, action), 0.0)
        if done:
            target = reward
        else:
            legal = [i for i in range(N_CELLS) if next_state[i] == EMPTY]
            if legal:
                max_next_q = max((self.q_table.get((next_state, a), 0.0) for a in legal))
            else:
                max_next_q = 0.0
            target = reward + self.gamma * max_next_q
        self.q_table[state, action] = current_q + self.alpha * (target - current_q)
        self._current_state = next_state
