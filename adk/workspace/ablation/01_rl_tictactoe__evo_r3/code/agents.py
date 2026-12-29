"""Defines the Q-Learning agent with epsilon-greedy action selection and configurable decay schedules (none, linear, exponential, step), and the RandomAgent baseline opponent."""
import math
import numpy as np
from parameters import DECAY_TOTAL_EPISODES, LEARNING_RATE, DISCOUNT_FACTOR, TRAINING_EPISODES
_DECAY_EXP_RATE: float = 3.0
_DECAY_EXP_FLOOR: float = 0.001
_STEP_DIVISOR: int = 2
_STEP_FRACTION: float = 0.1

class QLearningAgent:
    """Tabular Q-Learning agent with epsilon-greedy exploration and a configurable decay schedule for the exploration rate epsilon over the course of training."""
    rng: 'np.random.RandomState'
    q_table: dict[str, dict[int, float]]
    learning_rate: float
    discount_factor: float
    epsilon_initial: float
    epsilon_current: float
    decay_schedule: str

    def __init__(self, epsilon_initial: float, decay_schedule: str, seed: int) -> None:
        """Initialises the Q-table as an empty dict (keyed by state string, value is a dict mapping action int to Q-value float defaulting to 0.0), stores the learning rate (from parameters.LEARNING_RATE), discount factor (from parameters.DISCOUNT_FACTOR), initial epsilon, decay schedule name (one of 'none', 'linear', 'exponential', 'step' as listed in parameters.DECAY_SCHEDULE_LEVELS), and computes the initial epsilon_current equal to epsilon_initial. A numpy RandomState is created from seed; two constructions with identical arguments produce identical action sequences given the same legal-move inputs. epsilon_current is updated externally by the trainer each training episode via _update_epsilon; it is never modified inside select_action or update."""
        self.q_table: dict[str, dict[int, float]] = {}
        self.learning_rate: float = LEARNING_RATE
        self.discount_factor: float = DISCOUNT_FACTOR
        self.epsilon_initial: float = epsilon_initial
        self.epsilon_current: float = epsilon_initial
        self.decay_schedule: str = decay_schedule
        self.rng: np.random.RandomState = np.random.RandomState(seed)

    def select_action(self, legal_moves: list[int], epsilon: float, state_key: str) -> int:
        """Chooses an action from legal_moves using the epsilon-greedy strategy.

    With probability epsilon, returns a uniformly random element from legal_moves (exploration).
    With probability 1-epsilon, returns the action with the highest Q-value (exploitation);
    ties are broken by choosing the action with the lowest int value. If no Q-table entry
    exists for state_key, every legal action has Q-value 0.0 and the smallest move is selected.

    Args:
        legal_moves: Non-empty list of legal action indices.
        epsilon: Probability of taking a random (exploratory) action.
        state_key: String key identifying the current board state.

    Returns:
        A single action chosen from legal_moves.
        """
        if self.rng.random() < epsilon:
            return self.rng.choice(legal_moves)
        state_q = self.q_table.get(state_key, {})
        return min(legal_moves, key=lambda a: (-state_q.get(a, 0.0), a))

    def update(self, state_key: str, action: int, reward: int, next_state_key: str) -> None:
        """Performs a single Q-value update using the Bellman equation: Q(s,a) <- Q(s,a) + learning_rate * (reward + discount_factor * max_a' Q(s',a') - Q(s,a)). The state_key and next_state_key parameters are string keys identifying the current and next board states, as produced by TicTacToe.state_key(). If q_table has no entry for next_state_key (terminal or unseen), the max over next-state Q-values is 0.0. New (state_key, action) pairs are added with default Q-value 0.0 before the update. reward is an int: +1 for win, -1 for loss, 0 for draw or intermediate step."""
        if state_key not in self.q_table:
            self.q_table[state_key] = {}
        if action not in self.q_table[state_key]:
            self.q_table[state_key][action] = 0.0
        current_q = self.q_table[state_key][action]
        if next_state_key in self.q_table and self.q_table[next_state_key]:
            max_next_q = max(self.q_table[next_state_key].values())
        else:
            max_next_q = 0.0
        new_q = current_q + self.learning_rate * (reward + self.discount_factor * max_next_q - current_q)
        self.q_table[state_key][action] = new_q

    def _update_epsilon(self, episode: int) -> None:
        """Updates the internal epsilon_current based on the current episode index (0-based) and the decay_schedule, using max(TRAINING_EPISODES, DECAY_TOTAL_EPISODES) as the denominator so decay spans the full training budget. For 'none': epsilon_current remains epsilon_initial for all episodes. For 'linear': epsilon_current = epsilon_initial * max(0.0, 1.0 - episode / denom). For 'exponential': epsilon_current = epsilon_initial * exp(-_DECAY_EXP_RATE * episode / denom), clamped to at least _DECAY_EXP_FLOOR to maintain minimal exploration. For 'step': epsilon_current is epsilon_initial for episodes in [0, denom // _STEP_DIVISOR), and epsilon_initial * _STEP_FRACTION for episodes >= denom // _STEP_DIVISOR. The trainer is responsible for calling this method once per training episode before select_action."""
        denom: int = max(TRAINING_EPISODES, DECAY_TOTAL_EPISODES)
        if self.decay_schedule == 'none':
            self.epsilon_current = self.epsilon_initial
        elif self.decay_schedule == 'linear':
            progress = episode / denom
            self.epsilon_current = self.epsilon_initial * max(0.0, 1.0 - progress)
        elif self.decay_schedule == 'exponential':
            clamped = max(self.epsilon_initial * math.exp(-_DECAY_EXP_RATE * episode / denom), _DECAY_EXP_FLOOR)
            self.epsilon_current = clamped
        elif self.decay_schedule == 'step':
            midpoint = denom // _STEP_DIVISOR
            if episode < midpoint:
                self.epsilon_current = self.epsilon_initial
            else:
                self.epsilon_current = self.epsilon_initial * _STEP_FRACTION
        else:
            raise ValueError(f'Unknown decay schedule: {self.decay_schedule}')

class RandomAgent:
    """Baseline agent that selects uniformly at random among legal moves, used as the opponent during training and as a baseline for evaluation."""

    def select_action(self, legal_moves: list[int], rng: np.random.RandomState) -> int:
        """Returns a uniformly random element from legal_moves using the provided numpy RandomState.

    Args:
        legal_moves: Non-empty list of legal action indices.
        rng: numpy RandomState instance for reproducibility.

    Returns:
        A single uniformly chosen action from legal_moves.
        """
        return int(rng.choice(legal_moves))
