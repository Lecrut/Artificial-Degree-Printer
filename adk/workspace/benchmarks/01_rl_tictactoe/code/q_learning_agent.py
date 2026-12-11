"""Implements a tabular Q-Learning agent with epsilon-greedy exploration for discrete finite-state environments such as tic-tac-toe."""
import random
INITIAL_Q_VALUE: float = 0.0

class QLearningAgent:
    """Tabular Q-Learning agent that maintains a dictionary mapping (state, action) pairs to Q-values and selects actions via an epsilon-greedy policy."""
    q_table: dict[tuple, float]
    alpha: float
    epsilon: float
    gamma: float
    rng: random.Random

    def __init__(self, alpha: float, epsilon: float, gamma: float, seed: int):
        """Initializes the Q-Learning agent with the given hyperparameters and a deterministic RNG. alpha: float in (0, 1] is the learning rate for the Bellman update. epsilon: float in [0, 1] is the probability of selecting a random (exploratory) action instead of the greedy one. gamma: float in [0, 1] is the discount factor for future rewards. seed: int sets the seed of an internal random.Random instance so that two calls with the same seed produce identical action sequences given the same Q-table state. The Q-table is initialised empty: unseen (state, action) pairs are treated as having INITIAL_Q_VALUE. After construction the agent holds no experience."""
        self.alpha = alpha
        self.epsilon = epsilon
        self.gamma = gamma
        self.rng = random.Random(seed)
        self.q_table = {}

    def select_action(self, state: tuple, legal_actions: list[int]) -> int:
        """Returns a single action chosen from the provided list of legal_actions using the epsilon-greedy policy.

    With probability epsilon a uniformly random action is chosen from legal_actions (exploration);
    with probability 1-epsilon the action with the highest Q-value for the given state is chosen
    among legal_actions (exploitation). Ties for the highest Q-value are broken randomly using the
    agent's internal RNG, ensuring reproducibility when the same seed is used. Unseen
    (state, action) pairs are treated as having INITIAL_Q_VALUE. The list legal_actions must be
    non-empty. The method does not modify the Q-table and returns an int that is an element of
    legal_actions.
    """
        if self.rng.random() < self.epsilon:
            return self.rng.choice(legal_actions)
        max_q = max((self.q_table.get((state, a), INITIAL_Q_VALUE) for a in legal_actions))
        best_actions = [a for a in legal_actions if self.q_table.get((state, a), INITIAL_Q_VALUE) == max_q]
        return self.rng.choice(best_actions)

    def update_state_action(self, state: tuple, action: int, next_state: tuple, reward: float, legal_actions: list[int]) -> None:
        """Performs one Q-Learning Bellman update for the transition (state, action, reward, next_state). The legal_actions parameter must provide the list of legal actions available in next_state (computed by the caller, e.g. from a live game instance). The target is computed as: reward + gamma * max(Q(next_state, a) for a in legal_actions) when next_state is non-terminal and legal_actions is non-empty; or simply reward when legal_actions is empty (indicating a terminal state). Updates Q(state, action) toward the target using learning rate alpha: Q_new = Q_old + alpha * (target - Q_old), where Q_old defaults to INITIAL_Q_VALUE if the (state, action) pair has not been seen. The state is a hashable tuple (e.g. a board representation); the action is an int. The method modifies the internal Q-table in place and returns None."""
        old_q = self.q_table.get((state, action), INITIAL_Q_VALUE)
        if legal_actions:
            max_next_q = max((self.q_table.get((next_state, a), INITIAL_Q_VALUE) for a in legal_actions))
            target = reward + self.gamma * max_next_q
        else:
            target = reward
        new_q = old_q + self.alpha * (target - old_q)
        self.q_table[state, action] = new_q
