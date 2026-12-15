"""Implements the tabular Q-Learning agent with configurable exploration strategies (fixed-epsilon, linearly decaying epsilon, optimistic initialization) and the Q-table update rule."""
import numpy as np
from parameters import ALPHA, GAMMA, EPSILON_FIXED_VALUES, EPSILON_DECAY_START, EPSILON_DECAY_END, EPSILON_OPTIMISTIC_INIT, TRAINING_EPISODES, EXPLORATION_STRATEGIES
from tic_tac_toe import EMPTY, BOARD_SIZE
INITIAL_Q_VALUE: float = 0.0

class QLearningAgent:
    """Tabular Q-Learning agent for Tic-Tac-Toe with configurable exploration strategy (fixed-epsilon, linearly decaying epsilon, or optimistic initialization) and standard off-policy Q-table update."""
    q_table: dict[tuple[tuple[int, ...], int], float]

    def __init__(self, strategy: str, seed: int=0) -> None:
        """Initializes the Q-Learning agent.

    Args:
        strategy: Exploration strategy name.
        seed: Seed for numpy random number generator.
    """
        if strategy not in EXPLORATION_STRATEGIES:
            raise ValueError(f'Invalid strategy: {strategy}. Must be one of {EXPLORATION_STRATEGIES}')
        self.strategy = strategy
        self.rng = np.random.default_rng(seed)
        self.q_table: dict[tuple[tuple[int, ...], int], float] = {}
        if strategy == 'fixed_epsilon':
            self.current_epsilon: float = EPSILON_FIXED_VALUES[0]
        elif strategy == 'decaying_epsilon':
            self.current_epsilon: float = EPSILON_DECAY_START
            self.step_counter: int = 0
        else:
            self.current_epsilon: float = 0.0
        if strategy == 'optimistic_init':
            self.initial_q_value: float = EPSILON_OPTIMISTIC_INIT
        else:
            self.initial_q_value: float = INITIAL_Q_VALUE

    def select_action(self, observation: tuple[int, ...], current_player: int) -> int:
        """Selects an action using the configured epsilon-greedy policy.

Args:
    observation: Current board state (tuple of 9 ints).
    current_player: PLAYER_X or PLAYER_O.

Returns:
    A legal action as an integer in 0..8.
"""
        legal_moves = [i for i in range(BOARD_SIZE) if observation[i] == EMPTY]
        if not legal_moves:
            raise RuntimeError('No legal moves available for the given observation.')
        if self.strategy == 'decaying_epsilon':
            self.step_counter += 1
            progress = min(1.0, self.step_counter / TRAINING_EPISODES)
            self.current_epsilon = EPSILON_DECAY_START + progress * (EPSILON_DECAY_END - EPSILON_DECAY_START)
        if self.rng.random() < self.current_epsilon:
            return int(legal_moves[self.rng.integers(len(legal_moves))])
        q_values = {a: self.q_table.get((observation, a), self.initial_q_value) for a in legal_moves}
        max_q = max(q_values.values())
        best_action = min((a for a in legal_moves if q_values[a] == max_q))
        return best_action

    def update(self, observation: tuple[int, ...], action: int, reward: float, next_observation: tuple[int, ...], done: bool) -> None:
        """Performs the Q-Learning update Q(s,a) <- Q(s,a) + ALPHA * (reward + GAMMA * max_a' Q(s',a') - Q(s,a)).

Args:
    observation: The state before the action (tuple of 9 ints).
    action: The taken integer move (0-8).
    reward: The received float reward.
    next_observation: The resulting board state (tuple of 9 ints).
    done: Whether the episode has ended.
"""
        current_q = self.q_table.get((observation, action), self.initial_q_value)
        if done:
            max_next_q: float = 0.0
        else:
            max_next_q = self.initial_q_value
            for i in range(BOARD_SIZE):
                if next_observation[i] == EMPTY:
                    q_val = self.q_table.get((next_observation, i), self.initial_q_value)
                    if q_val > max_next_q:
                        max_next_q = q_val
        target: float = reward + GAMMA * max_next_q
        new_q: float = current_q + ALPHA * (target - current_q)
        self.q_table[observation, action] = new_q

    def get_q_values(self) -> dict[tuple[tuple[int, ...], int], float]:
        """Returns a copy of the internal Q-table as a dictionary.

        Returns:
            Shallow copy of the Q-table; empty dict if no Q-values learned yet.
        """
        return dict(self.q_table)
