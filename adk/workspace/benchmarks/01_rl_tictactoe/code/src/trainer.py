"""Orkiestruje proces uczenia agenta Q-Learningu przez zdefiniowaną liczbę epizodów w grze z agentem losowym, z wykładniczym zanikiem eksploracji."""
import random
from src.tictactoe_environment import BOARD_SIZE, TicTacToeEnv
from src.q_learning_agent import QLearningAgent
from src.random_agent import RandomAgent
from academic_blueprint.parameters import LEARNING_RATE, DISCOUNT_FACTOR, MIN_EXPLORATION_RATE, EXPLORATION_DECAY_RATE

def train_agent(epsilon: float, num_episodes: int, seed: int) -> QLearningAgent:
    """Przeprowadza uczenie agenta Q-Learningu przez num_episodes epizodów."""
    agent = QLearningAgent()
    opponent = RandomAgent(seed=seed)
    env = TicTacToeEnv()
    local_rng = random.Random(seed)
    current_epsilon = epsilon
    for _ in range(num_episodes):
        state_dict = env.reset()
        state: str = state_dict['state']
        done: bool = state_dict['done']
        while not done:
            valid_actions = [i for i in range(BOARD_SIZE * BOARD_SIZE) if state[i] == ' ']
            if not valid_actions:
                break
            if local_rng.random() < current_epsilon:
                action_x = local_rng.choice(valid_actions)
            else:
                q_values = [agent.q_table.get(state, {}).get(a, 0.0) for a in valid_actions]
                max_q = max(q_values)
                best_actions = [a for a, q in zip(valid_actions, q_values) if q == max_q]
                action_x = local_rng.choice(best_actions)
            step_dict = env.step(action_x)
            next_state: str = step_dict['state']
            reward_x: float = step_dict['reward']
            done = step_dict['done']
            agent.update_q_table(state, action_x, reward_x, next_state, done)
            state = next_state
            if done:
                break
            valid_actions_o = [i for i in range(BOARD_SIZE * BOARD_SIZE) if state[i] == ' ']
            if not valid_actions_o:
                break
            action_o = local_rng.choice(valid_actions_o)
            step_dict = env.step(action_o)
            next_state = step_dict['state']
            done = step_dict['done']
            state = next_state
        current_epsilon = max(MIN_EXPLORATION_RATE, current_epsilon * EXPLORATION_DECAY_RATE)
    return agent
