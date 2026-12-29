"""Evaluates a trained (or random) agent against random opponents over a fixed number of test episodes, computing win rate, loss rate, and draw rate."""
import numpy as np
from game import TicTacToeGame
from random_agent import RandomAgent
from parameters import TEST_EPISODES, SMOKE_TEST_EPISODES
SMOKE_EPISODES: int = SMOKE_TEST_EPISODES

def evaluate_agent(agent, seed: int, num_episodes: int) -> dict[str, float]:
    """Evaluates the given agent (playing as X) against a random opponent (playing as O) over ``num_episodes`` independent episodes. Each episode starts with ``reset()``, the acting agent selects actions via ``agent.select_action(legal_actions, 1.0)`` (purely greedy, no exploration), and the random opponent selects actions via ``RandomAgent.select_action()``. Turns alternate: acting agent first (X), then opponent (O), and so on until the game is terminal. The outcome of each episode is determined by the reward returned when the game reaches its terminal state: a reward of +1.0 (WIN_REWARD) counts as a win, -1.0 (LOSS_REWARD) counts as a loss, and 0.0 (DRAW_REWARD or in-progress) at terminality counts as a draw. Returns a dict with exactly three keys: ``'win_rate'`` (float in [0, 1], proportion of wins), ``'loss_rate'`` (float in [0, 1], proportion of losses), and ``'draw_rate'`` (float in [0, 1], proportion of draws). The three rates always sum to 1.0. The ``seed`` parameter is used to initialize the RandomAgent opponent for reproducibility: two calls with the same seed and num_episodes produce identical results. If ``num_episodes`` is 0, returns ``{'win_rate': 0.0, 'loss_rate': 0.0, 'draw_rate': 0.0}``. The ``agent`` parameter must provide a ``select_action(legal_actions: list[int], epsilon: float) -> int`` method (e.g. a trained QLearningAgent) as well as an ``update(state, reward, next_state, done) -> None`` method for potential on-policy learning during evaluation, though updates are optional."""
    from game import WIN_REWARD, LOSS_REWARD
    if num_episodes == 0:
        return {'win_rate': 0.0, 'loss_rate': 0.0, 'draw_rate': 0.0}
    game = TicTacToeGame()
    opponent = RandomAgent(seed=seed)
    wins: int = 0
    losses: int = 0
    draws: int = 0
    for _ in range(num_episodes):
        game.reset()
        last_reward: float = 0.0
        while not game.is_terminal():
            legal = game.legal_actions()
            action = agent.select_action(legal, 1.0)
            _, reward, terminal, _ = game.step(action)
            last_reward = reward
            if terminal:
                break
            opp_legal = game.legal_actions()
            opp_action = opponent.select_action(opp_legal)
            _, reward, terminal, _ = game.opponent_step(opp_action)
            last_reward = reward
        if last_reward == WIN_REWARD:
            wins += 1
        elif last_reward == LOSS_REWARD:
            losses += 1
        else:
            draws += 1
    return {'win_rate': wins / num_episodes, 'loss_rate': losses / num_episodes, 'draw_rate': draws / num_episodes}

def evaluate_random_baseline(seed: int, num_episodes: int) -> dict[str, float]:
    """Evaluates a purely random agent (playing as X) against another random agent (playing as O) over ``num_episodes`` independent episodes, serving as the baseline benchmark. Creates two separate RandomAgent instances: one for the acting agent seeded with ``seed``, and one for the opponent seeded with ``seed + 1``. Turns alternate: acting agent first (X), then opponent (O), until the game is terminal. The outcome of each episode is determined by the reward at terminality: +1.0 is a win, -1.0 is a loss, 0.0 is a draw. Returns a dict with exactly three keys: ``'win_rate'`` (float in [0, 1], proportion of wins), ``'loss_rate'`` (float in [0, 1], proportion of losses), and ``'draw_rate'`` (float in [0, 1], proportion of draws). The three rates always sum to 1.0. Two calls with the same seed and num_episodes produce identical results. The expected win rate for a random agent is approximately 1/3 (~0.333). If ``num_episodes`` is 0, returns ``{'win_rate': 0.0, 'loss_rate': 0.0, 'draw_rate': 0.0}`."""
    from game import WIN_REWARD, LOSS_REWARD
    if num_episodes == 0:
        return {'win_rate': 0.0, 'loss_rate': 0.0, 'draw_rate': 0.0}
    game = TicTacToeGame()
    acting_agent = RandomAgent(seed=seed)
    opponent = RandomAgent(seed=seed + 1)
    wins: int = 0
    losses: int = 0
    draws: int = 0
    for _ in range(num_episodes):
        game.reset()
        last_reward: float = 0.0
        while not game.is_terminal():
            legal = game.legal_actions()
            action = acting_agent.select_action(legal)
            _, reward, terminal, _ = game.step(action)
            last_reward = reward
            if terminal:
                break
            opp_legal = game.legal_actions()
            opp_action = opponent.select_action(opp_legal)
            _, reward, terminal, _ = game.opponent_step(opp_action)
            last_reward = reward
        if last_reward == WIN_REWARD:
            wins += 1
        elif last_reward == LOSS_REWARD:
            losses += 1
        else:
            draws += 1
    return {'win_rate': wins / num_episodes, 'loss_rate': losses / num_episodes, 'draw_rate': draws / num_episodes}
