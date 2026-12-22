"""Implements the RandomizedQ baseline agent — a Q-Learning agent with fixed epsilon=1 (pure random exploration) as described in miskaladinc2026reversedq, serving as the reference method for comparison."""
import random
from typing import Callable
BASELINE_EPSILON: float = 1.0
BASELINE_LEARNING_RATE: float = 0.1
BASELINE_GAMMA: float = 0.99
DEFAULT_SEED: int = 0

class RandomizedQAgent:
    """Q-Learning agent with uniform-random exploration (epsilon=1), reproducing the RandomizedQ baseline from miskaladinc2026reversedq. Uses a fixed learning rate of BASELINE_LEARNING_RATE and discount factor of BASELINE_GAMMA. During training, select_action always picks a uniformly random action from the provided valid_actions list. During evaluation, greedy_policy returns the action with the highest Q-value among the provided valid_actions; ties are broken by selecting the action with the smallest integer index. The Q-table is a dictionary keyed by state (hashable, e.g. tuple of nine ints) mapping to a dictionary keyed by action index (int) with float Q-values initialized to 0.0 on first encounter."""
    q_table: dict
    learning_rate: float
    gamma: float
    epsilon: float

    def __init__(self, learning_rate: float=BASELINE_LEARNING_RATE, gamma: float=BASELINE_GAMMA, seed: int=DEFAULT_SEED) -> None:
        """Initializes the agent with the given learning rate and discount factor. The exploration rate is fixed at BASELINE_EPSILON (1.0). Stores seed in an internal random.Random instance for reproducible random action selection. Creates an empty Q-table. Calling __init__ does not pre-populate the Q-table; states are added lazily on first encounter."""
        self.learning_rate = learning_rate
        self.gamma = gamma
        self.epsilon = BASELINE_EPSILON
        self._rng = random.Random(seed)
        self.q_table: dict = {}

    def reset(self) -> None:
        """Resets the Q-table to an empty dictionary, clearing all learned Q-values. Does not reset the RNG state or hyperparameters. After reset, the agent behaves as freshly initialized with respect to the Q-table. Calling reset on a fresh agent is a no-op (the table is already empty)."""
        self.q_table = {}

    def select_action(self, state: tuple, valid_actions: list[int]) -> int:
        """Selects an action uniformly at random from the provided valid_actions list, ignoring the Q-table entirely (epsilon=1 pure exploration).

        valid_actions is a list of integer action indices representing the actions available in the given state.
        Returns a single int chosen uniformly from valid_actions using the internal RNG.
        If valid_actions is empty, raises a RuntimeError because no valid action exists.
        Two calls with the same seed and same sequence of states and valid_actions produce the same action choices.
        """
        if not valid_actions:
            raise RuntimeError('No valid action: valid_actions is empty.')
        return self._rng.choice(valid_actions)

    def update(self, state: tuple, action: int, reward: float, next_state: tuple, done: bool) -> None:
        """Performs the standard Q-Learning update: Q(s,a) += learning_rate * (target - Q(s,a)).

        If done is True, the target is simply reward with no bootstrap term.
        If done is False, the target is reward + gamma * max over all integer action indices 0 through 8
        (where 9 is the number of actions for a 9-cell board) of Q(s', a'), defaulting any unseen Q-value to 0.0.
        Ensures state, action, and next_state are present in the Q-table, initializing unseen Q-values to 0.0.
        After the call, the Q-table contains entries for both state and next_state.
        """
        _NUM_ACTIONS = 9
        if state not in self.q_table:
            self.q_table[state] = {}
        if action not in self.q_table[state]:
            self.q_table[state][action] = 0.0
        if done:
            target = reward
        else:
            if next_state not in self.q_table:
                self.q_table[next_state] = {}
            for a in range(_NUM_ACTIONS):
                if a not in self.q_table[next_state]:
                    self.q_table[next_state][a] = 0.0
            max_q_next = max((self.q_table[next_state][a] for a in range(_NUM_ACTIONS)))
            target = reward + self.gamma * max_q_next
        old_q = self.q_table[state][action]
        self.q_table[state][action] = old_q + self.learning_rate * (target - old_q)

    def greedy_policy(self, state: tuple, valid_actions: list[int]) -> int:
        """Returns the action from valid_actions that has the highest Q-value in the Q-table.

        valid_actions is a list of integer action indices representing the actions available in the given state.
        If multiple actions share the highest Q-value, the one with the smallest integer index is returned.
        If the state is not yet in the Q-table, all Q-values are treated as 0.0, so the smallest-index action is returned.
        Raises a RuntimeError if valid_actions is empty because no valid action exists.
        """
        if not valid_actions:
            raise RuntimeError('No valid action: valid_actions is empty.')
        if state not in self.q_table:
            return min(valid_actions)
        state_q = self.q_table[state]
        best_action = min(valid_actions)
        best_q = state_q.get(best_action, 0.0)
        for action in sorted(valid_actions):
            q_val = state_q.get(action, 0.0)
            if q_val > best_q:
                best_q = q_val
                best_action = action
        return best_action

    def greedy_policy_fn(self) -> Callable[[tuple, list[int]], int]:
        """Returns a closure with signature (state: tuple, valid_actions: list[int]) -> int that calls self.greedy_policy internally with the provided valid_actions.

        The returned callable shares the agent's Q-table state, so it reflects any updates made to the agent after the closure was created.
        The caller must not invoke the returned callable with an empty valid_actions list (it will raise RuntimeError propagated from greedy_policy).
        """

        def _policy(state: tuple, valid_actions: list[int]) -> int:
            return self.greedy_policy(state, valid_actions)
        return _policy
