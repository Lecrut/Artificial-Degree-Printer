"""Evaluates a trained Q-Learning agent against a random opponent in Tic-Tac-Toe and returns performance metrics."""
import numpy as np
from ttt_environment import TicTacToeEnvironment
from q_learning_agent import QLearningAgent
from random_agent import RandomAgent
_EVAL_EPSILON: float = 0.0

def evaluate_agent(agent: QLearningAgent, episodes: int, seed: int) -> dict:
    """Evaluates the performance of a trained Q-Learning agent by simulating episodes against a random opponent."""
    env: TicTacToeEnvironment = TicTacToeEnvironment()
    random_agent: RandomAgent = RandomAgent(seed=seed)
    total_wins: int = 0
    total_moves: int = 0
    for _ in range(episodes):
        state, _ = env.reset()
        episode_over: bool = False
        moves_in_episode: int = 0
        while not episode_over:
            valid_actions = env.valid_actions()
            if not valid_actions:
                episode_over = True
                break
            if env.turn == 0:
                action = agent.select_action(state, _EVAL_EPSILON)
                opponent_action = random_agent.select_action(valid_actions)
                if opponent_action == -1:
                    opponent_action = 0
            else:
                action = random_agent.select_action(valid_actions)
                if action == -1:
                    action = 0
                opponent_action = agent.select_action(state, _EVAL_EPSILON)
            next_state, reward, done, _ = env.step(action, opponent_action)
            moves_in_episode += 1
            if done:
                if reward == 1.0:
                    total_wins += 1
                episode_over = True
            else:
                state = next_state
        total_moves += moves_in_episode
    win_rate: float = total_wins / episodes
    avg_moves: float = total_moves / episodes
    q_value_norm: float = float(np.linalg.norm(agent.q_table))
    return {'win_rate': win_rate, 'avg_moves': avg_moves, 'q_value_norm': q_value_norm}
