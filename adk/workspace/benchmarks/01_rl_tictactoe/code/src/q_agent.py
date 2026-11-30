"""Implements a tabular Q-Learning agent for Tic-Tac-Toe with epsilon-greedy action selection."""
import random
from typing import Optional
from academic_blueprint.parameters import LEARNING_RATE, DISCOUNT_FACTOR, EXPLORATION_START, EXPLORATION_MIN, EXPLORATION_DECAY

NUM_ACTIONS: int = 9

class QLearningAgent:
    """A tabular Q-Learning agent that learns state-action value estimates using tuple-based board representations."""
    q_table: dict[tuple[tuple[int, ...], int], float]
    epsilon: float

    def __init__(self, learning_rate: float = LEARNING_RATE, discount_factor: float = DISCOUNT_FACTOR, epsilon_start: float = EXPLORATION_START, epsilon_min: float = EXPLORATION_MIN, epsilon_decay: float = EXPLORATION_DECAY, seed: Optional[int] = None) -> None:
        """Initializes the agent with the given hyperparameters. Initializes q_table to an empty dictionary and epsilon to epsilon_start. If seed is provided, it seeds the internal random number generator to ensure reproducibility."""
        self.learning_rate: float = learning_rate
        self.discount_factor: float = discount_factor
        self.q_table: dict[tuple[tuple[int, ...], int], float] = {}
        self.epsilon: float = epsilon_start
        self.epsilon_min: float = epsilon_min
        self.epsilon_decay: float = epsilon_decay
        self.rng: random.Random = random.Random(seed)

    def choose_action(self, state: tuple[int, ...], available_actions: list[int]) -> int:
        """Selects an action using the epsilon-greedy policy. Returns an integer representing the chosen action index from available_actions. With probability (1 - epsilon), it selects the action with the highest Q-value for the given state. With probability epsilon, it selects a random action from available_actions. If the state is not in q_table, all actions are considered to have Q-value 0.0."""
        if not available_actions:
            raise ValueError('available_actions cannot be empty')
        if self.rng.random() < self.epsilon:
            return self.rng.choice(available_actions)
        best_action = available_actions[0]
        best_q = self.get_q_value(state, best_action)
        for action in available_actions[1:]:
            q_val = self.get_q_value(state, action)
            if q_val > best_q:
                best_q = q_val
                best_action = action
        return best_action

    def select_action(self, state: tuple[int, ...], valid_actions: list[int]) -> int:
        """Alias for choose_action to maintain compatibility with evaluation modules expecting select_action."""
        return self.choose_action(state, valid_actions)

    def update(self, state: tuple[int, ...], action: int, reward: float, next_state: tuple[int, ...], terminal: bool) -> None:
        """Updates the Q-value for the given state-action pair using the Q-Learning update rule. If terminal is True, the next state value is considered 0.0. If terminal is False, the next state value is the maximum Q-value for next_state among all possible actions. Modifies the internal q_table in place. If the state or next_state is not in q_table, it is added with the appropriate values."""
        current_q = self.get_q_value(state, action)
        if terminal:
            target = reward
        else:
            max_next_q = max((self.get_q_value(next_state, a) for a in range(NUM_ACTIONS)))
            target = reward + self.discount_factor * max_next_q
        new_q = current_q + self.learning_rate * (target - current_q)
        self.q_table[state, action] = new_q

    def decay_epsilon(self) -> None:
        """Decreases the agent's exploration rate (epsilon) by a factor of epsilon_decay. Updates the internal epsilon attribute, ensuring it does not fall below epsilon_min."""
        self.epsilon = max(self.epsilon * self.epsilon_decay, self.epsilon_min)

    def get_q_value(self, state: tuple[int, ...], action: int) -> float:
        """Returns the estimated Q-value for the given state and action. Returns 0.0 if the state or action is not yet in the q_table."""
        return self.q_table.get((state, action), 0.0)

    def reset_q_table(self) -> None:
        """Clears the q_table, resetting all learned values. Useful for reinitializing the agent without creating a new instance."""
        self.q_table.clear()
