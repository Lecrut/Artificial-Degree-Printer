import random
from typing import Any
import numpy as np
import pandas as pd
from academic_blueprint.parameters import N_EPISODES_PER_RUN, N_RUNS, SEEDS, EVAL_EPISODES, ALPHA, GAMMA, EPSILON_START, EPSILON_END, EPSILON_DECAY, EPSILON_DECAY_INTERVAL
from tictactoe.game import TicTacToeGame
from tictactoe.qlearning import QLearningAgent
from tictactoe.random_player import RandomPlayer
TUNED_ALPHA: float = 0.2
TUNED_GAMMA: float = 0.95
OPPO_TRAIN_SEED_OFFSET: int = 1000
OPPO_EVAL_SEED_OFFSET: int = 2000
STDEV_MIN_RUNS: int = 2

def _get_board_str(game: TicTacToeGame) -> str:
    """Converts the game board state to a string representation."""
    return ''.join(game.board)

def _train_agent(agent: QLearningAgent, game: TicTacToeGame, episodes: int) -> list[float]:
    """Trains the agent using its internal training loop against a random opponent."""
    return agent.train(game, episodes)

def _evaluate_agent(agent: QLearningAgent | RandomPlayer, game: TicTacToeGame, opponent: RandomPlayer, episodes: int) -> tuple[float, float]:
    """Evaluates the agent against a random opponent over a fixed number of episodes."""
    wins = 0
    total_reward = 0.0
    for _ in range(episodes):
        game.reset()
        done = False
        while not done:
            valid_actions = game.get_valid_actions()
            if not valid_actions:
                break
            agent_action = agent.get_action(game)
            reward, _, done, info = game.step(agent_action)
            if done:
                winner = info.get('winner')
                if winner == 'X':
                    final_reward = 1.0
                    wins += 1
                elif winner == 'O':
                    final_reward = -1.0
                else:
                    final_reward = 0.0
                total_reward += final_reward
                break
            opp_valid_actions = game.get_valid_actions()
            if not opp_valid_actions:
                break
            opp_action = opponent.get_action(game)
            _, _, done, info_opp = game.step(opp_action)
            if done:
                winner = info_opp.get('winner')
                if winner == 'X':
                    final_reward = 1.0
                    wins += 1
                elif winner == 'O':
                    final_reward = -1.0
                else:
                    final_reward = 0.0
                total_reward += final_reward
                break
    win_rate = wins / episodes if episodes > 0 else 0.0
    avg_reward = total_reward / episodes if episodes > 0 else 0.0
    return (win_rate, avg_reward)

def run_experiment() -> None:
    """Executes the full experimental procedure to test the research hypothesis. It compares a tuned Q-Learning agent against a default Q-Learning agent and a random baseline. The experiment varies the learning parameters (specifically alpha and gamma) to test the hypothesis, while epsilon decay is fixed according to the defined parameters. For each configuration (method) and each seed in SEEDS, it performs training and evaluation. It writes the aggregated results to a file named 'results.csv' in the current working directory. The CSV file contains rows with columns: 'method' (str, e.g., 'qlearn_tuned', 'qlearn_default', 'random'), 'metric' (str, 'win_rate' or 'avg_reward'), 'value' (float), 'std_dev' (float), 'n_runs' (int), and 'setting' (str, describing the parameter values or empty for the aggregate row). The 'method' values are: 'qlearn_tuned' (hyperparameters optimized for performance, e.g., alpha=0.2, gamma=0.95), 'qlearn_default' (parameters defined in academic_blueprint.parameters), and 'random' (RandomPlayer). The 'setting' column contains a string representation of the specific parameters used for that run, or is empty for the aggregate row that summarizes all runs for a given method and metric. The function uses the TicTacToeGame, QLearningAgent, and RandomPlayer classes to simulate the games. It ensures reproducibility by using the seeds from the parameters module. The function returns None."""
    results_data: list[dict] = []
    methods = ['random', 'qlearn_default', 'qlearn_tuned']
    metrics = ['win_rate', 'avg_reward']
    seed_results: dict[str, dict[str, list[float]]] = {m: {met: [] for met in metrics} for m in methods}
    for seed in SEEDS:
        agent_random = RandomPlayer(seed=seed)
        opponent_random = RandomPlayer(seed=seed + OPPO_TRAIN_SEED_OFFSET)
        game_eval = TicTacToeGame()
        win_rate_r, avg_reward_r = _evaluate_agent(agent_random, game_eval, opponent_random, EVAL_EPISODES)
        results_data.append({'method': 'random', 'metric': 'win_rate', 'value': win_rate_r, 'std_dev': 0.0, 'n_runs': 1, 'setting': f'seed={seed}'})
        results_data.append({'method': 'random', 'metric': 'avg_reward', 'value': avg_reward_r, 'std_dev': 0.0, 'n_runs': 1, 'setting': f'seed={seed}'})
        seed_results['random']['win_rate'].append(win_rate_r)
        seed_results['random']['avg_reward'].append(avg_reward_r)
        agent_default = QLearningAgent(alpha=ALPHA, gamma=GAMMA, epsilon=EPSILON_START, decay=EPSILON_DECAY, decay_interval=EPSILON_DECAY_INTERVAL)
        game_train = TicTacToeGame()
        _train_agent(agent_default, game_train, N_EPISODES_PER_RUN)
        original_epsilon = agent_default.epsilon
        agent_default.epsilon = EPSILON_END
        opponent_eval_default = RandomPlayer(seed=seed + OPPO_EVAL_SEED_OFFSET)
        game_eval_def = TicTacToeGame()
        win_rate_def, avg_reward_def = _evaluate_agent(agent_default, game_eval_def, opponent_eval_default, EVAL_EPISODES)
        agent_default.epsilon = original_epsilon
        results_data.append({'method': 'qlearn_default', 'metric': 'win_rate', 'value': win_rate_def, 'std_dev': 0.0, 'n_runs': 1, 'setting': f'alpha={ALPHA};gamma={GAMMA};seed={seed}'})
        results_data.append({'method': 'qlearn_default', 'metric': 'avg_reward', 'value': avg_reward_def, 'std_dev': 0.0, 'n_runs': 1, 'setting': f'alpha={ALPHA};gamma={GAMMA};seed={seed}'})
        seed_results['qlearn_default']['win_rate'].append(win_rate_def)
        seed_results['qlearn_default']['avg_reward'].append(avg_reward_def)
        agent_tuned = QLearningAgent(alpha=TUNED_ALPHA, gamma=TUNED_GAMMA, epsilon=EPSILON_START, decay=EPSILON_DECAY, decay_interval=EPSILON_DECAY_INTERVAL)
        game_train_tuned = TicTacToeGame()
        _train_agent(agent_tuned, game_train_tuned, N_EPISODES_PER_RUN)
        original_epsilon_tuned = agent_tuned.epsilon
        agent_tuned.epsilon = EPSILON_END
        opponent_eval_tuned = RandomPlayer(seed=seed + OPPO_EVAL_SEED_OFFSET)
        game_eval_tuned = TicTacToeGame()
        win_rate_tun, avg_reward_tun = _evaluate_agent(agent_tuned, game_eval_tuned, opponent_eval_tuned, EVAL_EPISODES)
        agent_tuned.epsilon = original_epsilon_tuned
        results_data.append({'method': 'qlearn_tuned', 'metric': 'win_rate', 'value': win_rate_tun, 'std_dev': 0.0, 'n_runs': 1, 'setting': f'alpha={TUNED_ALPHA};gamma={TUNED_GAMMA};seed={seed}'})
        results_data.append({'method': 'qlearn_tuned', 'metric': 'avg_reward', 'value': avg_reward_tun, 'std_dev': 0.0, 'n_runs': 1, 'setting': f'alpha={TUNED_ALPHA};gamma={TUNED_GAMMA};seed={seed}'})
        seed_results['qlearn_tuned']['win_rate'].append(win_rate_tun)
        seed_results['qlearn_tuned']['avg_reward'].append(avg_reward_tun)
    for method in methods:
        for metric in metrics:
            values = seed_results[method][metric]
            if not values:
                continue
            mean_val = float(np.mean(values))
            n = len(values)
            if n >= STDEV_MIN_RUNS:
                std_val = float(np.std(values, ddof=1))
            else:
                std_val = 0.0
            aggregate_row = {'method': method, 'metric': metric, 'value': mean_val, 'std_dev': std_val, 'n_runs': n, 'setting': ''}
            results_data.append(aggregate_row)
    df = pd.DataFrame(results_data)
    df = df[['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']]
    df.to_csv('results.csv', index=False)
