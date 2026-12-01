"""Orchestrates the training and evaluation of Q-Learning and Random agents in Tic-Tac-Toe, aggregating results into CSV files."""
import random
import csv
import os
from src.parameters import ALPHA, GAMMA, EPS_START, EPS_END, EPS_DECAY, TRAIN_EPISODES, EVAL_EPISODES, NUM_SEEDS, MAX_STEPS
from src.environment import TicTacToeEnv
from src.agents import QLearningAgent, RandomAgent

def run_experiment() -> None:
    """Executes the full experiment: trains and evaluates QLearningAgent and RandomAgent across NUM_SEEDS seeds, and writes the results to 'results.csv' and 'learning_curve.csv'."""
    methods: tuple[str, str] = ('q_learning', 'random')
    metrics: tuple[str, str, str, str] = ('win_rate', 'draw_rate', 'loss_rate', 'learning_curve')
    results: dict[str, dict[str, list[float]]] = {m: {met: [] for met in metrics} for m in methods}
    curve_series: dict[int, dict[str, list[float]]] = {s: {} for s in range(NUM_SEEDS)}
    for seed in range(NUM_SEEDS):
        random.seed(seed)
        for method_name in methods:
            if method_name == 'q_learning':
                agent: QLearningAgent = QLearningAgent(ALPHA, GAMMA, EPS_START)
            else:
                agent: RandomAgent = RandomAgent()
            episode_rewards: list[float] = []
            for ep in range(TRAIN_EPISODES):
                env = TicTacToeEnv()
                state = env.reset()
                episode_reward: float = 0.0
                for _ in range(MAX_STEPS):
                    if env.game_over:
                        break
                    valid_actions = env.get_valid_actions()
                    if not valid_actions:
                        break
                    action = agent.choose_action(state, valid_actions, greedy=False)
                    next_state, reward, done = env.step(action)
                    agent.update(state, action, reward, next_state, done)
                    state = next_state
                    episode_reward += reward
                episode_rewards.append(episode_reward)
            curve_series[seed][method_name] = episode_rewards
            mean_training_reward = sum(episode_rewards) / len(episode_rewards) if episode_rewards else 0.0
            results[method_name]['learning_curve'].append(mean_training_reward)
            if method_name == 'q_learning':
                agent.reset_epsilon()
            wins: int = 0
            draws: int = 0
            losses: int = 0
            for _ in range(EVAL_EPISODES):
                env = TicTacToeEnv()
                state = env.reset()
                done: bool = False
                while not done and (not env.game_over):
                    valid_actions = env.get_valid_actions()
                    if not valid_actions:
                        done = True
                        break
                    if method_name == 'q_learning':
                        action = agent.choose_action(state, valid_actions, greedy=True)
                    else:
                        action = agent.choose_action(state, valid_actions, greedy=False)
                    next_state, _, done = env.step(action)
                    state = next_state
                if not env.game_over:
                    result = 'draw'
                else:
                    result = env.get_game_result(1)
                if result == 'win':
                    wins += 1
                elif result == 'draw':
                    draws += 1
                else:
                    losses += 1
            results[method_name]['win_rate'].append(wins / EVAL_EPISODES)
            results[method_name]['draw_rate'].append(draws / EVAL_EPISODES)
            results[method_name]['loss_rate'].append(losses / EVAL_EPISODES)
    with open('results.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
        for method in methods:
            for metric in metrics:
                vals: list[float] = results[method][metric]
                if not vals:
                    continue
                mean_val: float = sum(vals) / len(vals)
                std_val: float = (sum(((v - mean_val) ** 2 for v in vals)) / len(vals)) ** 0.5
                writer.writerow([method, metric, mean_val, std_val, len(vals), ''])
                for i, val in enumerate(vals):
                    writer.writerow([method, metric, val, 0.0, 1, f'seed={i}'])
    with open('learning_curve.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['method', 'seed', 'episode', 'reward'])
        for seed in range(NUM_SEEDS):
            for method in methods:
                rewards = curve_series[seed].get(method, [])
                for ep_idx, reward in enumerate(rewards):
                    writer.writerow([method, seed, ep_idx, reward])
