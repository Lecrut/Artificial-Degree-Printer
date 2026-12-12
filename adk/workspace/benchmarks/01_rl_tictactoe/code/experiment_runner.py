"""Orchestrates training and evaluation: sweeps Q-Learning hyperparameter configurations, trains agents over multiple seeds, evaluates trained and random agents against a random opponent, detects convergence, aggregates metrics, and writes results.csv."""
import pandas as pd
import numpy as np
from typing import Union
from parameters import ALPHA_VALUES, GAMMA_VALUES, TRAINING_EPISODES, EVALUATION_EPISODES, RANDOM_SEEDS, CONVERGENCE_THRESHOLD, CONVERGENCE_EPISODE_LIMIT, EPSILON_START, REWARD_WIN
from tic_tac_toe_env import TicTacToeEnv, board_to_state, random_legal_action
from q_learning_agent import QLearningAgent
from random_agent import RandomAgent
_RESULTS_FILENAME: str = 'results.csv'

def run_experiment() -> None:
    """Entrypoint that runs the full experiment pipeline and writes results.csv in the workspace root. Sweeps over alpha from ALPHA_VALUES and gamma from GAMMA_VALUES; epsilon is fixed at EPSILON_START. For each (alpha, gamma) configuration, for each seed in RANDOM_SEEDS: trains a fresh QLearningAgent(alpha, gamma, EPSILON_START, seed) via train_agent, then evaluates the trained agent via evaluate_agent. After all q_learning seeds, evaluates a RandomAgent via evaluate_agent to obtain the random baseline win rate. Conditions varied: alpha and gamma — keys of the 'setting' column are formatted as 'alpha=<v>;gamma=<v>'; one row per unique configuration plus an aggregate row with empty setting. Method values written to the 'method' column are exactly 'q_learning' and 'random' (matching the hypothesis). Metrics: win_rate (mean across seeds, float in [0.0, 1.0]) measured for both q_learning and random; convergence_episodes (median across seeds per setting; aggregate row is the mean of per-setting medians) measured for q_learning only (random baseline has no convergence). Optional columns: std_dev (standard deviation of win_rate across seeds for q_learning), n_runs (number of seeds, len(RANDOM_SEEDS)), setting. Each row has columns method, metric, value and optionally std_dev, n_runs, setting. Returns None."""
    n_seeds: int = len(RANDOM_SEEDS)
    setting_rows: list[dict[str, object]] = []
    per_config_convergence: list[float] = []
    per_config_win_rates: list[tuple[float, float, int]] = []
    rand_win_rates_all: list[float] = []
    for alpha in ALPHA_VALUES:
        for gamma in GAMMA_VALUES:
            setting: str = f'alpha={alpha};gamma={gamma}'
            ql_win_rates: list[float] = []
            ql_conv_episodes: list[int] = []
            rand_win_rates: list[float] = []
            for seed in RANDOM_SEEDS:
                env = TicTacToeEnv()
                agent = QLearningAgent(alpha=alpha, gamma=gamma, epsilon=EPSILON_START, seed=seed)
                conv_ep = train_agent(env, agent, TRAINING_EPISODES, seed)
                ql_conv_episodes.append(conv_ep)
                win_rate = evaluate_agent(env, agent, EVALUATION_EPISODES, seed)
                ql_win_rates.append(win_rate)
            for seed in RANDOM_SEEDS:
                env_rand = TicTacToeEnv()
                rand_agent = RandomAgent(seed=seed)
                win_rate = evaluate_agent(env_rand, rand_agent, EVALUATION_EPISODES, seed)
                rand_win_rates.append(win_rate)
            mean_ql_wr = float(np.mean(ql_win_rates))
            std_ql_wr = float(np.std(ql_win_rates, ddof=1)) if len(ql_win_rates) > 1 else 0.0
            median_conv = float(np.median(ql_conv_episodes))
            mean_rand_wr = float(np.mean(rand_win_rates))
            setting_rows.append({'method': 'q_learning', 'metric': 'win_rate', 'value': mean_ql_wr, 'std_dev': std_ql_wr, 'n_runs': n_seeds, 'setting': setting})
            setting_rows.append({'method': 'q_learning', 'metric': 'convergence_episodes', 'value': median_conv, 'n_runs': n_seeds, 'setting': setting})
            setting_rows.append({'method': 'random', 'metric': 'win_rate', 'value': mean_rand_wr, 'n_runs': n_seeds, 'setting': setting})
            per_config_convergence.append(median_conv)
            per_config_win_rates.append((mean_ql_wr, std_ql_wr, n_seeds))
            rand_win_rates_all.extend(rand_win_rates)
    agg_mean_ql_wr = float(np.mean([v for v, _, _ in per_config_win_rates]))
    if len(per_config_win_rates) > 0:
        between_vars = [(v - agg_mean_ql_wr) ** 2 for v, _, _ in per_config_win_rates]
        pop_vars = [s * s * (n - 1) / n if n > 1 else 0.0 for _, s, n in per_config_win_rates]
        agg_ql_wr_std = float(np.sqrt(np.mean(pop_vars) + np.mean(between_vars)))
    else:
        agg_ql_wr_std = 0.0
    total_n_ql = n_seeds * len(per_config_win_rates)
    agg_mean_conv = float(np.mean(per_config_convergence)) if per_config_convergence else -1.0
    total_n_rand = len(rand_win_rates_all)
    agg_mean_rand_wr = float(np.mean(rand_win_rates_all))
    agg_rows: list[dict[str, object]] = [{'method': 'q_learning', 'metric': 'win_rate', 'value': agg_mean_ql_wr, 'std_dev': agg_ql_wr_std, 'n_runs': total_n_ql, 'setting': ''}, {'method': 'q_learning', 'metric': 'convergence_episodes', 'value': agg_mean_conv, 'n_runs': total_n_ql, 'setting': ''}, {'method': 'random', 'metric': 'win_rate', 'value': agg_mean_rand_wr, 'n_runs': total_n_rand, 'setting': ''}]
    all_rows = setting_rows + agg_rows
    df = pd.DataFrame(all_rows)
    df.to_csv(_RESULTS_FILENAME, index=False)

def train_agent(env: TicTacToeEnv, agent: QLearningAgent, episodes: int, seed: int) -> int:
    """Runs a training loop for the given number of episodes on the provided environment with the QLearningAgent playing as env.agent_player against a random opponent. Creates a local numpy RNG via np.random.default_rng(seed) for the opponent's move selection; two calls with the same seed produce the same opponent behaviour. Each episode begins with env.reset() (no seed argument). The loop manages explicit turn alternation: while not env.is_terminal(), if env.current_player == env.agent_player, encodes the current board (observation from env.reset or previous env.step) to an integer state via board_to_state(board, env.agent_player), selects an action via agent.select_action(state_int), validates the action is in env.get_legal_actions() (if invalid, replaces with a random legal action from env.get_legal_actions()), calls env.step(action) which applies the agent's move and alternates current_player; then if not terminated and env.current_player != env.agent_player, obtains legal actions from env.get_legal_actions(), selects a random opponent action via random_legal_action(legal_actions, rng), calls env.step(opponent_action) which applies the opponent's move and alternates current_player back. Encodes the next board via board_to_state(next_board, env.agent_player) and calls agent.update(state_int, action, reward, next_state_int, terminated) after each step where reward is the float returned by env.step. At episode end, records a win if env.last_reward == REWARD_WIN (imported from parameters). After each episode, calls agent.decay_epsilon(). Tracks convergence: after each episode, computes the win fraction over the last min(CONVERGENCE_EPISODE_LIMIT, episodes_completed) episodes; the first 1-based episode index where this fraction >= CONVERGENCE_THRESHOLD is the convergence point and training stops early. Returns the convergence episode (1-based int) if reached within the budget, or -1 if not converged within the given number of episodes. If episodes is 0, returns -1 without running any episodes."""
    if episodes == 0:
        return -1
    rng: np.random.Generator = np.random.default_rng(seed)
    win_history: list[float] = []
    for episode_idx in range(1, episodes + 1):
        observation, _ = env.reset()
        while not env.is_terminal():
            if env.current_player == env.agent_player:
                state_int: int = board_to_state(observation, env.agent_player)
                action: int = agent.select_action(state_int)
                legal_actions: list[int] = env.get_legal_actions()
                if action not in legal_actions:
                    action = random_legal_action(legal_actions, rng)
                result = env.step(action)
                next_board: np.ndarray = result[0]
                reward: float = result[1]
                terminated: bool = result[2]
                next_state_int: int = board_to_state(next_board, env.agent_player)
                agent.update(state_int, action, reward, next_state_int, terminated)
            else:
                legal_actions = env.get_legal_actions()
                opponent_action: int = random_legal_action(legal_actions, rng)
                result = env.step(opponent_action)
                terminated = result[2]
            observation = result[0]
        win_history.append(1.0 if env.last_reward == REWARD_WIN else 0.0)
        agent.decay_epsilon()
        window_size: int = min(CONVERGENCE_EPISODE_LIMIT, episode_idx)
        win_fraction: float = float(np.mean(win_history[-window_size:]))
        if win_fraction >= CONVERGENCE_THRESHOLD:
            return episode_idx
    return -1

def evaluate_agent(env: TicTacToeEnv, agent: Union[QLearningAgent, RandomAgent], episodes: int, seed: int) -> float:
    """Evaluates the given agent over the specified number of episodes against a random opponent in explicit turn-alternating loops. The agent parameter accepts either a QLearningAgent or a RandomAgent. QLearningAgent.select_action expects an integer state encoded via board_to_state(board, env.agent_player). RandomAgent.select_action expects the board observation (numpy array of shape (9,), values in {-1, 0, 1}) directly. The function determines which interface to use via isinstance checks: if agent is a QLearningAgent, it encodes the board via board_to_state and calls agent.select_action(state_int); if agent is a RandomAgent, it calls agent.select_action(board) directly with the board observation. After obtaining the action, it validates the action is in env.get_legal_actions() (if invalid, replaces with a random legal action from env.get_legal_actions()), then calls env.step(action). Opponent moves are selected via env.get_legal_actions() and random_legal_action(legal_actions, rng). Creates a local numpy RNG via np.random.default_rng(seed) for the opponent. For each episode: calls env.reset(); enters a loop while not env.is_terminal() managing explicit turn alternation as described. No Q-table updates or epsilon decay occur during evaluation. After the episode ends, reads env.last_reward and records a win if it equals REWARD_WIN (imported from parameters), otherwise records 0.0 (covers loss and draw). Returns the mean win rate across all episodes, a float in [0.0, 1.0]. If episodes is 0, returns 0.0."""
    if episodes == 0:
        return 0.0
    rng: np.random.Generator = np.random.default_rng(seed)
    win_count: int = 0
    for _ in range(episodes):
        observation, _info = env.reset()
        while not env.is_terminal():
            if env.current_player == env.agent_player:
                if isinstance(agent, QLearningAgent):
                    state_int: int = board_to_state(observation, env.agent_player)
                    action: int = agent.select_action(state_int)
                else:
                    action = agent.select_action(observation)
                legal_actions: list[int] = env.get_legal_actions()
                if action not in legal_actions:
                    action = random_legal_action(legal_actions, rng)
                result = env.step(action)
                observation = result[0]
            else:
                legal_actions = env.get_legal_actions()
                opponent_action: int = random_legal_action(legal_actions, rng)
                result = env.step(opponent_action)
                observation = result[0]
        if env.last_reward == REWARD_WIN:
            win_count += 1
    return float(win_count) / float(episodes)

def _get_attribute(obj: object, *names: str) -> object:
    """Returns the first existing attribute from a list of candidate names."""
    for name in names:
        if hasattr(obj, name):
            return getattr(obj, name)
    return None
