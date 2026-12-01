"""Defines the tabular Q-Learning agent and a random baseline agent for Tic-Tac-Toe reinforcement learning experiments, with support for epsilon decay and learning curve logging."""
from __future__ import annotations
import random
from src.parameters import ALPHA, GAMMA, EPS_START, EPS_END, EPS_DECAY, EPS_THRESHOLD

class QLearningAgent:
    """A tabular Q-Learning agent that stores Q-values in a dictionary and learns via epsilon-greedy exploration."""
    q_table: dict[int, dict[int, float]]
    epsilon: float
    alpha: float
    gamma: float
    epsilon_history: list[float]

    def __init__(self, alpha: float, gamma: float, epsilon: float) -> None:
        """Initializes the agent with the given learning rate (alpha), discount factor (gamma), and initial exploration rate (epsilon). Sets up an empty Q-table and an empty list to track epsilon values."""
        self.q_table = {}
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_history = []

    def choose_action(self, state: int, valid_actions: list[int], greedy: bool) -> int:
        """Selects an action from the provided list of valid actions for the given state. If greedy is False, uses epsilon-greedy policy where a random action is chosen from valid_actions with probability equal to the current epsilon, and the action with the maximum Q-value (restricted to valid_actions) is chosen with probability 1 - epsilon. If greedy is True, always selects the action with the maximum Q-value among valid_actions (breaking ties arbitrarily). Returns an integer index from valid_actions. If valid_actions is empty, raises ValueError. Appends the current epsilon value to the epsilon_history list. Decreases epsilon after each call: if epsilon is greater than EPS_END, it is updated using the exponential decay formula epsilon * (1 - EPS_DECAY) and floored at EPS_END; otherwise it remains at EPS_END."""
        if not valid_actions:
            raise ValueError('valid_actions must not be empty')
        self.epsilon_history.append(self.epsilon)

        def _get_q(state: int, action: int) -> float:
            return self.q_table.get(state, {}).get(action, 0.0)
        if greedy:
            best_action = max(valid_actions, key=lambda a: _get_q(state, a))
            selected_action = best_action
        elif random.random() < self.epsilon:
            selected_action = random.choice(valid_actions)
        else:
            best_action = max(valid_actions, key=lambda a: _get_q(state, a))
            selected_action = best_action
        if self.epsilon > EPS_END:
            self.epsilon = max(self.epsilon * (1.0 - EPS_DECAY), EPS_END)
        else:
            self.epsilon = EPS_END
        return selected_action

    def update(self, state: int, action: int, reward: float, next_state: int, done: bool) -> None:
        """Updates the Q-value for the given state and action using the Q-learning update rule. If the episode is not done, targets the immediate reward plus the discount factor times the maximum Q-value of the next state (considering all actions, or 0 if the next state is unseen); if done, targets only the immediate reward. Handles unseen state-action pairs by initializing them to 0.0. The Q-table is updated in-place."""
        if state not in self.q_table:
            self.q_table[state] = {}
        current_q = self.q_table[state].get(action, 0.0)
        if done:
            target = reward
        else:
            next_q_values = self.q_table.get(next_state, {})
            if next_q_values:
                max_next_q = max(next_q_values.values())
            else:
                max_next_q = 0.0
            target = reward + self.gamma * max_next_q
        new_q = current_q + self.alpha * (target - current_q)
        self.q_table[state][action] = new_q

    def reset_epsilon(self) -> None:
        """Resets the agent's epsilon value to EPS_START and clears the epsilon_history list. Used to restart the exploration schedule for a new training phase."""
        self.epsilon = EPS_START
        self.epsilon_history.clear()

class RandomAgent:
    """A baseline agent that selects actions uniformly at random from valid moves."""

    def choose_action(self, state: int, valid_actions: list[int], greedy: bool) -> int:
        """Returns a random integer chosen uniformly from the provided list of valid_actions. The state and greedy parameters are accepted for interface compatibility with QLearningAgent but are ignored. If valid_actions is empty, raises ValueError. Two calls with the same inputs do not necessarily return the same result."""
        if not valid_actions:
            raise ValueError('valid_actions must not be empty')
        return random.choice(valid_actions)

    def update(self, state: int, action: int, reward: float, next_state: int, done: bool) -> None:
        """No-op method provided for interface compatibility with QLearningAgent. Accepts the arguments but performs no action."""
        pass
