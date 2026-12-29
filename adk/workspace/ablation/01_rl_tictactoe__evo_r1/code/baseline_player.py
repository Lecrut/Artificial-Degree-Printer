"""Implements the wang2018monte QPlayer baseline: two separate Q-tables (one per player role), classical epsilon-greedy exploration with configurable epsilon, Bellman update rule, trained against a random opponent with +1/0/-1 reward scheme."""
import numpy as np
from parameters import INITIAL_EPSILON, EPSILON_START, EPSILON_END, TRAINING_EPISODES

BOARD_SIZE: int = 3
PLAYER_X: str = 'X'
PLAYER_O: str = 'O'


class BaselinePlayer:
    """Reproduction of the wang2018monte QPlayer: maintains two independent Q-tables (one for the X role, one for the O role), selects actions via classical epsilon-greedy, and updates the relevant table using the Bellman equation."""
    alpha: float
    gamma: float
    epsilon: float
    epsilon_strategy: str
    epsilon_start: float
    epsilon_end: float
    initial_epsilon: float
    training: bool

    def __init__(self, alpha: float, gamma: float, epsilon: float, epsilon_strategy: str = 'fixed') -> None:
        """Constructs the baseline player with the given hyperparameters."""
        self.alpha: float = alpha
        self.gamma: float = gamma
        self.epsilon: float = epsilon
        self.epsilon_strategy: str = epsilon_strategy
        self.epsilon_start: float = EPSILON_START
        self.epsilon_end: float = EPSILON_END
        self.initial_epsilon: float = epsilon
        self.training: bool = False
        self.q_tables: dict[str, dict] = {'X': {}, 'O': {}}
        self.episode_count: int = 0
        if epsilon_strategy == 'dynamic':
            self.epsilon = self.epsilon_start
        else:
            self.epsilon = epsilon

    def reset(self) -> None:
        """Resets the agent for a new training run: clears Q-tables, episode counter, and recomputes epsilon."""
        self.q_tables = {'X': {}, 'O': {}}
        self.episode_count = 0
        if self.epsilon_strategy == 'dynamic':
            self.epsilon = self.epsilon_start
        else:
            self.epsilon = self.initial_epsilon

    def select_action(self, state: tuple, legal_actions: list, training: bool) -> int:
        """Selects an action from legal_actions using epsilon-greedy (training) or greedy (eval) policy."""
        if not legal_actions:
            return -1
        if len(legal_actions) == 1:
            if training:
                self.episode_count += 1
                if self.epsilon_strategy == 'dynamic':
                    decay = self.epsilon_start - (self.epsilon_start - self.epsilon_end) * (
                        self.episode_count / TRAINING_EPISODES
                    )
                    self.epsilon = max(self.epsilon_end, min(self.epsilon_start, decay))
            return legal_actions[0]
        player = _infer_player(state)
        q_table = self.q_tables[player]
        if training:
            self.episode_count += 1
            if self.epsilon_strategy == 'dynamic':
                decay = self.epsilon_start - (self.epsilon_start - self.epsilon_end) * (
                    self.episode_count / TRAINING_EPISODES
                )
                self.epsilon = max(self.epsilon_end, min(self.epsilon_start, decay))
            if np.random.random() < self.epsilon:
                return int(np.random.choice(legal_actions))
        state_q = q_table.get(state, {})
        best_action = min(legal_actions, key=lambda a: (-state_q.get(a, 0.0), a))
        return int(best_action)

    def update(self, state: tuple, action: int, reward: float, next_state: tuple, done: bool, player: str) -> None:
        """Performs a Q-learning Bellman update on the Q-table identified by player."""
        if player not in ('X', 'O'):
            raise ValueError(f"Invalid player role: {player!r}. Must be 'X' or 'O'.")
        q_table = self.q_tables[player]
        if state not in q_table:
            q_table[state] = {}
        if action not in q_table[state]:
            q_table[state][action] = 0.0
        current_q = q_table[state][action]
        if done:
            target = reward
        else:
            next_legal = _get_legal_actions_in_state(next_state)
            if next_legal:
                next_q_table = q_table.get(next_state, {})
                max_next_q = max((next_q_table.get(a, 0.0) for a in next_legal))
            else:
                max_next_q = 0.0
            target = reward + self.gamma * max_next_q
        q_table[state][action] = current_q + self.alpha * (target - current_q)

    def get_q_table(self, player: str) -> dict:
        """Returns a reference to the Q-table dictionary for the given player role."""
        if player not in ('X', 'O'):
            raise ValueError(f"Invalid player role: {player!r}. Must be 'X' or 'O'.")
        return self.q_tables[player]


def _infer_player(state: tuple) -> str:
    """Infers the current player role from the board state by counting marks."""
    x_count: int = state.count(PLAYER_X)
    o_count: int = state.count(PLAYER_O)
    return PLAYER_X if x_count <= o_count else PLAYER_O


def _get_legal_actions_in_state(state: tuple) -> list:
    """Returns a list of indices of empty cells in the given board state tuple."""
    return [i for i, cell in enumerate(state) if cell == '.']
