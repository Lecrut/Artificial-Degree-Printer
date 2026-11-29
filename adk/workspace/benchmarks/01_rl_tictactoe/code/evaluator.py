"""Runs evaluation episodes to determine win/loss/draw rates of a trained Q-Learning agent against a random baseline opponent."""
from typing import Dict
from qlearner import QLearningAgent
from baseline import RandomAgent
from environment import TicTacToeEnv
import params

def evaluate_against_random(agent: QLearningAgent, n_games: int) -> Dict[str, float]:
    """Runs `n_games` evaluation episodes between the trained agent and a random baseline opponent to determine performance metrics. The agent plays as player 1 (first mover). For each game, a new `TicTacToeEnv` is initialized and reset. The agent interacts with the environment by providing its `state` (tuple[int]) to get actions, while the `RandomAgent` receives the observation dict. After all games, calculates win, draw, and loss rates as floats in [0, 1]. Returns a dictionary with keys 'win_rate', 'draw_rate', and 'loss_rate'."""
    wins: int = 0
    draws: int = 0
    losses: int = 0
    for _ in range(n_games):
        env = TicTacToeEnv(params.BOARD_SIZE)
        obs = env.reset()
        random_agent = RandomAgent(params.BOARD_SIZE)
        done = False
        while not done:
            if env.current_player == 1:
                available_actions: list[int] = obs['observation']
                action: int = agent.act(tuple(obs['observation']), available_actions)
            else:
                action: int = random_agent.act(obs)
            obs, reward, done, truncated, info = env.step(action)
        if env.winner == 1:
            wins += 1
        elif env.winner == 0:
            draws += 1
        else:
            losses += 1
    return {'win_rate': wins / n_games, 'draw_rate': draws / n_games, 'loss_rate': losses / n_games}
