"""Implement a tabular Q-Learning agent with an epsilon-greedy policy, the standard Q-table update rule, and linear epsilon decay."""
import numpy as np
from parameters import LEARNING_RATE, DISCOUNT_FACTOR, INITIAL_EPSILON, FINAL_EPSILON, EPSILON_DECAY_EPISODES

class QLearningAgent:
    """Tabular Q-Learning agent with epsilon-greedy exploration, standard Bellman update rule, and linear epsilon decay."""
    q_table: dict[int, np.ndarray]
    epsilon: float

    def __init__(self, n_states: int, n_actions: int, learning_rate: float=LEARNING_RATE, discount_factor: float=DISCOUNT_FACTOR, initial_epsilon: float=INITIAL_EPSILON, final_epsilon: float=FINAL_EPSILON, epsilon_decay_episodes: int=EPSILON_DECAY_EPISODES):
        """Create a new Q-Learning agent. Initialises q_table as a dictionary mapping each state index (int) to a numpy float64 array of length n_actions, all values starting at 0.0. Sets epsilon to initial_epsilon. Stores learning_rate, discount_factor, final_epsilon, epsilon_decay_episodes internally for use by update and decay_epsilon. Does not accept a seed; two calls with the same arguments produce identical q_table initialisation."""
        self.q_table = {s: np.zeros(n_actions, dtype=np.float64) for s in range(n_states)}
        self.epsilon = initial_epsilon
        self._learning_rate = learning_rate
        self._discount_factor = discount_factor
        self._initial_epsilon = initial_epsilon
        self._final_epsilon = final_epsilon
        self._epsilon_decay_episodes = epsilon_decay_episodes
        self._decay_step_count = 0

    def select_action(self, observation: int, legal_actions: list[int]) -> int:
        """Select an action using the epsilon-greedy policy. With probability epsilon, return a uniformly random action chosen from legal_actions; otherwise return the action with the highest Q-value among legal_actions (ties broken by numpy argmax, i.e. lowest index wins). The observation is the current state index as returned by TicTacToeEnv.encode_state or TicTacToeEnv.reset. legal_actions is a non-empty list of valid action indices for the current state. Returns a single int from legal_actions. If legal_actions is empty the behaviour is undefined. If the observation does not exist in q_table, treat its Q-values as 0.0 (all actions equally valued) and select accordingly. The caller must call decay_epsilon once per episode for epsilon to decrease over time."""
        if np.random.random() < self.epsilon:
            return int(np.random.choice(legal_actions))
        q_array = self.q_table.get(observation)
        if q_array is None:
            return int(legal_actions[0])
        q_values = np.array([q_array[a] for a in legal_actions])
        return int(legal_actions[int(np.argmax(q_values))])

    def update(self, observation: int, action: int, reward: float, next_observation: int, done: bool) -> None:
        """Perform a single Q-value update using the Bellman equation. When done is True (next_observation is terminal), the target is simply reward: Q[s,a] <- Q[s,a] + learning_rate * (reward - Q[s,a]). When done is False, the target includes the discounted future value: Q[s,a] <- Q[s,a] + learning_rate * (reward + discount_factor * max(Q[next_observation,:]) - Q[s,a]). The observation and next_observation are integer state indices; action is the action taken; reward is a float as received from the environment; done indicates whether next_observation is a terminal state. Modifies q_table in place; returns None. If the state index does not exist in q_table it is created with zeros."""
        if observation not in self.q_table:
            self.q_table[observation] = np.zeros(self.q_table[next_observation].shape, dtype=np.float64)
        if next_observation not in self.q_table:
            self.q_table[next_observation] = np.zeros(list(self.q_table.values())[0].shape, dtype=np.float64)
        current_q = self.q_table[observation][action]
        if done:
            target = reward
        else:
            target = reward + self._discount_factor * float(np.max(self.q_table[next_observation]))
        self.q_table[observation][action] = current_q + self._learning_rate * (target - current_q)

    def decay_epsilon(self) -> None:
        """Decrease epsilon linearly from initial_epsilon toward final_epsilon over epsilon_decay_episodes calls. The formula is: epsilon = max(final_epsilon, initial_epsilon - (initial_epsilon - final_epsilon) / epsilon_decay_episodes * step_count), where step_count is the number of calls made so far. After epsilon_decay_episodes or more calls, epsilon equals final_epsilon and stays there. Returns None."""
        self._decay_step_count += 1
        step_count = self._decay_step_count
        decay = (self._initial_epsilon - self._final_epsilon) / self._epsilon_decay_episodes
        self.epsilon = max(self._final_epsilon, self._initial_epsilon - decay * step_count)

    def get_q_values(self, observation: int, legal_actions: list[int]) -> list[float]:
        """Return the Q-values for all legal actions in the given state."""
        q_array = self.q_table.get(observation)
        if q_array is None:
            return [0.0] * len(legal_actions)
        return [float(q_array[a]) for a in legal_actions]

    def reset(self) -> None:
        """Reset the agent's epsilon to initial_epsilon and reset the internal step counter to zero so that the next call to decay_epsilon restarts the linear decay. Does NOT clear or re-initialise q_table; the learned Q-values are preserved across resets. Returns None."""
        self.epsilon = self._initial_epsilon
        self._decay_step_count = 0
