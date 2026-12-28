"""Tabular Q-Learning agent with configurable epsilon-greedy exploration schedule (constant, linear or exponential decay), Q-table management and action selection for the tic-tac-toe environment."""
import numpy as np
from tic_tac_toe_env import TicTacToeEnv

class QLearningAgent:
    """Tabular Q-Learning agent that maintains a Q-table indexed by encoded board state and discrete action, selects actions via epsilon-greedy policy with a configurable exploration schedule, and updates Q-values using the Bellman equation after each environment interaction."""
    current_epsilon: float

    def __init__(self, env: TicTacToeEnv, alpha: float, gamma: float, epsilon_schedule: str, epsilon_start: float, epsilon_min: float, epsilon_decay: float, total_episodes: int, rng: np.random.Generator) -> None:
        """Initialises the agent."""
        from tic_tac_toe_env import PLAYER_X
        self.env = env
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon_schedule = epsilon_schedule
        self.epsilon_start = epsilon_start
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        self.total_episodes = total_episodes
        self.rng = rng
        self._q_table = np.zeros((env.num_states(), env.num_actions()), dtype=np.float64)
        self.current_epsilon = epsilon_start
        self._step_count = 0
        self._current_player = PLAYER_X

    def select_action(self, state: tuple[int, ...]) -> int:
        """Selects an action using the epsilon-greedy policy."""
        legal_actions = self.env.get_legal_actions()
        if not legal_actions:
            raise ValueError('No legal actions available (terminal or full board).')
        if self.rng.random() < self.current_epsilon:
            return int(self.rng.choice(legal_actions))
        encoded_state = self.env.encode_state(state)
        q_values = self._q_table[encoded_state]
        best_q = max((q_values[action] for action in legal_actions))
        best_actions = [a for a in legal_actions if q_values[a] == best_q]
        return min(best_actions)

    def update(self, state: tuple[int, ...], action: int, reward: float, next_state: tuple[int, ...], done: bool) -> None:
        """Performs a single Q-Learning Bellman update and advances the internal step counter."""
        encoded_state = self.env.encode_state(state)
        current_q = self._q_table[encoded_state, action]
        if not done:
            encoded_next = self.env.encode_state(next_state)
            target = reward + self.gamma * np.max(self._q_table[encoded_next])
        else:
            target = reward
        self._q_table[encoded_state, action] = current_q + self.alpha * (target - current_q)
        self._step_count += 1
        if self.epsilon_schedule == 'fixed':
            self.current_epsilon = self.epsilon_min
        elif self.epsilon_schedule == 'linear':
            self.current_epsilon = max(self.epsilon_min, self.epsilon_start - self._step_count * self.epsilon_decay)
        elif self.epsilon_schedule == 'exponential':
            self.current_epsilon = max(self.epsilon_min, self.epsilon_start * self.epsilon_decay ** self._step_count)
        self.current_epsilon = min(max(self.current_epsilon, self.epsilon_min), self.epsilon_start)

    def reset_episode(self, total_episodes: int) -> None:
        """Resets the internal per-episode step counter to 0 at the start of a new training episode and recomputes current_epsilon from the schedule using the (now zero) step counter."""
        from tic_tac_toe_env import PLAYER_X
        self.total_episodes = total_episodes
        self._step_count = 0
        self._current_player = PLAYER_X
        if self.epsilon_schedule == 'fixed':
            self.current_epsilon = self.epsilon_min
        elif self.epsilon_schedule == 'linear':
            self.current_epsilon = max(self.epsilon_min, self.epsilon_start - self._step_count * self.epsilon_decay)
        elif self.epsilon_schedule == 'exponential':
            self.current_epsilon = max(self.epsilon_min, self.epsilon_start * self.epsilon_decay ** self._step_count)
        self.current_epsilon = min(max(self.current_epsilon, self.epsilon_min), self.epsilon_start)

    def get_greedy_policy(self) -> dict[int, int]:
        """Returns a dictionary mapping each encoded state integer to the greedy action for every visited state."""
        policy: dict[int, int] = {}
        visited_states = np.any(self._q_table != 0.0, axis=1)
        visited_indices = np.where(visited_states)[0]
        for state_idx in visited_indices:
            action = int(np.argmax(self._q_table[state_idx]))
            policy[int(state_idx)] = action
        return policy
