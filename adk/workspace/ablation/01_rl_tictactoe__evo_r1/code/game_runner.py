"""Runs single games and batches of evaluation games between two agents, returning per-game outcomes and aggregated statistics, including a dedicated entry point for baseline (RandomAgent) evaluation."""
import random
import inspect
from typing import Union, Callable
from tic_tac_toe_env import TicTacToeEnv, PLAYER_X, PLAYER_O
from random_agent import RandomAgent
from q_learning_agent import QLearningAgent

AgentCallable = Callable


def run_game(
    env: TicTacToeEnv,
    agent_x: AgentCallable,
    agent_o: AgentCallable,
) -> str:
    """Plays a single complete game of tic-tac-toe between agent_x (first player) and agent_o (second player) and returns the outcome string."""
    obs = env.reset()
    state: tuple = obs['state']
    legal_actions: list[int] = obs['legal_actions']
    done = False
    winner = 'draw'

    while not done:
        # After reset(), X moves first (0 marks = even count = X's turn).
        # After each step, the turn alternates.
        # Even number of marks => X to move, odd => O to move.
        non_empty = sum(1 for c in state if c != '.')
        if non_empty % 2 == 0:
            action = _call_agent(agent_x, state, legal_actions, False)
        else:
            action = _call_agent(agent_o, state, legal_actions, False)

        result = env.step(action)
        state = result['state']
        reward: float = result['reward']
        done = result['done']
        legal_actions = result['legal_actions']

        if reward == 1.0 and done:
            # The acting player just won. Determine who acted last:
            # After stepping, if non_empty count is odd, the last actor was X
            # (X moves on even-count states: 0,2,4,6,8 marks before move => after move adds 1)
            # Actually, after the step, the state has been updated. The player who just moved
            # made the move that completed a line. Before the move, there were (non_empty-1)
            # marks. If (non_empty-1) was even, X moved; if odd, O moved.
            non_empty_after = sum(1 for c in state if c != '.')
            # The last player to move had an even count of marks before their move
            # non_empty_after - 1 is the count before the last move
            if (non_empty_after - 1) % 2 == 0:
                # X moved last (even count before = X's turn)
                winner = PLAYER_X
            else:
                winner = PLAYER_O
            break

    return winner


def evaluate_agents(
    env: TicTacToeEnv,
    player_agent: AgentCallable,
    opponent_agent: AgentCallable,
    n_games: int,
    player_first: bool,
    seed: int,
) -> dict:
    """Evaluates player_agent against opponent_agent over n_games games, alternating sides, and returns aggregated outcome statistics from player_agent's perspective."""
    random.seed(seed)
    wins = 0
    draws = 0
    losses = 0

    for i in range(n_games):
        if i == 0:
            player_is_x = player_first
        else:
            # Standard alternating: even-indexed => player is X, odd-indexed => player is O
            player_is_x = (i % 2 == 0)

        if player_is_x:
            outcome = run_game(env, player_agent, opponent_agent)
        else:
            outcome = run_game(env, opponent_agent, player_agent)

        if outcome == 'draw':
            draws += 1
        elif outcome == PLAYER_X:
            if player_is_x:
                wins += 1
            else:
                losses += 1
        elif outcome == PLAYER_O:
            if player_is_x:
                losses += 1
            else:
                wins += 1

    if n_games == 0:
        return {
            'win_rate': 0.0,
            'draw_rate': 0.0,
            'loss_rate': 0.0,
            'n_games': 0,
            'wins': 0,
            'draws': 0,
            'losses': 0,
        }

    return {
        'win_rate': (wins + 0.5 * draws) / n_games,
        'draw_rate': draws / n_games,
        'loss_rate': losses / n_games,
        'n_games': n_games,
        'wins': wins,
        'draws': draws,
        'losses': losses,
    }


def evaluate_baseline(
    env: TicTacToeEnv,
    opponent_agent: AgentCallable,
    n_games: int,
    seed: int,
) -> dict:
    """Evaluates a RandomAgent baseline against opponent_agent over n_games tic-tac-toe games and returns outcome statistics from the baseline's perspective."""
    random.seed(seed)
    baseline_agent = RandomAgent()
    wins = 0
    draws = 0
    losses = 0

    for i in range(n_games):
        baseline_is_x = (i % 2 == 0)

        if baseline_is_x:
            outcome = run_game(env, baseline_agent.select_action, opponent_agent)
        else:
            outcome = run_game(env, opponent_agent, baseline_agent.select_action)

        if outcome == 'draw':
            draws += 1
        elif outcome == PLAYER_X:
            if baseline_is_x:
                wins += 1
            else:
                losses += 1
        elif outcome == PLAYER_O:
            if baseline_is_x:
                losses += 1
            else:
                wins += 1

    if n_games == 0:
        return {
            'win_rate': 0.0,
            'draw_rate': 0.0,
            'loss_rate': 0.0,
            'n_games': 0,
            'wins': 0,
            'draws': 0,
            'losses': 0,
        }

    return {
        'win_rate': (wins + 0.5 * draws) / n_games,
        'draw_rate': draws / n_games,
        'loss_rate': losses / n_games,
        'n_games': n_games,
        'wins': wins,
        'draws': draws,
        'losses': losses,
    }


def _call_agent(
    agent_fn: AgentCallable,
    state: tuple,
    legal_actions: list[int],
    training: bool,
) -> int:
    """Calls an agent callable, adapting to its parameter signature (2-param for RandomAgent, 3-param for QLearningAgent)."""
    sig = inspect.signature(agent_fn)
    params = sig.parameters
    # Count the number of positional parameters that are required or have no default
    # For bound methods, 'self' is already bound and not in the signature.
    # RandomAgent.select_action has (legal_actions, training=False) -> 2 params
    # QLearningAgent.select_action has (state, legal_actions, training) -> 3 params
    n_params = len(params)
    if n_params >= 3:
        return agent_fn(state, legal_actions, training)
    return agent_fn(legal_actions, training)
