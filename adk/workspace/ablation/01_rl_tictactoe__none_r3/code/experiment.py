"""Experiment entrypoint that sweeps over all epsilon schedule configurations and repetitions, trains and evaluates Q-Learning agents against a random opponent, additionally evaluates a RandomAgent baseline, aggregates results and writes results.csv with method names matching the hypothesis declaration."""
import numpy as np
import pandas as pd
import parameters
from tic_tac_toe_env import TicTacToeEnv, PLAYER_X, PLAYER_O
from q_learning_agent import QLearningAgent
from random_agent import RandomAgent
from trainer import record_training_progress
from evaluator import evaluate_agent, compute_confidence_interval
SMOKE_MODE: bool = False
CHECKPOINT_INTERVAL: int = 100
RESULTS_FILENAME: str = 'results.csv'
HYPOTHESIS_METHOD: str = 'q_learning_decaying_epsilon'
BASELINE_METHOD: str = 'random_agent'
DECAYING_SCHEDULES: list[str] = ['linear', 'exponential']
FIXED_SCHEDULE: str = 'fixed'

def run_experiment() -> None:
    """Orchestrates the full experimental sweep and writes results.csv to the current working directory."""
    if SMOKE_MODE:
        training_episodes = parameters.SMOKE_TRAINING_EPISODES
        evaluation_episodes = parameters.SMOKE_EVALUATION_EPISODES
        seeds = parameters.SMOKE_RANDOM_SEEDS
    else:
        training_episodes = parameters.TRAINING_EPISODES
        evaluation_episodes = parameters.EVALUATION_EPISODES
        seeds = parameters.RANDOM_SEEDS
    schedule_levels = parameters.EPSILON_SCHEDULE_LEVELS
    raw_rows: list[dict[str, str | float | int]] = []
    for level in schedule_levels:
        schedule_type: str = str(level['epsilon_schedule'])
        epsilon_start: float = float(level['epsilon_start'])
        epsilon_min: float = float(level['epsilon_min'])
        epsilon_decay: float = float(level['epsilon_decay'])
        if schedule_type == FIXED_SCHEDULE:
            method_name: str = 'q_learning_fixed_epsilon'
        elif schedule_type in DECAYING_SCHEDULES:
            method_name = HYPOTHESIS_METHOD
        else:
            method_name = schedule_type
        setting_str = f'epsilon_schedule={schedule_type};epsilon_start={epsilon_start};epsilon_min={epsilon_min};epsilon_decay={epsilon_decay}'
        all_win_rates: list[float] = []
        all_draw_rates: list[float] = []
        all_loss_rates: list[float] = []
        all_training_win_rates: list[float] = []
        for seed in seeds:
            env = TicTacToeEnv()
            rng = np.random.default_rng(seed)
            agent = QLearningAgent(env=env, alpha=parameters.ALPHA, gamma=parameters.GAMMA, epsilon_schedule=schedule_type, epsilon_start=epsilon_start, epsilon_min=epsilon_min, epsilon_decay=epsilon_decay, total_episodes=training_episodes, rng=rng)
            opponent_rng = np.random.default_rng(seed + 1)
            opponent = RandomAgent(env, opponent_rng)
            progress = record_training_progress(agent, opponent, env, training_episodes, CHECKPOINT_INTERVAL, rng)
            if progress:
                final_training_win_rate = float(progress[-1]['win_rate'])
            else:
                final_training_win_rate = 0.0
            all_training_win_rates.append(final_training_win_rate)
            agent.current_epsilon = 0.0
            eval_rng = np.random.default_rng(seed + 3)
            eval_results = evaluate_agent(env, agent, opponent, evaluation_episodes, eval_rng)
            all_win_rates.append(float(eval_results['win_rate']))
            all_draw_rates.append(float(eval_results['draw_rate']))
            all_loss_rates.append(float(eval_results['loss_rate']))
        n_ql_runs = len(seeds)
        metric_values: list[tuple[str, list[float]]] = [('win_rate', all_win_rates), ('draw_rate', all_draw_rates), ('loss_rate', all_loss_rates), ('training_win_rate', all_training_win_rates)]
        for metric_name, values in metric_values:
            values_arr = np.array(values, dtype=np.float64)
            mean_val = float(np.mean(values_arr))
            std_val = float(np.std(values_arr, ddof=1)) if n_ql_runs > 1 else 0.0
            raw_rows.append({'method': method_name, 'metric': metric_name, 'value': mean_val, 'std_dev': std_val, 'n_runs': n_ql_runs, 'setting': setting_str})
    all_bl_wins: list[float] = []
    all_bl_draws: list[float] = []
    all_bl_losses: list[float] = []
    for seed in seeds:
        env = TicTacToeEnv()
        rng_x = np.random.default_rng(seed)
        rng_o = np.random.default_rng(seed + 1)
        agent_x = RandomAgent(env, rng_x)
        agent_o = RandomAgent(env, rng_o)
        bl_wins = 0
        bl_draws = 0
        bl_losses = 0
        for _ in range(evaluation_episodes):
            _state, _current_player = env.reset()
            terminated = False
            while not terminated:
                current_player = _current_player
                if current_player == PLAYER_X:
                    action = agent_x.select_action(_state)
                else:
                    action = agent_o.select_action(_state)
                _state, reward, terminated, _current_player = env.step(action)
            if reward == 1.0:
                bl_wins += 1
            elif reward == -1.0:
                bl_losses += 1
            else:
                bl_draws += 1
        all_bl_wins.append(float(bl_wins) / evaluation_episodes)
        all_bl_draws.append(float(bl_draws) / evaluation_episodes)
        all_bl_losses.append(float(bl_losses) / evaluation_episodes)
    n_bl_runs = len(seeds)
    bl_metrics: list[tuple[str, list[float]]] = [('win_rate', all_bl_wins), ('draw_rate', all_bl_draws), ('loss_rate', all_bl_losses)]
    for metric_name, values in bl_metrics:
        values_arr = np.array(values, dtype=np.float64)
        mean_val = float(np.mean(values_arr))
        std_val = float(np.std(values_arr, ddof=1)) if n_bl_runs > 1 else 0.0
        raw_rows.append({'method': BASELINE_METHOD, 'metric': metric_name, 'value': mean_val, 'std_dev': std_val, 'n_runs': n_bl_runs, 'setting': ''})
    final_rows: list[dict[str, str | float | int]] = []
    seen_methods: list[str] = []
    for row in raw_rows:
        method: str = str(row['method'])
        if method not in seen_methods:
            seen_methods.append(method)
    for method_name in seen_methods:
        method_rows = [r for r in raw_rows if str(r['method']) == method_name]
        metrics_in_method = list(dict.fromkeys((str(r['metric']) for r in method_rows)))
        for metric_name in metrics_in_method:
            metric_rows = [r for r in method_rows if str(r['metric']) == metric_name]
            for r in metric_rows:
                if str(r['setting']):
                    final_rows.append(r)
            all_values = np.array([r['value'] for r in metric_rows], dtype=np.float64)
            all_n_runs = sum((int(r['n_runs']) for r in metric_rows))
            grand_mean = float(np.mean(all_values))
            grand_std = float(np.std(all_values, ddof=1)) if len(metric_rows) > 1 else 0.0
            final_rows.append({'method': method_name, 'metric': metric_name, 'value': grand_mean, 'std_dev': grand_std, 'n_runs': all_n_runs, 'setting': ''})
    df = pd.DataFrame(final_rows)
    df.to_csv(RESULTS_FILENAME, index=False)
