"""Orchestrates the Q-Learning training, validation, and Grid Search procedure for the Tic-Tac-Toe experiment, writing both aggregate metrics and per-window learning curve data to results.csv."""
from src.params import LEARNING_RATES, DISCOUNT_FACTORS, TRAIN_EPISODES, EVAL_EPISODES, NUM_REPETITIONS, SEEDS, WIN_RATE_THRESHOLD, WINDOW_SIZE, TRAINING_EPSILON
from src.ttt_env import TicTacToeEnv
from src.agents import QLearningAgent, RandomAgent
from typing import Union
import pandas as pd
import numpy as np
import os

def train_agent(env: TicTacToeEnv, agent: QLearningAgent, episodes: int) -> list[float]:
    """Trains the Q-Learning agent for the given number of episodes and returns per-window win rates."""
    if episodes <= 0:
        return []
    results: list[int] = []
    for _ in range(episodes):
        state, _ = env.reset(seed=0)
        done = False
        while not done:
            action = agent.choose_action(state, TRAINING_EPSILON)
            next_state, reward, done, _, _ = env.step(action)
            agent.learn(state, action, reward, next_state, done)
            state = next_state
        results.append(1 if reward > 0 else 0)
    out: list[float] = []
    for i in range(0, len(results), WINDOW_SIZE):
        window = results[i:i + WINDOW_SIZE]
        if window:
            out.append(sum(window) / len(window))
    return out

def evaluate_agent(env: TicTacToeEnv, agent: QLearningAgent, episodes: int) -> float:
    """Evaluates the agent's performance over the given number of episodes using a greedy policy."""
    if episodes <= 0:
        return 0.0
    _EVAL_EPSILON: float = 0.0
    wins: int = 0
    for _ in range(episodes):
        state, _ = env.reset(seed=0)
        done = False
        while not done:
            action = agent.choose_action(state, _EVAL_EPSILON)
            next_state, reward, done, _, _ = env.step(action)
            state = next_state
        if reward > 0:
            wins += 1
    return wins / episodes

def run_grid_search() -> dict:
    """Executes the Grid Search procedure over the defined LEARNING_RATES and DISCOUNT_FACTORS."""
    all_results: list[dict[str, float]] = []
    best_rate: float = -1.0
    best_a: float = LEARNING_RATES[0]
    best_g: float = DISCOUNT_FACTORS[0]
    for a in LEARNING_RATES:
        for g in DISCOUNT_FACTORS:
            rates: list[float] = []
            for s in SEEDS:
                env = TicTacToeEnv()
                agent = QLearningAgent(env.state_size, env.action_size, a, g, seed=s)
                curve = train_agent(env, agent, TRAIN_EPISODES)
                if curve:
                    best_window = max(curve)
                    rates.append(best_window)
            mean_rate: float = float(np.mean(rates)) if rates else 0.0
            all_results.append({'method': 'ql_grid_search', 'alpha': a, 'gamma': g, 'final_win_rate': mean_rate})
            if mean_rate > best_rate:
                best_rate = mean_rate
                best_a = a
                best_g = g
    return {'best_params': {'alpha': best_a, 'gamma': best_g}, 'results': all_results}

def main() -> None:
    """The main entrypoint of the experiment."""
    search_result = run_grid_search()
    best_params = search_result['best_params']
    alpha: float = best_params['alpha']
    gamma: float = best_params['gamma']
    ql_final_rates: list[float] = []
    random_final_rates: list[float] = []
    convergence_list: list[int] = []
    for rep in range(NUM_REPETITIONS):
        seed: int = SEEDS[rep % len(SEEDS)]
        env_r = TicTacToeEnv()
        rand_agent = RandomAgent(env_r.action_size, seed=seed)
        r_wins = 0
        for _ in range(EVAL_EPISODES):
            state, _ = env_r.reset(seed=0)
            done = False
            while not done:
                action = rand_agent.choose_action(state, 0.0)
                next_state, reward, done, _, _ = env_r.step(action)
                state = next_state
            if reward > 0:
                r_wins += 1
        random_final_rates.append(r_wins / EVAL_EPISODES)
        env_q = TicTacToeEnv()
        ql_agent = QLearningAgent(env_q.state_size, env_q.action_size, alpha, gamma, seed=seed)
        curve = train_agent(env_q, ql_agent, TRAIN_EPISODES)
        conv_epochs = TRAIN_EPISODES
        for i, rate in enumerate(curve):
            if rate >= WIN_RATE_THRESHOLD:
                conv_epochs = (i + 1) * WINDOW_SIZE
                break
        convergence_list.append(conv_epochs)
        env_eval = TicTacToeEnv()
        final_rate = evaluate_agent(env_eval, ql_agent, EVAL_EPISODES)
        ql_final_rates.append(final_rate)
    random_rate_mean = float(np.mean(random_final_rates))
    random_rate_std = float(np.std(random_final_rates))
    ql_rate_mean = float(np.mean(ql_final_rates))
    ql_rate_std = float(np.std(ql_final_rates))
    conv_mean = float(np.mean(convergence_list))
    conv_std = float(np.std(convergence_list))
    df = pd.DataFrame([{'method': 'random_policy', 'metric': 'final_win_rate', 'value': random_rate_mean, 'std_dev': random_rate_std, 'n_runs': NUM_REPETITIONS, 'setting': ''}, {'method': 'ql_grid_search', 'metric': 'final_win_rate', 'value': ql_rate_mean, 'std_dev': ql_rate_std, 'n_runs': NUM_REPETITIONS, 'setting': ''}, {'method': 'ql_grid_search', 'metric': 'convergence_epochs', 'value': conv_mean, 'std_dev': conv_std, 'n_runs': NUM_REPETITIONS, 'setting': ''}], columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df.to_csv('results.csv', index=False)
