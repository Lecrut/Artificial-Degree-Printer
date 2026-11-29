"""The main entrypoint for the experiment that executes the full protocol (training and evaluation across multiple seeds), aggregates results, and writes `results.csv`."""
import numpy as np
import pandas as pd
from params import RANDOM_SEEDS, N_EPISODES, N_RUNS, BOARD_SIZE, GAMMA, ALPHA
from trainer import run_training
from evaluator import evaluate_against_random
from qlearner import QLearningAgent
N_STEPS_WINDOW: int = 1000
CONVERGENCE_TOLERANCE: float = 0.05
METRICS_LIST: list[str] = ['win_rate_vs_random', 'draw_rate_vs_random', 'loss_rate_vs_random', 'avg_q_norm', 'final_avg_reward']
METHOD_NAME: str = 'Q-Learning'

def _calculate_convergence_steps(rewards: list[float]) -> int:
    """Calculates the convergence step based on reward stabilization.

    Args:
        rewards: A list of total rewards per episode.

    Returns:
        The index (episode number) where the moving average of rewards stabilizes,
        or the last index if no clear convergence is found within tolerance.
    """
    n: int = len(rewards)
    for i in range(N_STEPS_WINDOW, n):
        window_slice: list[float] = rewards[i - N_STEPS_WINDOW:i]
        if not window_slice:
            continue
        if max(window_slice) - min(window_slice) < CONVERGENCE_TOLERANCE:
            return i
    return n

def run_experiment() -> None:
    """Executes the full experimental protocol. For each seed in `params.RANDOM_SEEDS`: initializes a Q-Learning agent, TicTacToe environment, and random opponent; runs training via `trainer.run_training` with `N_EPISODES`; evaluates the trained agent against the random baseline via `evaluator.evaluate_against_random`. Computes the average normalized Q-values at the end of training. Aggregates results across all seeds to compute mean and standard deviation for each metric. Writes a tidy CSV file named `results.csv` in the workspace root with columns `method,metric,value,std_dev,n_runs`, one row per method (`Q-Learning`) and metric (`win_rate_vs_random`, `draw_rate_vs_random`, `loss_rate_vs_random`, `avg_q_norm`, `final_avg_reward`). Prints final summary to stdout."""
    results_list: list[dict[str, float]] = []
    for seed in RANDOM_SEEDS:
        np.random.seed(seed)
        episode_rewards: list[float] = []
        trained_agent: QLearningAgent | None = None
        try:
            episode_rewards, trained_agent = run_training(n_episodes=N_EPISODES, seed=seed)
        except Exception as e:
            print(f'Error during training for seed {seed}: {e}')
            continue
        if trained_agent is None:
            continue
        eval_metrics: dict[str, int] = evaluate_against_random(agent=trained_agent, n_games=N_RUNS)
        avg_q_norm: float = trained_agent.get_normalized_q_values()
        if len(episode_rewards) > N_STEPS_WINDOW:
            final_avg_reward: float = sum(episode_rewards[-N_STEPS_WINDOW:]) / N_STEPS_WINDOW
        else:
            final_avg_reward: float = sum(episode_rewards) / len(episode_rewards) if episode_rewards else 0.0
        total_games: int = eval_metrics.get('wins', 0) + eval_metrics.get('draws', 0) + eval_metrics.get('losses', 0)
        win_rate: float = eval_metrics.get('wins', 0) / N_RUNS if N_RUNS > 0 else 0.0
        draw_rate: float = eval_metrics.get('draws', 0) / N_RUNS if N_RUNS > 0 else 0.0
        loss_rate: float = eval_metrics.get('losses', 0) / N_RUNS if N_RUNS > 0 else 0.0
        results_list.append({'win_rate_vs_random': win_rate, 'draw_rate_vs_random': draw_rate, 'loss_rate_vs_random': loss_rate, 'avg_q_norm': avg_q_norm, 'final_avg_reward': final_avg_reward})
    if not results_list:
        print('No successful runs to aggregate.')
        df: pd.DataFrame = pd.DataFrame(columns=['method', 'metric', 'value', 'std_dev', 'n_runs'])
        df.to_csv('results.csv', index=False)
        return
    n_seeds: int = len(results_list)
    aggregated: dict[str, object] = {}
    for metric in METRICS_LIST:
        values: list[float] = [r[metric] for r in results_list]
        mean_val: float = sum(values) / len(values)
        std_dev_val: float = np.std(values, ddof=1) if n_seeds > 1 else 0.0
        aggregated[f'{metric}_mean'] = mean_val
        aggregated[f'{metric}_std'] = std_dev_val
    rows: list[list[object]] = []
    for metric_name in METRICS_LIST:
        mean_key: str = f'{metric_name}_mean'
        std_key: str = f'{metric_name}_std'
        rows.append([METHOD_NAME, metric_name, aggregated[mean_key], aggregated[std_key], n_seeds])
    df: pd.DataFrame = pd.DataFrame(rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs'])
    df.to_csv('results.csv', index=False)
    print('Experiment completed. Results written to results.csv')
