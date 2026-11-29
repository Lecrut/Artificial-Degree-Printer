"""Implements the Tabular Q-Learning agent with epsilon-greedy exploration and utilities for policy derivation."""
from typing import List, Dict
import params
import random

class QLearningAgent:
    """Tabular Q-Learning agent that interacts with a Tic-Tac-Toe environment using an epsilon-greedy policy."""
    q_table: Dict[str, Dict[int, float]]
    alpha: float
    gamma: float
    board_size: int
    epsilon: float

    def __init__(self, board_size: int, alpha: float, gamma: float) -> None:
        """Initializes the Q-Learning agent. Stores `board_size` to define the action space (0 to board_size**2 - 1). Sets learning rate `alpha`, discount factor `gamma`. Initializes `epsilon` to 1.0 and an empty Q-table (`q_table`) where keys are state strings and values are dicts mapping actions to Q-values."""
        self.board_size = board_size
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon: float = params.EPSILON_START
        self.q_table: Dict[str, Dict[int, float]] = {}

    def set_epsilon(self, epsilon: float) -> None:
        """Updates the agent's current exploration rate. Used by the trainer to decay epsilon from `params.EPSILON_START` to `params.EPSILON_END` over the course of training."""
        self.epsilon = epsilon

    def act(self, state_key: str, valid_actions: List[int]) -> int:
        """Selects an action for the given state using the current epsilon-greedy policy. If a random number is less than `self.epsilon`, selects uniformly at random from `valid_actions`. Otherwise, selects the action with the highest Q-value among `valid_actions`; ties are broken by choosing the smallest action index. Returns the chosen integer action index."""
        if not valid_actions:
            return 0
        if random.random() < self.epsilon:
            return random.choice(valid_actions)
        q_values = self.get_q_values(state_key)
        best_val = -float('inf')
        best_action: int = min(valid_actions)
        for a in valid_actions:
            val = q_values.get(a, 0.0)
            if val > best_val:
                best_val = val
                best_action = a
            elif val == best_val:
                if a < best_action:
                    best_action = a
        return best_action

    def update(self, state_key: str, action: int, reward: float, next_state_key: str) -> None:
        """Updates the Q-value for the given state-action pair using the standard Q-Learning update rule: Q(s,a) = Q(s,a) + alpha * (reward + gamma * max(Q(next_s, a')) - Q(s,a)). Initializes entries in `q_table` for new states or missing actions with 0.0 if not present. Does not return anything."""
        if state_key not in self.q_table:
            self.q_table[state_key] = {}
        if action not in self.q_table[state_key]:
            self.q_table[state_key][action] = 0.0
        current_q = self.q_table[state_key][action]
        max_next_q = 0.0
        if next_state_key in self.q_table and self.q_table[next_state_key]:
            max_next_q = max(self.q_table[next_state_key].values())
        new_q = current_q + self.alpha * (reward + self.gamma * max_next_q - current_q)
        self.q_table[state_key][action] = new_q

    def get_q_values(self, state_key: str) -> Dict[int, float]:
        """Returns the Q-values for the **valid actions** corresponding to a specific state key as a dictionary mapping action indices (integers) to Q-value floats (floats). If the state key is not in the Q-table, returns a dictionary with values of 0.0 for all valid actions (indices 0 to `board_size**2 - 1`). Only returns entries for valid moves, avoiding ambiguity with invalid board positions."""
        if state_key in self.q_table:
            return dict(self.q_table[state_key])
        else:
            return {a: 0.0 for a in range(self.board_size ** 2)}

    def get_current_policy(self) -> Dict[str, int]:
        """Derives the current deterministic greedy policy from the Q-table. For each state in the Q-table, it selects the action with the maximum Q-value (breaking ties by choosing the smallest action index). Returns a dictionary mapping state keys to their chosen optimal actions."""
        policy: Dict[str, int] = {}
        for state_key, action_q_vals in self.q_table.items():
            if not action_q_vals:
                continue
            best_action: int | None = None
            best_val: float = -float('inf')
            for a, val in action_q_vals.items():
                if val > best_val:
                    best_val = val
                    best_action = a
                elif val == best_val:
                    if best_action is None or a < best_action:
                        best_action = a
            if best_action is not None:
                policy[state_key] = best_action
        return policy

    def get_normalized_q_values(self) -> float:
        """Computes and returns the global mean of normalized Q-values across the entire table as a single `float`. For each state, it computes the mean of its Q-values divided by the maximum absolute Q-value in the entire table (if non-zero). Returns 0.0 if the Q-table is empty or the maximum absolute value is 0."""
        if not self.q_table:
            return 0.0
        max_abs_q = 0.0
        for s_vals in self.q_table.values():
            for val in s_vals.values():
                abs_val = abs(val)
                if abs_val > max_abs_q:
                    max_abs_q = abs_val
        if max_abs_q == 0:
            return 0.0
        total_sum = 0.0
        state_count = len(self.q_table)
        for s_vals in self.q_table.values():
            if s_vals:
                total_sum += sum(s_vals.values()) / max_abs_q
        return total_sum / state_count
