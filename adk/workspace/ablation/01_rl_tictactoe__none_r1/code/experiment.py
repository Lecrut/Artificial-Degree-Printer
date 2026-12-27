"""Experiment entrypoint that sweeps all epsilon-strategy levels, trains and evaluates Q-Learning agents for every repetition and seed, evaluates the RandomAgent baseline once per repetition-seed pair, and writes results.csv (aggregated metrics) and training_history.csv (per-block training curves)."""
import os
import numpy as np
import pandas as pd
from parameters import TRAINING_EPISODES, EVALUATION_EPISODES, N_REPETITIONS, SEEDS, EPSILON_STRATEGY_LEVELS, SMOKE_OVERRIDES, METHOD_QLEARNING, METHOD_RANDOM, METRIC_WIN_RATE, METRIC_DRAW_RATE, METRIC_LOSS_RATE, SETTING_EPSILON_STRATEGY
from trainer import train_agent, evaluate_agent
from game import TicTacToeGame
from random_agent import RandomAgent

def run() -> None:
    """Execute the full experiment sweep and write results.csv and training_history.csv."""
    import parameters
    if os.environ.get('SMOKE_TEST') == '1':
        for key, value in SMOKE_OVERRIDES.items():
            setattr(parameters, key, value)
    training_episodes = parameters.TRAINING_EPISODES
    evaluation_episodes = parameters.EVALUATION_EPISODES
    n_repetitions = parameters.N_REPETITIONS
    seeds = parameters.SEEDS
    epsilon_strategy_levels = parameters.EPSILON_STRATEGY_LEVELS
    _REP_SEED_MULTIPLIER: int = 10000
    qlearning_records: list[dict[str, object]] = []
    training_records: list[dict[str, object]] = []
    for epsilon_strategy in epsilon_strategy_levels:
        for rep_index in range(n_repetitions):
            for seed in seeds:
                train_seed = seed + rep_index * _REP_SEED_MULTIPLIER
                agent, history = train_agent(train_seed, epsilon_strategy)
                eval_seed = train_seed + 1
                win_rate, draw_rate, loss_rate = evaluate_agent(agent, evaluation_episodes, eval_seed)
                qlearning_records.append({'setting': f'{SETTING_EPSILON_STRATEGY}={epsilon_strategy}', METRIC_WIN_RATE: win_rate, METRIC_DRAW_RATE: draw_rate, METRIC_LOSS_RATE: loss_rate})
                for block_record in history:
                    training_records.append({'epsilon_strategy': epsilon_strategy, 'seed': train_seed, 'block': block_record['block'], 'start_episode': block_record['start_episode'], 'end_episode': block_record['end_episode'], 'win_rate': block_record['win_rate'], 'draw_rate': block_record['draw_rate'], 'loss_rate': block_record['loss_rate']})
    random_records: list[dict[str, object]] = []
    for rep_index in range(n_repetitions):
        for seed in seeds:
            rng = np.random.default_rng(seed + rep_index * _REP_SEED_MULTIPLIER)
            wins = 0
            draws = 0
            losses = 0
            for _ in range(evaluation_episodes):
                game = TicTacToeGame(use_symmetry=False)
                game.reset()
                last_terminal = False
                last_reward = 0.0
                last_player_won = False
                while not game.is_terminal():
                    current_agent = RandomAgent()
                    actions = game.legal_actions()
                    action = current_agent.select_action(actions, rng)
                    terminal, reward, player_won = game.step(action)
                    if terminal:
                        last_terminal = terminal
                        last_reward = reward
                        last_player_won = player_won
                if last_player_won:
                    wins += 1
                elif last_terminal and last_reward == -1.0:
                    losses += 1
                else:
                    draws += 1
            total = evaluation_episodes
            random_records.append({METRIC_WIN_RATE: wins / total, METRIC_DRAW_RATE: draws / total, METRIC_LOSS_RATE: losses / total})
    metrics = [METRIC_WIN_RATE, METRIC_DRAW_RATE, METRIC_LOSS_RATE]
    result_rows: list[dict[str, object]] = []
    for epsilon_strategy in epsilon_strategy_levels:
        setting = f'{SETTING_EPSILON_STRATEGY}={epsilon_strategy}'
        subset = [r for r in qlearning_records if r['setting'] == setting]
        if subset:
            for metric in metrics:
                values = [float(r[metric]) for r in subset]
                result_rows.append({'method': METHOD_QLEARNING, 'metric': metric, 'value': float(np.mean(values)), 'std_dev': float(np.std(values, ddof=1)) if len(values) > 1 else 0.0, 'n_runs': len(values), 'setting': setting})
    if qlearning_records:
        for metric in metrics:
            values = [float(r[metric]) for r in qlearning_records]
            result_rows.append({'method': METHOD_QLEARNING, 'metric': metric, 'value': float(np.mean(values)), 'std_dev': float(np.std(values, ddof=1)) if len(values) > 1 else 0.0, 'n_runs': len(values), 'setting': ''})
    if random_records:
        for metric in metrics:
            values = [float(r[metric]) for r in random_records]
            result_rows.append({'method': METHOD_RANDOM, 'metric': metric, 'value': float(np.mean(values)), 'std_dev': float(np.std(values, ddof=1)) if len(values) > 1 else 0.0, 'n_runs': len(values), 'setting': ''})
    results_df = pd.DataFrame(result_rows)
    results_df.to_csv('results.csv', index=False)
    training_df = pd.DataFrame(training_records)
    training_df.to_csv('training_history.csv', index=False)
