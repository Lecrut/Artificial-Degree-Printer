"""Executes the Q-Learning training and evaluation experiment for Tic-Tac-Toe, aggregating results across multiple seeds and writing them to a CSV file."""
import pandas as pd
import numpy as np
from src.trainer import train_agent
from src.evaluator import evaluate_agents
from src.q_agent import QLearningAgent
from src.random_agent import RandomAgent
from academic_blueprint.parameters import SEEDS, EVALUATION_EPISODES, TRAINING_EPISODES

def run_experiment() -> None:
    """Runs the full experiment pipeline: for each seed in SEEDS, trains a QLearningAgent and evaluates it, and evaluates a RandomAgent baseline. Computes the mean and standard deviation of 'win_rate' and 'draw_rate' for both methods (q_learning, random_agent) across seeds. Writes results to 'results.csv' in the workspace root with columns 'method', 'metric', 'value', 'std_dev', and 'n_runs', containing one row for each method-metric combination."""
    q_win_rates: list[float] = []
    q_draw_rates: list[float] = []
    random_win_rates: list[float] = []
    random_draw_rates: list[float] = []
    for seed in SEEDS:
        agent = train_agent(episode_count=TRAINING_EPISODES, seed=seed)
        q_results = evaluate_agents(agent, seed=seed)
        q_win_rates.append(q_results['win_rate'])
        q_draw_rates.append(q_results['draw_rate'])
        random_agent = RandomAgent(seed=seed)
        random_results = evaluate_agents(random_agent, seed=seed)
        random_win_rates.append(random_results['win_rate'])
        random_draw_rates.append(random_results['draw_rate'])
    data: list[dict[str, object]] = []
    n_runs: int = len(SEEDS)

    def _add_metric(method: str, metric: str, values: list[float]) -> None:
        mean_val: float = float(np.mean(values))
        std_val: float = float(np.std(values, ddof=0))
        data.append({'method': method, 'metric': metric, 'value': mean_val, 'std_dev': std_val, 'n_runs': n_runs})
    _add_metric('q_learning', 'win_rate', q_win_rates)
    _add_metric('q_learning', 'draw_rate', q_draw_rates)
    _add_metric('random_agent', 'win_rate', random_win_rates)
    _add_metric('random_agent', 'draw_rate', random_draw_rates)
    df = pd.DataFrame(data)
    df.to_csv('results.csv', index=False)
