"""Implements tabular Q-Learning with an epsilon-greedy policy for the Tic-Tac-Toe environment, using hashable board states."""
import random
from academic_blueprint.parameters import ALPHA
from academic_blueprint.parameters import GAMMA
from academic_blueprint.parameters import EPSILON_START
from academic_blueprint.parameters import EPSILON_END
from academic_blueprint.parameters import EPSILON_DECAY
from academic_blueprint.parameters import EPSILON_DECAY_INTERVAL

class QLearningAgent:
    """A Q-learning agent that learns to play Tic-Tac-Toe using an epsilon-greedy policy."""
    alpha: float
    gamma: float
    epsilon: float
    decay: float
    decay_interval: int
    q_table: dict

    def __init__(self, alpha: float=ALPHA, gamma: float=GAMMA, epsilon: float=EPSILON_START, decay: float=EPSILON_DECAY, decay_interval: int=EPSILON_DECAY_INTERVAL) -> None:
        """Initializes the agent with learning rate (alpha), discount factor (gamma), initial exploration rate (epsilon), exploration decay rate (decay), and decay interval (decay_interval). The agent starts with an empty Q-table."""
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.decay = decay
        self.decay_interval = decay_interval
        self.q_table: dict = {}

    def train(self, game: object, episodes: int) -> list:
        """Trains the agent for the given number of episodes against a random opponent."""
        rewards: list[float] = []
        for ep in range(episodes):
            game.reset()
            state = game.state()
            total_reward = 0.0
            done = False
            while not done:
                action = self.get_action(game)
                step_result = game.step(action)
                if isinstance(step_result[0], str):
                    next_state, reward, done = (step_result[0], step_result[1], step_result[2])
                else:
                    reward, next_state, done = (step_result[0], step_result[1], step_result[2])
                total_reward += float(reward)
                if done:
                    self.update(state, action, reward, next_state, True)
                    break
                valid_actions = game.get_valid_actions()
                if not valid_actions:
                    break
                opponent_action = random.choice(valid_actions)
                opp_result = game.step(opponent_action)
                if isinstance(opp_result[0], str):
                    new_state, _, new_done = (opp_result[0], opp_result[1], opp_result[2])
                else:
                    _, new_state, new_done = (opp_result[0], opp_result[1], opp_result[2])
                self.update(state, action, reward, new_state, False)
                state = new_state
                done = new_done
            rewards.append(total_reward)
            if (ep + 1) % self.decay_interval == 0:
                self.epsilon *= self.decay
                self.epsilon = max(self.epsilon, EPSILON_END)
        return rewards

    def get_action(self, game: object) -> int:
        """Returns an action index (int) representing a valid move for the current game state using an epsilon-greedy policy."""
        state = game.state()
        valid_actions = game.get_valid_actions()
        if not valid_actions:
            return 0
        if random.random() < self.epsilon:
            return random.choice(valid_actions)
        if state not in self.q_table:
            return random.choice(valid_actions)
        q_values = self.q_table[state]
        best_actions = [a for a in valid_actions if a in q_values]
        if not best_actions:
            return random.choice(valid_actions)
        max_q = max((q_values[a] for a in best_actions))
        best_actions = [a for a in best_actions if q_values[a] == max_q]
        return random.choice(best_actions)

    def update(self, state: str, action: int, reward: float, next_state: str, done: bool) -> None:
        """Updates the Q-table for the given state-action pair using the Q-Learning update rule. 'state' and 'next_state' are strings representing the board. 'done' indicates if the game has ended. If the state is not in the Q-table, it is initialized with default values before the update."""
        if state not in self.q_table:
            self.q_table[state] = {}
        if action not in self.q_table[state]:
            self.q_table[state][action] = 0.0
        current_q = self.q_table[state][action]
        if done:
            target_q = float(reward)
        else:
            next_q_values = self.q_table.get(next_state, {})
            if next_q_values:
                next_max_q = max(next_q_values.values())
            else:
                next_max_q = 0.0
            target_q = float(reward) + self.gamma * next_max_q
        new_q = current_q + self.alpha * (target_q - current_q)
        self.q_table[state][action] = new_q
