"""Orchestrates the training and evaluation pipeline: trains a Q-Learning agent in self-play against a random opponent with alternating roles, periodically evaluates win-rate of both agents, and records convergence metrics (win_rate, episodes_to_threshold) per seed and exploration strategy."""
from parameters import EXPLORATION_STRATEGIES, N_SEEDS, TRAINING_EPISODES, EVALUATION_EPISODES, EVALUATION_INTERVAL, N_RANDOM_EPISODES
from tic_tac_toe import TicTacToeEnv, PLAYER_X, PLAYER_O
from random_agent import RandomAgent, evaluate_random_as_agent
from q_learning_agent import QLearningAgent

def train_and_evaluate(strategy: str, seed: int) -> list[tuple[int, float, float, bool]]:
    """Trains a QLearningAgent using the given exploration strategy in self-play against a RandomAgent over TRAINING_EPISODES episodes."""
    from parameters import WIN_RATE_THRESHOLD
    agent = QLearningAgent(strategy, seed)
    env = TicTacToeEnv()
    opponent = RandomAgent(seed)
    results: list[tuple[int, float, float, bool]] = []
    threshold_reached = False
    all_win_rates: list[float] = []
    training_seed = seed * 10000
    _episodes_completed = 0
    _eval_idx = 0
    while _episodes_completed < TRAINING_EPISODES:
        _interval_size = min(EVALUATION_INTERVAL, TRAINING_EPISODES - _episodes_completed)
        _train_as_x(agent, env, opponent, _interval_size, training_seed)
        training_seed += _interval_size * 100
        _train_as_o(agent, env, opponent, _interval_size, training_seed)
        training_seed += _interval_size * 100
        _episodes_completed += _interval_size
        _eval_seed_x = seed * 100000 + _eval_idx * 2000
        _, _win_rate_o, _ = evaluate_random_as_agent(env, agent.select_action, opponent.select_action, N_RANDOM_EPISODES, _eval_seed_x)
        _q_win_rate_as_x = 1.0 - _win_rate_o
        _eval_seed_o = _eval_seed_x + 1000
        _win_rate_x, _, _ = evaluate_random_as_agent(env, opponent.select_action, agent.select_action, N_RANDOM_EPISODES, _eval_seed_o)
        all_win_rates.append(_q_win_rate_as_x)
        _cumulative_win_rate = sum(all_win_rates) / len(all_win_rates)
        if _cumulative_win_rate >= WIN_RATE_THRESHOLD:
            threshold_reached = True
        results.append((_episodes_completed, _q_win_rate_as_x, _win_rate_x, threshold_reached))
        _eval_idx += 1
    return results

def run_all_experiments() -> list[dict[str, object]]:
    """Runs train_and_evaluate for every strategy in EXPLORATION_STRATEGIES and every seed in range(N_SEEDS), producing len(EXPLORATION_STRATEGIES) * N_SEEDS training runs. Aggregates the per-seed results into a flat list of metric records. Each record is a dict with exactly the keys: 'method' (str: the exploration strategy name), 'metric' (str: 'win_rate' or 'episodes_to_threshold'), 'value' (float: the aggregated metric value), 'std_dev' (float: standard deviation across seeds, or 0.0 for a single seed), 'n_runs' (int: number of seeds contributing), 'setting' (str: empty string for aggregate rows, or a key=value string describing the evaluation episode for per-episode rows). For the 'win_rate' metric: an aggregate row (setting='') contains the mean and standard deviation across all seeds of the final q_win_rate_as_x at episode TRAINING_EPISODES; per-episode rows (setting='episode=<N>') contain the mean and standard deviation across seeds of q_win_rate_as_x at each evaluation point. For the 'episodes_to_threshold' metric: a single aggregate row per method (setting='') where value is the mean episodes_to_threshold across seeds and std_dev is the standard deviation; if a seed never reaches WIN_RATE_THRESHOLD within TRAINING_EPISODES, episodes_to_threshold for that seed is recorded as TRAINING_EPISODES. The returned list is ordered by method (in EXPLORATION_STRATEGIES order), then by metric ('win_rate' before 'episodes_to_threshold'), then by episode (ascending for per-episode win_rate rows, aggregate win_rate last), with the episodes_to_threshold aggregate row at the end."""
    import numpy as np
    from parameters import WIN_RATE_THRESHOLD, TRAINING_EPISODES
    all_records: list[dict[str, object]] = []
    for strategy in EXPLORATION_STRATEGIES:
        per_seed_results: list[list[tuple[int, float, float, bool]]] = []
        episodes_to_threshold_per_seed: list[int] = []
        for seed in range(N_SEEDS):
            seed_results = train_and_evaluate(strategy, seed)
            per_seed_results.append(seed_results)
            eps_threshold = TRAINING_EPISODES
            for episode, _qwr_x, _qwr_o, reached in seed_results:
                if reached:
                    eps_threshold = episode
                    break
            episodes_to_threshold_per_seed.append(eps_threshold)
        n_eval_points = len(per_seed_results[0]) if per_seed_results else 0
        for idx in range(n_eval_points):
            win_rates_at_ep = np.array([seed_results[idx][1] for seed_results in per_seed_results], dtype=float)
            episode_num = per_seed_results[0][idx][0]
            all_records.append({'method': strategy, 'metric': 'win_rate', 'value': float(np.mean(win_rates_at_ep)), 'std_dev': float(np.std(win_rates_at_ep, ddof=1)) if N_SEEDS > 1 else 0.0, 'n_runs': N_SEEDS, 'setting': f'episode={episode_num}'})
        final_win_rates = np.array([seed_results[-1][1] for seed_results in per_seed_results], dtype=float)
        all_records.append({'method': strategy, 'metric': 'win_rate', 'value': float(np.mean(final_win_rates)), 'std_dev': float(np.std(final_win_rates, ddof=1)) if N_SEEDS > 1 else 0.0, 'n_runs': N_SEEDS, 'setting': ''})
        eps_arr = np.array(episodes_to_threshold_per_seed, dtype=float)
        all_records.append({'method': strategy, 'metric': 'episodes_to_threshold', 'value': float(np.mean(eps_arr)), 'std_dev': float(np.std(eps_arr, ddof=1)) if N_SEEDS > 1 else 0.0, 'n_runs': N_SEEDS, 'setting': ''})
    return all_records

def _train_as_x(agent: QLearningAgent, env: TicTacToeEnv, opponent: RandomAgent, n_episodes: int, base_seed: int) -> None:
    """Trains the agent playing as PLAYER_X against the opponent for n_episodes."""
    from tic_tac_toe import REWARD_STEP
    for ep in range(n_episodes):
        observation, current_player = env.reset(seed=base_seed + ep)
        done = False
        agent_actions: list[tuple[tuple[int, ...], int, tuple[int, ...]]] = []
        while not done:
            if current_player == PLAYER_X:
                action = agent.select_action(observation, current_player)
                observation_next, cp, reward, terminated, truncated, info = env.step(action)
                agent_actions.append((observation, action, observation_next))
            else:
                opponent_action = opponent.select_action(observation, current_player)
                observation_next, cp, reward, terminated, truncated, info = env.step(opponent_action)
            done = terminated or truncated
            current_player = cp
            observation = observation_next
        if 'winner' not in info:
            raise KeyError("Environment failed to report 'winner' in info dict")
        winner = info['winner']
        if winner == PLAYER_X:
            terminal_reward = 1.0
        elif winner == PLAYER_O:
            terminal_reward = -1.0
        else:
            terminal_reward = 0.0
        for obs, act, obs_next in agent_actions[:-1]:
            agent.update(obs, act, REWARD_STEP, obs_next, False)
        if agent_actions:
            obs, act, obs_next = agent_actions[-1]
            agent.update(obs, act, terminal_reward, obs_next, True)

def _train_as_o(agent: QLearningAgent, env: TicTacToeEnv, opponent: RandomAgent, n_episodes: int, base_seed: int) -> None:
    """Trains the agent playing as PLAYER_O against the opponent for n_episodes."""
    from tic_tac_toe import REWARD_STEP
    for ep in range(n_episodes):
        observation, current_player = env.reset(seed=base_seed + ep)
        done = False
        agent_actions: list[tuple[tuple[int, ...], int, tuple[int, ...]]] = []
        while not done:
            if current_player == PLAYER_X:
                opponent_action = opponent.select_action(observation, current_player)
                observation_next, cp, _, terminated, truncated, info = env.step(opponent_action)
            else:
                action = agent.select_action(observation, current_player)
                observation_next, cp, _, terminated, truncated, info = env.step(action)
                agent_actions.append((observation, action, observation_next))
            done = terminated or truncated
            current_player = cp
            observation = observation_next
        if 'winner' not in info:
            raise KeyError("Environment failed to report 'winner' in info dict")
        winner = info['winner']
        if winner == PLAYER_O:
            terminal_reward = 1.0
        elif winner == PLAYER_X:
            terminal_reward = -1.0
        else:
            terminal_reward = 0.0
        for obs, act, obs_next in agent_actions[:-1]:
            agent.update(obs, act, REWARD_STEP, obs_next, False)
        if agent_actions:
            obs, act, obs_next = agent_actions[-1]
            agent.update(obs, act, terminal_reward, obs_next, True)
