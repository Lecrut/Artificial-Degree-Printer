"""Runs the training loop: creates environment and Q-Learning agent, plays episodes where the Q-agent acts against the environment's built-in random opponent, updates Q-table, and tracks convergence using SEED_STRIDE from parameters."""
from collections import deque
import numpy as np
from game import TicTacToeEnv
from q_learning_agent import QLearningAgent
from parameters import TRAIN_EPISODES, CONVERGENCE_WINDOW, SEED_STRIDE

def train_agent(seed: int) -> tuple[np.ndarray, int]:
    """Trains a Q-Learning agent from scratch in the Tic-Tac-Toe environment.

    Args:
        seed: Base random seed for reproducible episode RNG streams.

    Returns:
        A tuple of the trained Q-table (shape (N_STATES, N_ACTIONS)) and the
        0-based episode index at which convergence was first detected, or -1
        if convergence was never reached.
    """
    env = TicTacToeEnv()
    agent = QLearningAgent(n_states=TicTacToeEnv.N_STATES, n_actions=TicTacToeEnv.N_ACTIONS)
    converged_episode: int = -1
    reward_window: deque[float] = deque(maxlen=CONVERGENCE_WINDOW)
    for episode in range(TRAIN_EPISODES):
        state, _ = env.reset(seed=seed + episode * SEED_STRIDE)
        terminated = False
        episode_had_negative = False
        while not terminated:
            action = agent.select_action(state, training=True)
            next_state, reward, terminated, _truncated, _info = env.step(action)
            if reward < 0.0:
                episode_had_negative = True
            agent.update(state, action, reward, next_state, terminated)
            state = next_state
        episode_outcome = -1.0 if episode_had_negative else reward
        reward_window.append(episode_outcome)
        if converged_episode == -1 and len(reward_window) == CONVERGENCE_WINDOW and all((r >= 0.0 for r in reward_window)):
            converged_episode = episode
    return (agent.q_table, converged_episode)
