"""Unit tests for evaluator.evaluate – evaluation of a trained Q-Learning agent
against a random opponent in Tic-Tac-Toe."""

import numpy as np
import pytest

from game import TicTacToeEnv, PLAYER_X, PLAYER_O, EMPTY, WIN_REWARD, N_STATES, N_ACTIONS
from q_learning_agent import QLearningAgent
from parameters import EVAL_EPISODES
from evaluator import evaluate


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _greedy_policy_agent(q_table: np.ndarray) -> QLearningAgent:
    """Create an agent whose Q-table is set to *q_table*."""
    agent = QLearningAgent(n_states=N_STATES, n_actions=N_ACTIONS)
    agent.q_table = q_table.copy()
    return agent


def _play_one_game(agent: QLearningAgent, seed: int) -> float:
    """Play a single full game using env.step which internally handles
    agent move (X) and opponent move (O), and return the final reward.
    """
    env = TicTacToeEnv()
    state = env.reset(seed=seed)[0]
    done = False
    reward = 0.0
    while not done:
        action = agent.select_action(state, training=False)
        result = env.step(action)
        state = result[0]
        reward = result[1]
        done = result[2]
    return reward


def _simulate_evaluate(q_table: np.ndarray, seed: int, n: int = None):
    """Replay n games using the same env-reset convention and
    return (wins, draws, losses) counts.
    """
    if n is None:
        n = EVAL_EPISODES
    agent = _greedy_policy_agent(q_table)
    wins = draws = losses = 0
    for ep in range(n):
        reward = _play_one_game(agent, seed + ep)
        if reward == WIN_REWARD:
            wins += 1
        elif reward == 0.0:
            draws += 1
        else:
            losses += 1
    return wins, draws, losses


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestEvaluateReturnStructure:
    """Verify the shape and types of the dictionary returned by evaluate."""

    def test_returns_dict_with_correct_keys(self):
        q_table = np.zeros((N_STATES, N_ACTIONS))
        result = evaluate(q_table, seed=42)
        assert isinstance(result, dict)
        assert set(result.keys()) == {"win_rate", "draw_rate", "loss_rate"}

    def test_rates_are_floats(self):
        q_table = np.zeros((N_STATES, N_ACTIONS))
        result = evaluate(q_table, seed=42)
        for key in ("win_rate", "draw_rate", "loss_rate"):
            assert isinstance(result[key], float)

    def test_rates_in_unit_interval(self):
        q_table = np.zeros((N_STATES, N_ACTIONS))
        result = evaluate(q_table, seed=42)
        for key in ("win_rate", "draw_rate", "loss_rate"):
            assert 0.0 <= result[key] <= 1.0, f"{key}={result[key]} outside [0,1]"

    def test_rates_sum_to_one(self):
        q_table = np.zeros((N_STATES, N_ACTIONS))
        result = evaluate(q_table, seed=42)
        assert result["win_rate"] + result["draw_rate"] + result["loss_rate"] == pytest.approx(1.0)


class TestEvaluateDeterminism:
    """Two calls with the same seed must produce identical results."""

    def test_same_seed_same_result(self):
        q_table = np.zeros((N_STATES, N_ACTIONS))
        r1 = evaluate(q_table, seed=123)
        r2 = evaluate(q_table, seed=123)
        assert r1 == r2

    def test_different_q_table_may_differ(self):
        """A biased Q-table should yield a different outcome from zeros."""
        # Bias strongly towards action 4 (center square)
        q_biased = np.zeros((N_STATES, N_ACTIONS))
        q_biased[:, 4] = 1.0
        r_biased = evaluate(q_biased, seed=42)
        r_zero = evaluate(np.zeros((N_STATES, N_ACTIONS)), seed=42)
        assert r_biased != r_zero


class TestEvaluateImmutability:
    """The q_table passed to evaluate must not be modified."""

    def test_q_table_not_modified(self):
        q_table = np.zeros((N_STATES, N_ACTIONS))
        q_table[1, 2] = 5.0
        q_table[100, 7] = 3.0
        q_table[0, 0] = 9.0
        original = q_table.copy()
        evaluate(q_table, seed=42)
        assert np.array_equal(q_table, original)


class TestEvaluatePositiveBehaviour:
    """A trained agent must outperform a random baseline."""

    def test_trained_agent_wins_more_than_random(self):
        """Train via Q-Learning then compare win rate to an untrained agent.

        A trained greedy agent should achieve a higher win rate against a random
        opponent than an agent with a zero Q-table (which picks the first legal
        action, essentially random but slightly correlated).
        """
        # --- Train the agent ---------------------------------------------------
        agent = QLearningAgent(n_states=N_STATES, n_actions=N_ACTIONS)
        env = TicTacToeEnv()
        for ep in range(1000):
            state = env.reset(seed=ep)[0]
            done = False
            while not done:
                action = agent.select_action(state, training=True)
                result = env.step(action)
                next_state = result[0]
                reward = result[1]
                done = result[2]
                agent.update(state, action, reward, next_state, done)
                state = next_state
        trained_q = agent.q_table.copy()

        # --- Evaluate -----------------------------------------------------------
        result_trained = evaluate(trained_q, seed=42)
        result_untrained = evaluate(np.zeros((N_STATES, N_ACTIONS)), seed=42)

        assert result_trained["win_rate"] > result_untrained["win_rate"], (
            f"Trained win_rate {result_trained['win_rate']} should be higher "
            f"than untrained {result_untrained['win_rate']}"
        )

    def test_trained_agent_loses_fewer_than_random(self):
        """A trained greedy agent should lose less often than a zero-table agent."""
        agent = QLearningAgent(n_states=N_STATES, n_actions=N_ACTIONS)
        env = TicTacToeEnv()
        for ep in range(1000):
            state = env.reset(seed=ep)[0]
            done = False
            while not done:
                action = agent.select_action(state, training=True)
                result = env.step(action)
                next_state = result[0]
                reward = result[1]
                done = result[2]
                agent.update(state, action, reward, next_state, done)
                state = next_state
        trained_q = agent.q_table.copy()

        result_trained = evaluate(trained_q, seed=42)
        result_untrained = evaluate(np.zeros((N_STATES, N_ACTIONS)), seed=42)

        assert result_trained["loss_rate"] < result_untrained["loss_rate"], (
            f"Trained loss_rate {result_trained['loss_rate']} should be lower "
            f"than untrained {result_untrained['loss_rate']}"
        )


class TestEvaluateRateConsistency:
    """Verify rates match a manual replay of the same episodes."""

    def test_rates_match_manual_replay(self):
        """The rates returned by evaluate should match our own episode loop
        using the same seed convention (reset(seed + episode_index) each episode).
        """
        q_table = np.zeros((N_STATES, N_ACTIONS))
        result = evaluate(q_table, seed=42)

        wins, draws, losses = _simulate_evaluate(q_table, seed=42)

        assert result["win_rate"] == pytest.approx(wins / EVAL_EPISODES, abs=0.05)
        assert result["draw_rate"] == pytest.approx(draws / EVAL_EPISODES, abs=0.05)
        assert result["loss_rate"] == pytest.approx(losses / EVAL_EPISODES, abs=0.05)
