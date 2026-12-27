"""Orchestrates the training loop connecting environment, agent, and opponent, running multiple episodes with configurable hyperparameters and returning cumulative reward history and the trained agent."""
import numpy as np
from typing import Callable
from parameters import N_EPISODES, SEED_BASE
from tic_tac_toe import TicTacToeEnv, AGENT_MARK, N_CELLS
from q_learning_agent import QLearningAgent


def train_agent(env: TicTacToeEnv, agent: QLearningAgent, n_episodes: int = N_EPISODES, seed: int = SEED_BASE) -> tuple[list[float], QLearningAgent]:
    """Runs the training loop for the given QLearningAgent against the TicTacToeEnv environment, which plays the opponent's moves internally via its step method. Resets the agent once before training begins. Each episode proceeds as follows: reset the environment using the provided seed on the first episode (subsequent episodes cycle or increment seed for reproducibility), obtain the board observation (tuple[int, ...] of length 9), obtain valid actions from env.get_valid_actions(observation), select an action using agent.select_action(observation, valid_actions), execute the action via env.step(action), and call agent.update(observation, action, reward, next_observation, done) where done is terminated or truncated. The seed controls the environment's internal RNG and the agent's RNG is initialized with the same seed during construction in train_single_config; two calls with the same seed, hyperparameters, and n_episodes produce identical results. Returns a tuple (reward_history, agent) where reward_history is a list of n_episodes floats (each element is the sum of step rewards within that episode) and agent is the same QLearningAgent instance with its q_table fully updated. Edge cases: if n_episodes is 0, returns ([], agent); the agent's exploration epsilon is used throughout all episodes; if the board is full after reset (theoretically impossible for a fresh board), the episode ends immediately with zero cumulative reward."""
    reward_history: list[float] = []
    if n_episodes == 0:
        return (reward_history, agent)

    env.reset(seed=seed)
    agent.reset()

    for i in range(n_episodes):
        observation, _ = env.reset(seed=seed + i)
        state: tuple[int, ...] = observation
        episode_reward: float = 0.0
        done: bool = False

        while not done:
            valid_actions = env.get_valid_actions(state)
            if not valid_actions:
                break
            action = agent.select_action(state=state, valid_actions=valid_actions)
            next_observation, reward, terminated, truncated, _ = env.step(action)
            next_state: tuple[int, ...] = next_observation
            agent.update(state=state, action=action, reward=reward, next_state=next_state, done=terminated or truncated)
            episode_reward += reward
            state = next_state
            done = terminated or truncated

        reward_history.append(episode_reward)

    return (reward_history, agent)


def train_single_config(learning_rate: float, epsilon: float, gamma: float, n_episodes: int = N_EPISODES, seed: int = SEED_BASE) -> tuple[list[float], QLearningAgent]:
    """Convenience function that creates a fresh TicTacToeEnv and QLearningAgent with the given hyperparameters (learning_rate, epsilon, gamma) and seed, then delegates to train_agent. The QLearningAgent is constructed with the provided seed so that both action selection and environment opponent moves are reproducible. Returns the same tuple (reward_history, agent) as train_agent, where reward_history is a list[float] of length n_episodes with per-episode cumulative rewards, and agent is the fully trained QLearningAgent instance with its q_table populated. Two calls with identical arguments produce identical results. Edge cases: if n_episodes is 0, returns ([], agent) where agent has an empty q_table."""
    env = TicTacToeEnv()
    agent = QLearningAgent(learning_rate=learning_rate, epsilon=epsilon, gamma=gamma, seed=seed)
    return train_agent(env, agent, n_episodes=n_episodes, seed=seed)
