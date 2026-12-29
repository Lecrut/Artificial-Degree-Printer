"""Runs a single training session or evaluation episode loop for a Q-Learning agent against a random opponent, producing per-episode statistics and aggregated evaluation metrics."""
from tic_tac_toe import PLAYER_X, PLAYER_O, WIN_REWARD, DRAW_REWARD, Game
from q_learning_agent import QLearningAgent
from random_agent import RandomAgent
from trainer_params import CONVERGENCE_WINDOW, CONVERGENCE_THRESHOLD

def train_agent(alpha: float, gamma: float, epsilon: float, n_episodes: int, seed: int) -> tuple[QLearningAgent, list[float]]:
    """Trains a single QLearningAgent from scratch for n_episodes episodes against a RandomAgent opponent.

    Returns (agent, episode_outcomes) where episode_outcomes is a list of length n_episodes
    of final Game.reward() values from PLAYER_X perspective (1.0 win, -1.0 loss, 0.0 draw).
    """
    agent = QLearningAgent(alpha=alpha, gamma=gamma, epsilon=epsilon, seed=seed)
    opponent = RandomAgent(seed=seed + 1)
    game = Game()
    episode_outcomes: list[float] = []
    if n_episodes == 0:
        return (agent, episode_outcomes)
    for _ in range(n_episodes):
        game.reset()
        pending_state: tuple[int, ...] | None = None
        pending_action: int | None = None
        done = game.is_terminal()
        while not done:
            legal = game.legal_moves()
            if game.current_player() == PLAYER_X:
                state = game.board()
                action = agent.select_action(legal, training=True)
                game.apply_move(PLAYER_X, action)
                pending_state = state
                pending_action = action
            else:
                action = opponent.select_action(legal)
                game.apply_move(PLAYER_O, action)
            done = game.is_terminal()
            if done and pending_state is not None and (pending_action is not None):
                reward = game.reward()
                next_state = game.board()
                agent.update(pending_state, pending_action, reward, next_state, True)
        episode_outcomes.append(game.reward())
    return (agent, episode_outcomes)

def _compute_convergence_episodes(rewards: list[float]) -> int:
    """Returns the 1-based episode index at which the last CONVERGENCE_WINDOW episodes
    all had non-negative reward (win or draw), meeting the convergence threshold.

    Returns n_episodes if no such window exists; returns 1 if all episodes
    (which are fewer than CONVERGENCE_WINDOW) meet the threshold.
    """
    n = len(rewards)
    if n < CONVERGENCE_WINDOW:
        non_neg_count = sum((1 for r in rewards if r >= 0.0))
        if non_neg_count / n >= CONVERGENCE_THRESHOLD:
            return 1
        return n
    for end_idx in range(CONVERGENCE_WINDOW - 1, n):
        start_idx = end_idx - CONVERGENCE_WINDOW + 1
        window = rewards[start_idx:end_idx + 1]
        non_neg_count = sum((1 for r in window if r >= 0.0))
        if non_neg_count / CONVERGENCE_WINDOW >= CONVERGENCE_THRESHOLD:
            return end_idx + 1
    return n

def evaluate_agent(agent: QLearningAgent, n_episodes: int, seed: int) -> dict:
    """Evaluates a trained QLearningAgent by running n_episodes games against a fresh RandomAgent.

    The agent plays greedily (training=False) as PLAYER_X. Returns dict with keys:
    'win_rate', 'mean_episode_reward', 'convergence_episodes'.
    """
    if n_episodes == 0:
        return {'win_rate': 0.0, 'mean_episode_reward': 0.0, 'convergence_episodes': 0}
    opponent = RandomAgent(seed=seed + 1)
    game = Game()
    episode_rewards: list[float] = []
    for _ in range(n_episodes):
        game.reset()
        done = game.is_terminal()
        while not done:
            legal = game.legal_moves()
            if game.current_player() == PLAYER_X:
                action = agent.select_action(legal, training=False)
                game.apply_move(PLAYER_X, action)
            else:
                action = opponent.select_action(legal)
                game.apply_move(PLAYER_O, action)
            done = game.is_terminal()
        episode_rewards.append(game.reward())
    convergence_episodes = _compute_convergence_episodes(episode_rewards)
    win_rate = sum((1 for r in episode_rewards if r == WIN_REWARD)) / len(episode_rewards)
    mean_episode_reward = sum(episode_rewards) / len(episode_rewards)
    return {'win_rate': win_rate, 'mean_episode_reward': mean_episode_reward, 'convergence_episodes': convergence_episodes}

def evaluate_random_agent(n_episodes: int, seed: int) -> dict:
    """Evaluates a pure random baseline by running n_episodes games where both players are random.

    Returns dict with keys: 'win_rate', 'mean_episode_reward', 'convergence_episodes'.
    """
    if n_episodes == 0:
        return {'win_rate': 0.0, 'mean_episode_reward': 0.0, 'convergence_episodes': 0}
    agent_x = RandomAgent(seed=seed)
    agent_o = RandomAgent(seed=seed + 1)
    game = Game()
    episode_rewards: list[float] = []
    for _ in range(n_episodes):
        game.reset()
        done = game.is_terminal()
        while not done:
            legal = game.legal_moves()
            if game.current_player() == PLAYER_X:
                action = agent_x.select_action(legal)
                game.apply_move(PLAYER_X, action)
            else:
                action = agent_o.select_action(legal)
                game.apply_move(PLAYER_O, action)
            done = game.is_terminal()
        episode_rewards.append(game.reward())
    convergence_episodes = _compute_convergence_episodes(episode_rewards)
    win_rate = sum((1 for r in episode_rewards if r == WIN_REWARD)) / len(episode_rewards)
    mean_episode_reward = sum(episode_rewards) / len(episode_rewards)
    return {'win_rate': win_rate, 'mean_episode_reward': mean_episode_reward, 'convergence_episodes': convergence_episodes}
