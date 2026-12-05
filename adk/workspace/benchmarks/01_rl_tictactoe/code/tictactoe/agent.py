"""Implements a tabular Q-Learning agent with epsilon-greedy action selection and Q-table updates."""
import random
from tictactoe.parameters import LEARNING_RATE, DISCOUNT_FACTOR, EXPLORATION_RATE, EPSILON_DECAY, EPSILON_MIN, NUM_ACTIONS

class QLearningAgent:
    """A tabular Q-Learning agent that learns to play Tic-Tac-Toe using an epsilon-greedy policy and updates its Q-table based on game outcomes."""
    q_table: dict[str, list[float]]

    def __init__(self) -> None:
        """Initializes the Q-Learning agent with an empty Q-table and sets the initial exploration rate to the EXPLORATION_RATE parameter. The Q-table maps state strings to lists of Q-values for actions 0 through NUM_ACTIONS - 1."""
        self.q_table: dict[str, list[float]] = {}
        self._epsilon: float = EXPLORATION_RATE

    def choose_action(self, state: str, legal_moves: list[int]) -> int:
        """Selects an action using the epsilon-greedy strategy. With probability equal to the current epsilon (returned by epsilon()), it selects a uniformly random action from legal_moves. Otherwise, it selects the action from legal_moves that has the highest Q-value for the given state. Returns the chosen action as an integer. If legal_moves is empty, raises a ValueError."""
        if not legal_moves:
            raise ValueError('legal_moves must not be empty')
        if self.epsilon() < 1.0:
            if random.random() < self.epsilon():
                return random.choice(legal_moves)
        elif random.random() < self.epsilon():
            return random.choice(legal_moves)
        best_action = max(legal_moves, key=lambda m: self.q_table.get(state, [0.0] * NUM_ACTIONS)[m])
        return best_action

    def update(self, state: str, action: int, reward: float, next_state: str, done: bool) -> None:
        """Updates the Q-value for the state-action pair (state, action) using the Q-Learning update rule: Q(s, a) <- Q(s, a) + alpha * (r + gamma * max_a' Q(s', a') - Q(s, a)). If done is True, the future term is 0. If the state or next_state is new, it is added to the Q-table with initial Q-values of 0 for all NUM_ACTIONS actions. No return value."""
        if state not in self.q_table:
            self.q_table[state] = [0.0] * NUM_ACTIONS
        if not done and next_state not in self.q_table:
            self.q_table[next_state] = [0.0] * NUM_ACTIONS
        current_q = self.q_table[state][action]
        if done:
            target = reward
        else:
            max_next_q = max(self.q_table[next_state])
            target = reward + DISCOUNT_FACTOR * max_next_q
        self.q_table[state][action] = current_q + LEARNING_RATE * (target - current_q)

    def get_q_value(self, state: str, action: int) -> float:
        """Returns the current Q-value for the given state and action. If the state is not in the Q-table, returns 0.0. If the state is in the Q-table, returns the Q-value at index 'action' in the list for that state."""
        if state not in self.q_table:
            return 0.0
        return self.q_table[state][action]

    def epsilon(self) -> float:
        """Returns the current value of the exploration rate (epsilon) as a float."""
        return self._epsilon

    def decay_epsilon(self) -> None:
        """Decays the exploration rate (epsilon) by multiplying it with EPSILON_DECAY. If the resulting epsilon is less than EPSILON_MIN, it is set to EPSILON_MIN. No return value."""
        self._epsilon = max(self._epsilon * EPSILON_DECAY, EPSILON_MIN)
        if self._epsilon < EPSILON_MIN:
            self._epsilon = EPSILON_MIN
