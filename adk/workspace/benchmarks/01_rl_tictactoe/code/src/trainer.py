"""Orchestrates the reinforcement learning training loop for the Q-Learning agent in a Tic-Tac-Toe environment."""
import random

from src.environment import TicTacToeEnvironment
from src.q_agent import QLearningAgent
from academic_blueprint.parameters import (
    LEARNING_RATE,
    DISCOUNT_FACTOR,
    EXPLORATION_START,
    EXPLORATION_MIN,
    EXPLORATION_DECAY,
    TRAINING_EPISODES,
)


def train_agent(episode_count: int = TRAINING_EPISODES, seed: int = 0) -> QLearningAgent:
    """Trains a QLearningAgent by playing episodes of Tic-Tac-Toe against a random opponent."""
    agent = QLearningAgent(
        learning_rate=LEARNING_RATE,
        discount_factor=DISCOUNT_FACTOR,
        epsilon_start=EXPLORATION_START,
        epsilon_min=EXPLORATION_MIN,
        epsilon_decay=EXPLORATION_DECAY,
        seed=seed,
    )
    env = TicTacToeEnvironment()

    opponent_rng = random.Random(seed)

    for episode in range(episode_count):
        state = env.reset()

        while not env.done:
            if env.current_player == 1:
                valid_actions = env.get_valid_actions()
                if not valid_actions:
                    break
                action = agent.choose_action(state, valid_actions)
                next_state, reward, done, _ = env.step(action)
                agent.update(state, action, reward, next_state, done)
                state = next_state
            else:
                valid_actions = env.get_valid_actions()
                if not valid_actions:
                    break
                opp_action = opponent_rng.choice(valid_actions)
                next_state, _, done, _ = env.step(opp_action)
                state = next_state

        agent.decay_epsilon()

    return agent
