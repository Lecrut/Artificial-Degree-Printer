"""Runs the evaluation phase: pits a trained Q-Learning agent against a random opponent over many episodes and computes win, draw, and loss rates."""
import numpy as np
from parameters import EVAL_EPISODES
from game import TicTacToeEnv, WIN_REWARD, LOSE_REWARD, DRAW_REWARD
from q_learning_agent import QLearningAgent


def evaluate(q_table: np.ndarray, seed: int) -> dict:
    """Evaluates the trained Q-Learning policy against a random opponent over EVAL_EPISODES episodes.

    Args:
        q_table: Learned Q-table of shape (n_states, n_actions) assigned to the agent.
        seed: Random seed for deterministic evaluation.

    Returns:
        Dict with keys 'win_rate', 'draw_rate', 'loss_rate'.
    """
    env = TicTacToeEnv()
    agent = QLearningAgent(env.N_STATES, env.N_ACTIONS)
    agent.q_table = q_table.copy()
    wins = 0
    draws = 0
    losses = 0
    for episode in range(EVAL_EPISODES):
        state, _ = env.reset(seed=seed + episode)
        terminated = False
        while not terminated:
            action = agent.select_action(state, training=False)
            state, reward, terminated, info = env.step(action)
        if reward == WIN_REWARD:
            wins += 1
        elif reward == LOSE_REWARD:
            losses += 1
        else:
            draws += 1
    return {
        'win_rate': wins / EVAL_EPISODES,
        'draw_rate': draws / EVAL_EPISODES,
        'loss_rate': losses / EVAL_EPISODES,
    }
