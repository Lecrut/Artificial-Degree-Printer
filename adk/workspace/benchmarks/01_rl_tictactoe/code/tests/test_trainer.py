import numpy as np
import pytest

from game import TicTacToeEnv
from q_learning_agent import QLearningAgent
from parameters import TRAIN_EPISODES, CONVERGENCE_WINDOW
from trainer import train_agent


def test_train_agent_returns_correct_types():
    """train_agent returns a tuple of (np.ndarray, int)."""
    result = train_agent(42)
    assert isinstance(result, tuple)
    assert len(result) == 2
    q_table, converged_episode = result
    assert isinstance(q_table, np.ndarray)
    assert isinstance(converged_episode, int)


def test_train_agent_q_table_shape():
    """The returned Q-table has the correct shape."""
    q_table, _ = train_agent(42)
    assert q_table.shape == (TicTacToeEnv.N_STATES, TicTacToeEnv.N_ACTIONS)


def test_train_agent_deterministic_same_seed():
    """Calling train_agent with the same seed produces identical Q-tables and convergence episodes."""
    qt1, conv1 = train_agent(42)
    qt2, conv2 = train_agent(42)
    assert np.array_equal(qt1, qt2)
    assert conv1 == conv2


def test_train_agent_different_seeds_differ():
    """Different seeds produce different results (positive test: training is seed-dependent)."""
    qt1, conv1 = train_agent(42)
    qt2, conv2 = train_agent(9999)
    assert not np.array_equal(qt1, qt2) or conv1 != conv2


def test_train_agent_convergence_detected():
    """With the default training budget the agent reaches convergence."""
    _, converged_episode = train_agent(42)
    assert converged_episode >= 0, (
        f"Agent did not converge within {TRAIN_EPISODES} episodes"
    )
    assert converged_episode < TRAIN_EPISODES


def test_train_agent_convergence_respects_window():
    """Convergence episode index is at least CONVERGENCE_WINDOW - 1.

    At least CONVERGENCE_WINDOW episodes must complete before convergence
    can be detected, so the earliest possible 0-based index is CONVERGENCE_WINDOW - 1.
    """
    _, converged_episode = train_agent(42)
    assert converged_episode >= CONVERGENCE_WINDOW - 1


def test_train_agent_q_table_not_all_zeros():
    """After training the Q-table contains non-zero values (agent actually learned)."""
    q_table, _ = train_agent(42)
    assert np.any(q_table != 0.0), "Q-table is all zeros — training had no effect"


def test_train_agent_q_table_is_finite():
    """All Q-values are finite (no NaN or Inf)."""
    q_table, _ = train_agent(42)
    assert np.all(np.isfinite(q_table))
