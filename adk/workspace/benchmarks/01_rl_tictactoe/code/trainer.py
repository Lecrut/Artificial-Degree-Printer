"""Orchestrates training and evaluation of the Q-Learning agent against the random-opponent, and evaluates the random baseline, recording per-episode rewards and computing win/draw/loss/reward metrics."""
import random
from game import TicTacToeGame
from random_agent import RandomAgent
from q_learning_agent import QLearningAgent
from parameters import TRAINING_EPISODES, N_EVAL_GAMES, SEEDS, DISCOUNT_FACTOR

def train_agent(epsilon: float, alpha: float, seed: int, episodes: int=TRAINING_EPISODES) -> dict[str, object]:
    from parameters import CONVERGENCE_THRESHOLD, CONVERGENCE_WINDOW
    from game import PLAYER_X
    q_agent = QLearningAgent(alpha=alpha, epsilon=epsilon, gamma=DISCOUNT_FACTOR, seed=seed)
    episode_rewards: list[float] = []
    for episode_idx in range(episodes):
        game = TicTacToeGame(seed=seed + episode_idx)
        obs = game.reset()
        cumulative_reward: float = 0.0
        while not game.is_terminal():
            state: tuple[str, ...] = tuple(obs['observation'])
            legal = game.legal_actions()
            action: int = q_agent.select_action(state, legal)
            result = game.step(action)
            next_state: tuple[str, ...] = tuple(result['observation'])
            reward: float = result['reward']
            done: bool = result['done']
            cumulative_reward += reward
            if done:
                q_agent.update_state_action(state, action, next_state, reward, [])
            else:
                next_legal = game.legal_actions()
                q_agent.update_state_action(state, action, next_state, reward, next_legal)
        episode_rewards.append(cumulative_reward)
    convergence_episode: int = -1
    window_len = CONVERGENCE_WINDOW
    if len(episode_rewards) >= window_len:
        window_sum = sum(episode_rewards[:window_len])
        for i in range(len(episode_rewards) - window_len + 1):
            if i > 0:
                window_sum = window_sum - episode_rewards[i - 1] + episode_rewards[i + window_len - 1]
            if window_sum / window_len >= CONVERGENCE_THRESHOLD:
                convergence_episode = i + window_len - 1
                break
    return {'q_agent': q_agent, 'episode_rewards': episode_rewards, 'convergence_episode': convergence_episode}

def evaluate_agent(epsilon: float, alpha: float, seed: int, n_games: int=N_EVAL_GAMES, eval_seed: int=SEEDS[0]) -> dict[str, object]:
    """Trains a fresh QLearningAgent using train_agent(epsilon, alpha, seed), then evaluates the returned agent by playing *n_games* games as PLAYER_X against the random opponent built into TicTacToeGame (PLAYER_O is played internally by the game environment using its own Random instance). Each game uses a deterministic seed derived from eval_seed, the training seed, and the game index so results are reproducible and the evaluation seed space is disjoint from the training seed space. Counts wins (reward == REWARD_WIN), draws (reward == REWARD_DRAW), losses (reward == REWARD_LOSS), and accumulates total reward. Returns a dict with keys: 'method' (value: str — always 'q_learning'), 'win_rate' (value: float — wins / n_games, in [0, 1]), 'draw_rate' (value: float — draws / n_games, in [0, 1]), 'loss_rate' (value: float — losses / n_games, in [0, 1]), 'avg_reward' (value: float — mean reward per game). The three rates sum to 1.0 (up to floating-point). Two calls with identical arguments return identical results. Does not write any files."""
    from parameters import REWARD_WIN, REWARD_DRAW, REWARD_LOSS, EVAL_SEED_OFFSET
    training_result = train_agent(epsilon, alpha, seed)
    q_agent = training_result['q_agent']
    wins = 0
    draws = 0
    losses = 0
    total_reward = 0.0
    for game_idx in range(n_games):
        game_seed = EVAL_SEED_OFFSET + eval_seed + seed + game_idx
        game = TicTacToeGame(seed=game_seed)
        obs = game.reset()
        while not game.is_terminal():
            legal = game.legal_actions()
            if not legal:
                break
            state: tuple[str, ...] = tuple(obs['observation'])
            action = q_agent.select_action(state, legal)
            result = game.step(action)
            obs = result
        final_reward: float = game.reward()
        total_reward += final_reward
        if final_reward == REWARD_WIN:
            wins += 1
        elif final_reward == REWARD_DRAW:
            draws += 1
        elif final_reward == REWARD_LOSS:
            losses += 1
    return {'method': 'q_learning', 'win_rate': wins / n_games, 'draw_rate': draws / n_games, 'loss_rate': losses / n_games, 'avg_reward': total_reward / n_games}

def evaluate_random_agent(seed: int, n_games: int=N_EVAL_GAMES) -> dict[str, object]:
    """Evaluates a RandomAgent by playing *n_games* games against the random-opponent built into TicTacToeGame. A RandomAgent (seeded by *seed*) plays as PLAYER_X; the game's internal opponent plays PLAYER_O. Each game resets the game with a seed derived from *seed* and the game index for full reproducibility. Counts wins (reward == REWARD_WIN from X's perspective), draws (reward == REWARD_DRAW), losses (reward == REWARD_LOSS), and accumulates total reward. Returns a dict with keys: 'method' (value: str — always 'random_agent'), 'win_rate' (value: float — wins / n_games, in [0, 1]), 'draw_rate' (value: float — draws / n_games, in [0, 1]), 'loss_rate' (value: float — losses / n_games, in [0, 1]), 'avg_reward' (value: float — mean reward per game). The three rates sum to 1.0 (up to floating-point). Two calls with identical arguments return identical results. Does not write any files."""
    from parameters import REWARD_WIN, REWARD_DRAW, REWARD_LOSS
    from game import PLAYER_X
    wins = 0
    draws = 0
    losses = 0
    total_reward = 0.0
    for game_idx in range(n_games):
        game_seed = seed + game_idx
        game = TicTacToeGame(seed=game_seed)
        random_agent = RandomAgent(seed=game_seed)
        obs = game.reset()
        while not game.is_terminal():
            legal = game.legal_actions()
            if not legal:
                break
            action = random_agent.select_action(legal)
            result = game.step(action)
            obs = result
        final_reward = game.reward()
        total_reward += final_reward
        if final_reward == REWARD_WIN:
            wins += 1
        elif final_reward == REWARD_DRAW:
            draws += 1
        elif final_reward == REWARD_LOSS:
            losses += 1
    return {'method': 'random_agent', 'win_rate': wins / n_games, 'draw_rate': draws / n_games, 'loss_rate': losses / n_games, 'avg_reward': total_reward / n_games}
