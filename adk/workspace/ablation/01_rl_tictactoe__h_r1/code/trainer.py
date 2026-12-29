"""Orchestrates the training loop: plays episodes between a Q-learning agent (as player X) and a random opponent (player O), performs Q-value updates, and records cumulative reward per episode."""
from typing import Optional
from game import TicTacToeGame, X
from ql_agent import QLearningAgent
from random_agent import RandomAgent
from parameters import LEARNING_RATE, DISCOUNT_FACTOR, SMOKE_TRAINING_EPISODES
TRAINING_EPISODES: int = SMOKE_TRAINING_EPISODES

class Trainer:
    """Orchestrates the Q-learning training loop: for each episode resets the game, lets the Q-learning agent (player X) and a random opponent (player O) alternate moves, updates Q-values after each acting-agent half-move, and accumulates total reward per episode. Constructed with a specific configuration (initialization level, exploration schedule, seed) so the experiment sweep can create one Trainer per configuration and one per seed."""
    init_level: str
    schedule_level: str
    learning_rate: float
    discount_factor: float
    seed: int
    n_episodes: int
    episode_rewards: list[float]

    def __init__(self, init_level: str, schedule_level: str, learning_rate: float=LEARNING_RATE, discount_factor: float=DISCOUNT_FACTOR, seed: int=0, n_episodes: int=TRAINING_EPISODES) -> None:
        """Constructs a Trainer with the given configuration. ``init_level`` is one of the values in INIT_LEVELS ('zeros', 'optimistic', 'depth_based') and is forwarded to the QLearningAgent. ``schedule_level`` is one of the names in EPSILON_SCHEDULE_LEVELS and is forwarded to ``QLearningAgent.set_schedule``. ``learning_rate`` (alpha) and ``discount_factor`` (gamma) are forwarded to the agent. ``seed`` controls randomness: the same seed and identical configuration produce identical episode reward sequences, because the QLearningAgent and RandomAgent are both seeded with ``seed``. ``n_episodes`` is the total number of training episodes to play. Returns None."""
        raise NotImplementedError

    def train(self) -> list[float]:
        """Runs the full training loop and returns a list of length ``n_episodes`` where each element is the cumulative reward earned by the Q-learning agent (player X) in that episode. Each episode proceeds as follows: (1) the game is reset, returning the initial encoded state and legal actions; (2) the Q-learning agent selects an action via ``select_action`` with the current epsilon from ``get_current_epsilon(global_step)``; (3) the agent's action is executed via ``game.step(action)``, returning (next_state, reward, done, legal_actions); (4) the agent is updated via ``agent.update``; (5) if the game is not terminal, the random opponent selects an action and executes ``game.opponent_step(action)`` — the opponent's reward is not used for updates; (6) if still not terminal, step (2) repeats with the updated state. Cumulative reward for the episode is the sum of all rewards received by the acting agent (player X) during that episode. The global step counter is incremented after every acting-agent half-move and is used for epsilon schedule lookups. The internal Q-learning agent and random opponent are created fresh at the start of each ``train()`` call. Calling ``train()`` multiple times re-trains from scratch (new agents are created, the previous Q-table is discarded). Returns a list of floats, each in the range approximately [-9, +9] (at most 5 acting-agent moves, each +1 or -1)."""
        raise NotImplementedError
