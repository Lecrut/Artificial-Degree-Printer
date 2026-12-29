"""Orchestrates the training loop: creates game, Q-Learning agent and random opponent, runs episodes, updates Q-values, and records win rate at evaluation checkpoints during training."""
import numpy as np
from parameters import TRAINING_EPISODES, EVALUATION_EPISODES, EVAL_INTERVAL
from game import TicTacToe, PLAYER, OPPONENT
from agents import QLearningAgent, RandomAgent

def train_agent(epsilon_initial: float, decay_schedule: str, seed: int, training_episodes: int=TRAINING_EPISODES) -> tuple[dict[str, object], dict[str, list]]:
    """Trains a QLearningAgent against a RandomAgent in tic-tac-toe for the given number of training episodes and returns a tuple (metrics_dict, history_dict). The RandomAgent's RandomState is seeded with seed + 1 so opponent moves are independent of the agent's exploration randomness.

    Returns a 2-tuple (metrics_dict, history_dict).

    metrics_dict has exactly these keys:
    - 'win_rate' (float): fraction of games won by the agent in the last EVALUATION_EPISODES training episodes, measured with epsilon set to 0.0 (purely greedy).
    - 'episodes_to_80pct' (int): the first training episode index at which the running win rate (over a sliding window of EVALUATION_EPISODES) reached or exceeded 0.8; returns -1 if the threshold was never reached within training.
    - 'mean_reward' (float): average terminal reward per training episode across all training_episodes.
    - 'avg_episode_length' (float): average number of agent actions taken per training episode.

    history_dict has exactly these keys:
    - 'episode' (list[int]): training episode indices at each evaluation checkpoint, i.e. [0, EVAL_INTERVAL, 2*EVAL_INTERVAL, ...] up to training_episodes.
    - 'win_rate' (list[float]): win rate measured at each checkpoint, each in [0.0, 1.0], computed by playing EVALUATION_EPISODES greedy games against a fresh RandomAgent.

    The training loop at each episode: (1) calls agent._update_epsilon(episode), (2) resets TicTacToe, then plays one episode: at each half-step the trainer obtains the current state key via game.state_key(), selects the agent's move via agent.select_action(game.legal_moves(), agent.epsilon_current, state_key), applies it via game.step(action), then if not terminal switches to the opponent: selects via RandomAgent.select_action(game.legal_moves(), rng), applies via game.step(action). After each step that returns a terminal flag, the trainer records the (state_key, action, reward, next_state_key) tuple where next_state_key is the state_key string returned by the terminal step (or empty string if terminal) and calls agent.update(state_key, action, reward, next_state_key). The agent is always PLAYER; the RandomAgent is always OPPONENT. A single TicTacToe instance is reused across episodes via reset(). Calling with the same arguments produces identical results (deterministic given seed)."""
    agent = QLearningAgent(epsilon_initial, decay_schedule, seed)
    game = TicTacToe()
    opponent = RandomAgent()
    rng = np.random.RandomState(seed + 1)
    episode_rewards: list[float] = []
    episode_lengths: list[float] = []
    sliding_window: list[int] = []
    episodes_to_80pct = -1
    history_episodes: list[int] = []
    history_win_rates: list[float] = []

    def _play_evaluation(greedy: bool, eval_seed: int, eval_episodes: int) -> float:
        """Plays eval_episodes games and returns the win rate."""
        eval_game = TicTacToe()
        eval_opponent = RandomAgent()
        eval_rng = np.random.RandomState(eval_seed)
        wins = 0
        for _ in range(eval_episodes):
            eval_game.reset()
            eps = 0.0 if greedy else agent.epsilon_current
            while not eval_game.is_terminal():
                sk = eval_game.state_key()
                action = agent.select_action(eval_game.legal_moves(), eps, sk)
                eval_game.step(action)
                if not eval_game.is_terminal():
                    action = eval_opponent.select_action(eval_game.legal_moves(), eval_rng)
                    eval_game.step(action)
            if eval_game.last_reward == 1:
                wins += 1
        return wins / eval_episodes if eval_episodes > 0 else 0.0
    history_episodes.append(0)
    history_win_rates.append(_play_evaluation(True, seed + 2, EVALUATION_EPISODES))
    for episode in range(training_episodes):
        agent._update_epsilon(episode)
        game.reset()
        agent_actions = 0
        while not game.is_terminal():
            state_key = game.state_key()
            action = agent.select_action(game.legal_moves(), agent.epsilon_current, state_key)
            agent_actions += 1
            _, reward, terminal, _ = game.step(action)
            next_state_key = '' if terminal else game.state_key()
            agent.update(state_key, action, reward, next_state_key)
            if terminal:
                break
            state_key = game.state_key()
            action = opponent.select_action(game.legal_moves(), rng)
            _, reward, terminal, _ = game.step(action)
            next_state_key = '' if terminal else game.state_key()
            agent.update(state_key, action, reward, next_state_key)
        episode_rewards.append(float(game.last_reward))
        episode_lengths.append(float(agent_actions))
        sliding_window.append(1 if game.last_reward == 1 else 0)
        if len(sliding_window) > EVALUATION_EPISODES:
            sliding_window.pop(0)
        if episodes_to_80pct == -1 and len(sliding_window) == EVALUATION_EPISODES and (sum(sliding_window) / EVALUATION_EPISODES >= 0.8):
            episodes_to_80pct = episode
        if (episode + 1) % EVAL_INTERVAL == 0 or episode == training_episodes - 1:
            history_episodes.append(episode)
            wr = _play_evaluation(True, seed + 2, EVALUATION_EPISODES)
            history_win_rates.append(wr)
    n = training_episodes
    win_rate = _play_evaluation(True, seed + 2, EVALUATION_EPISODES)
    mean_reward = sum(episode_rewards) / n if n > 0 else 0.0
    avg_episode_length = sum(episode_lengths) / n if n > 0 else 0.0
    metrics_dict: dict[str, object] = {'win_rate': win_rate, 'episodes_to_80pct': episodes_to_80pct, 'mean_reward': mean_reward, 'avg_episode_length': avg_episode_length}
    history_dict: dict[str, list] = {'episode': history_episodes, 'win_rate': history_win_rates}
    return (metrics_dict, history_dict)

def evaluate_agent(agent: QLearningAgent, evaluation_episodes: int=EVALUATION_EPISODES, seed: int=0) -> dict[str, float]:
    """Evaluates a trained QLearningAgent by playing evaluation_episodes games against a fresh RandomAgent with epsilon forced to 0.0 (purely greedy, no exploration). Creates an independent RandomAgent with a RandomState seeded with seed. The input agent's Q-table is read but not modified.

    Returns a dict with exactly these keys:
    - 'win_rate' (float): fraction of episodes won by the agent, in [0.0, 1.0].
    - 'mean_reward' (float): average terminal reward across all evaluated episodes, in [-1.0, 1.0].
    - 'avg_episode_length' (float): average number of agent actions per episode, in [1.0, 5.0] for tic-tac-toe.

    At each episode the trainer resets a single TicTacToe instance and alternates: for the agent's turn it calls agent.select_action(game.legal_moves(), 0.0, game.state_key()), for the opponent's turn it calls RandomAgent.select_action(game.legal_moves(), rng). A single TicTacToe instance is reused across episodes via reset(). If evaluation_episodes is 0, returns all three values as 0.0. Two calls with the same agent Q-table state and same seed produce identical results."""
    if evaluation_episodes == 0:
        return {'win_rate': 0.0, 'mean_reward': 0.0, 'avg_episode_length': 0.0}
    game = TicTacToe()
    opponent = RandomAgent()
    rng = np.random.RandomState(seed)
    wins = 0
    total_reward = 0
    total_agent_actions = 0
    for _ in range(evaluation_episodes):
        game.reset()
        agent_actions = 0
        while not game.is_terminal():
            state_key = game.state_key()
            action = agent.select_action(game.legal_moves(), 0.0, state_key)
            agent_actions += 1
            game.step(action)
            if not game.is_terminal():
                action = opponent.select_action(game.legal_moves(), rng)
                game.step(action)
        if game.last_reward == 1:
            wins += 1
        total_reward += game.last_reward
        total_agent_actions += agent_actions
    return {'win_rate': wins / evaluation_episodes, 'mean_reward': total_reward / evaluation_episodes, 'avg_episode_length': total_agent_actions / evaluation_episodes}
