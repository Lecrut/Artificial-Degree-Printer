"""Implements a tabular Q-Learning agent with epsilon-greedy exploration, Bellman Q-table updates, and training/evaluation mode switching."""
import numpy as np
from parameters import ALPHA, GAMMA, EPSILON_START, EPSILON_END, EPSILON_DECAY_RATE

class QLearningAgent:
    """Tabular Q-Learning agent that maintains a Q-table, selects actions via an epsilon-greedy policy with linear epsilon decay, and updates Q-values using the Bellman equation."""
    q_table: np.ndarray
    epsilon: float
    n_states: int
    n_actions: int

    def __init__(self, n_states: int, n_actions: int) -> None:
        """Initializes the Q-table of shape (n_states, n_actions) with all zeros, sets epsilon to EPSILON_START, and creates a local numpy Generator for deterministic RNG."""
        self.n_states = n_states
        self.n_actions = n_actions
        self.q_table = np.zeros((n_states, n_actions))
        self.epsilon = EPSILON_START
        self.rng = np.random.default_rng()

    def select_action(self, state: int, training: bool) -> int:
        """Returns an action index in [0, n_actions) using epsilon-greedy policy during training or greedy action during evaluation. Epsilon decays linearly once per training call."""
        if training:
            if self.rng.random() < self.epsilon:
                action = int(self.rng.integers(self.n_actions))
            else:
                action = int(np.argmax(self.q_table[state]))
            self.epsilon = max(self.epsilon - EPSILON_DECAY_RATE, EPSILON_END)
        else:
            action = int(np.argmax(self.q_table[state]))
        return action

    def update(self, state: int, action: int, reward: float, next_state: int, done: bool) -> None:
        """Performs a single Q-table update using the Q-Learning rule.

        When terminal: Q[state, action] <- Q[state, action] + ALPHA * (reward - Q[state, action]).
        When non-terminal: Q[state, action] <- Q[state, action] + ALPHA * (reward + GAMMA * max(Q[next_state, :]) - Q[state, action]).
        Modifies the q_table in place; returns None.
        """
        if done or next_state < 0 or next_state >= self.n_states:
            target = reward
        else:
            current_q = self.q_table[state, action]
            target = reward + GAMMA * np.max(self.q_table[next_state])
            self.q_table[state, action] = current_q + ALPHA * (target - current_q)
            return
        current_q = self.q_table[state, action]
        self.q_table[state, action] = current_q + ALPHA * (target - current_q)

    def get_greedy_policy(self) -> list:
        """Returns a list of length n_states where each element is the greedy action (argmax over Q-values for that state, ties broken by lowest index) for a fully learned policy. Useful for analysis and figure generation. Returns a plain Python list of ints, not a numpy array."""
        return [int(np.argmax(self.q_table[s])) for s in range(self.n_states)]
