"""Implements a tabular Q-Learning agent for finite-state environments, managing the Q-table, epsilon-greedy action selection, and Q-value updates."""
import random
from typing import Dict, List
from academic_blueprint.parameters import LEARNING_RATE, DISCOUNT_FACTOR

class QLearningAgent:
    """Represents an agent that learns optimal actions in a finite-state environment using the tabular Q-Learning algorithm."""
    q_table: Dict[str, Dict[int, float]]
    learning_rate: float
    discount_factor: float

    def __init__(self, learning_rate: float=LEARNING_RATE, discount_factor: float=DISCOUNT_FACTOR) -> None:
        """Initializes the Q-Learning agent with hyperparameters."""
        self.learning_rate: float = learning_rate
        self.discount_factor: float = discount_factor
        self.q_table: Dict[str, Dict[int, float]] = {}

    def _get_valid_actions(self, state: str) -> List[int]:
        """Parses the state string to return a list of indices where the board cell is empty (space). Returns an empty list if the board is full."""
        return [i for i, c in enumerate(state) if c == ' ']

    def _initialize_state(self, state: str) -> None:
        """Adds a new state to the Q-table with entries for all valid actions set to zero."""
        valid_actions = self._get_valid_actions(state)
        self.q_table[state] = {action: 0.0 for action in valid_actions}

    def choose_action(self, state: str, epsilon: float) -> int:
        """Selects an action using epsilon-greedy. With probability epsilon, selects uniformly at random from valid actions. Otherwise, selects the valid action with the maximum Q-value. Returns -1 if no valid actions exist (board is full)."""
        if state not in self.q_table:
            self._initialize_state(state)
        valid_actions = self._get_valid_actions(state)
        if not valid_actions:
            return -1
        if random.random() < epsilon:
            return random.choice(valid_actions)
        q_values = self.q_table[state]
        max_q = max((q_values.get(a, 0.0) for a in valid_actions), default=0.0)
        best_actions = [a for a in valid_actions if q_values.get(a, 0.0) == max_q]
        return random.choice(best_actions)

    def update_q_table(self, state: str, action: int, reward: float, next_state: str, done: bool) -> None:
        """Updates the Q-value for the given state and action. Calculates target as reward + (gamma * max_next_q) if not done, else reward. Updates in-place. Initializes states if not present."""
        if state not in self.q_table:
            self._initialize_state(state)
        if next_state not in self.q_table:
            self._initialize_state(next_state)
        if action < 0:
            return
        if done:
            target = reward
        else:
            next_valid_actions = self._get_valid_actions(next_state)
            if next_valid_actions:
                next_max_q = max((self.q_table[next_state].get(a, 0.0) for a in next_valid_actions))
            else:
                next_max_q = 0.0
            target = reward + self.discount_factor * next_max_q
        current_q = self.q_table[state].get(action, 0.0)
        td_error = target - current_q
        self.q_table[state][action] = current_q + self.learning_rate * td_error
