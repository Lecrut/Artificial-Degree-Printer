"""Orchestrates training of the Q-Learning agent against the random opponent for a given number of episodes and evaluates the learned policy, returning per-episode outcome records and aggregate metrics."""
import numpy as np
from tic_tac_toe import REWARD_WIN, TicTacToeEnv, random_policy
from q_learning_agent import QLearningAgent

def train_qlearning(alpha: float, gamma: float, epsilon: float, train_episodes: int, seed: int) -> tuple[list[dict[str, float | int]], QLearningAgent]:
    """Trains a QLearningAgent with the given alpha, gamma, and epsilon for exactly train_episodes episodes against the random opponent on a fresh TicTacToeEnv."""
    agent = QLearningAgent(alpha, gamma, epsilon)
    if train_episodes == 0:
        return ([], agent)
    rng = np.random.default_rng(seed)
    env = TicTacToeEnv()
    records: list[dict[str, float | int]] = []
    for episode_idx in range(train_episodes):
        state, _ = env.reset()
        cumulative_reward = 0.0
        terminal_reward = 0.0
        while not env.is_terminal():
            legal = env.legal_actions()
            action = agent.select_action(state, epsilon)
            if action not in legal:
                action = random_policy(legal, rng)
            next_state, reward, terminated, truncated = env.step(action)
            agent.update(state, action, reward, next_state, terminated)
            cumulative_reward += reward
            state = next_state
            if terminated:
                terminal_reward = reward
        records.append({'episode': episode_idx + 1, 'result': terminal_reward, 'cumulative_reward': cumulative_reward})
    return (records, agent)

def evaluate_greedy(agent: QLearningAgent, eval_episodes: int, seed: int) -> dict[str, float | int]:
    """Evaluates the trained agent's greedy policy by playing exactly eval_episodes episodes against the random opponent."""
    q_table_size = len(agent.get_q_table())
    if eval_episodes == 0:
        return {'win_rate': 0.0, 'avg_reward': 0.0, 'convergence_episode': 0, 'q_table_size': q_table_size}
    rng = np.random.default_rng(seed)
    env = TicTacToeEnv()
    wins = 0
    terminal_rewards: list[float] = []
    win_flags: list[int] = []
    for _ in range(eval_episodes):
        state, _ = env.reset()
        terminal_reward = 0.0
        while not env.is_terminal():
            legal = env.legal_actions()
            action = agent.select_action(state, 0.0)
            if action not in legal:
                action = random_policy(legal, rng)
            next_state, reward, terminated, truncated = env.step(action)
            state = next_state
            if terminated:
                terminal_reward = reward
        terminal_rewards.append(terminal_reward)
        win_flags.append(1 if terminal_reward == REWARD_WIN else 0)
        if terminal_reward == REWARD_WIN:
            wins += 1
    win_rate = float(wins) / float(eval_episodes)
    avg_reward = float(sum(terminal_rewards)) / float(eval_episodes)
    convergence_episode: int = eval_episodes
    suffix_all_wins = 0
    for i in range(eval_episodes - 1, -1, -1):
        if win_flags[i] == 1:
            suffix_all_wins += 1
        else:
            break
    if suffix_all_wins > 0:
        convergence_episode = eval_episodes - suffix_all_wins + 1
    return {'win_rate': win_rate, 'avg_reward': avg_reward, 'convergence_episode': convergence_episode, 'q_table_size': q_table_size}
