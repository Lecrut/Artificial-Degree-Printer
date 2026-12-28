"""Evaluation module that runs a trained Q-Learning agent against a random opponent for a specified number of episodes and computes win rate, draw rate, loss rate with confidence intervals for the tic-tac-toe environment."""
from tic_tac_toe_env import PLAYER_X, REWARD_WIN, REWARD_LOSS, TicTacToeEnv
from q_learning_agent import QLearningAgent
from random_agent import RandomAgent
import numpy as np

def evaluate_agent(env: TicTacToeEnv, agent: QLearningAgent, opponent: RandomAgent, num_episodes: int, rng: np.random.Generator) -> dict:
    """Runs the trained Q-Learning agent against the random opponent for num_episodes complete episodes and returns a dictionary summarising the outcomes."""
    if num_episodes == 0:
        return {'win_rate': 0.0, 'draw_rate': 0.0, 'loss_rate': 0.0, 'wins': 0, 'draws': 0, 'losses': 0, 'num_episodes': 0}
    wins = 0
    draws = 0
    losses = 0
    for _ in range(num_episodes):
        state, current_player = env.reset()
        terminated = False
        reward = 0.0
        while not terminated:
            if current_player == PLAYER_X:
                action = agent.select_action(state)
            else:
                action = opponent.select_action(state)
            state, reward, terminated, current_player = env.step(action)
        if reward == REWARD_WIN:
            wins += 1
        elif reward == REWARD_LOSS:
            losses += 1
        else:
            draws += 1
    return {'win_rate': wins / num_episodes, 'draw_rate': draws / num_episodes, 'loss_rate': losses / num_episodes, 'wins': wins, 'draws': draws, 'losses': losses, 'num_episodes': num_episodes}

def compute_confidence_interval(results: list[float], confidence_level: float) -> tuple[float, float]:
    """Computes a confidence interval for the mean of the input results list using a t-distribution."""
    from scipy import stats
    n = len(results)
    if n == 0:
        raise ValueError('results list must be non-empty')
    if n == 1:
        val = float(results[0])
        return (val, val)
    mean = float(np.mean(results))
    std_dev = float(np.std(results, ddof=1))
    alpha = 1.0 - confidence_level
    t_critical = float(stats.t.ppf(1.0 - alpha / 2.0, df=n - 1))
    margin = t_critical * std_dev / np.sqrt(n)
    return (mean - margin, mean + margin)
