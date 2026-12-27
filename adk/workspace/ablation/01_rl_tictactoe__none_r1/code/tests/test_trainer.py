import math
import numpy as np
import pytest
from trainer import train_agent, evaluate_agent, USE_SYMMETRY
from qlearning_agent import QLearningAgent
from parameters import (
    TRAINING_EPISODES,
    EPISODE_BLOCK_SIZE,
    ALPHA_LEARNING_RATE,
    GAMMA_DISCOUNT,
)


# ── train_agent ──────────────────────────────────────────────────────────────


def test_train_agent_returns_tuple_of_agent_and_list() -> None:
    agent, history = train_agent(seed=42, epsilon_strategy="constant")
    assert isinstance(agent, QLearningAgent)
    assert isinstance(history, list)


def test_train_agent_q_table_populated() -> None:
    """Positive: after training the Q-table must not be empty."""
    agent, _ = train_agent(seed=42, epsilon_strategy="constant")
    assert len(agent.q_table()) > 0


def test_train_agent_history_block_count() -> None:
    agent, history = train_agent(seed=42, epsilon_strategy="constant")
    expected_blocks = math.ceil(TRAINING_EPISODES / EPISODE_BLOCK_SIZE)
    assert len(history) == expected_blocks


def test_train_agent_history_entry_keys() -> None:
    _, history = train_agent(seed=42, epsilon_strategy="constant")
    expected_keys = {
        "block",
        "start_episode",
        "end_episode",
        "win_rate",
        "draw_rate",
        "loss_rate",
    }
    for entry in history:
        assert set(entry.keys()) == expected_keys


def test_train_agent_history_rates_valid() -> None:
    _, history = train_agent(seed=42, epsilon_strategy="constant")
    for entry in history:
        for key in ("win_rate", "draw_rate", "loss_rate"):
            assert isinstance(entry[key], float)
            assert 0.0 <= entry[key] <= 1.0
        rate_sum = entry["win_rate"] + entry["draw_rate"] + entry["loss_rate"]
        assert abs(rate_sum - 1.0) < 1e-6


def test_train_agent_history_block_indexing() -> None:
    _, history = train_agent(seed=42, epsilon_strategy="constant")
    for idx, entry in enumerate(history):
        assert entry["block"] == idx


def test_train_agent_history_contiguous_episodes() -> None:
    _, history = train_agent(seed=42, epsilon_strategy="constant")
    prev_end = -1
    for entry in history:
        assert entry["start_episode"] == prev_end + 1
        assert entry["end_episode"] >= entry["start_episode"]
        prev_end = entry["end_episode"]
    assert prev_end == TRAINING_EPISODES - 1


def test_train_agent_deterministic() -> None:
    """Same seed and strategy must yield the same Q-table."""
    agent_a, hist_a = train_agent(seed=999, epsilon_strategy="constant")
    agent_b, hist_b = train_agent(seed=999, epsilon_strategy="constant")
    assert agent_a.q_table() == agent_b.q_table()
    assert hist_a == hist_b


def test_train_agent_different_seeds_differ() -> None:
    """Different seeds must produce different training outcomes (non-vacuous)."""
    agent_a, _ = train_agent(seed=1, epsilon_strategy="constant")
    agent_b, _ = train_agent(seed=2, epsilon_strategy="constant")
    assert agent_a.q_table() != agent_b.q_table()


def test_train_agent_sets_agent_attributes() -> None:
    agent, _ = train_agent(seed=42, epsilon_strategy="exponential_decay")
    assert agent.epsilon_strategy == "exponential_decay"
    assert agent.alpha == ALPHA_LEARNING_RATE
    assert agent.gamma == GAMMA_DISCOUNT
    assert agent.total_episodes == TRAINING_EPISODES


def test_train_agent_invalid_strategy_raises() -> None:
    with pytest.raises(ValueError):
        train_agent(seed=42, epsilon_strategy="nonexistent")


# ── evaluate_agent ───────────────────────────────────────────────────────────


def test_evaluate_agent_returns_float_tuple() -> None:
    agent, _ = train_agent(seed=42, epsilon_strategy="constant")
    result = evaluate_agent(agent, n_episodes=10, seed=42)
    assert isinstance(result, tuple)
    assert len(result) == 3
    for rate in result:
        assert isinstance(rate, float)


def test_evaluate_agent_rates_sum_to_one() -> None:
    agent, _ = train_agent(seed=42, epsilon_strategy="constant")
    win_rate, draw_rate, loss_rate = evaluate_agent(agent, n_episodes=20, seed=42)
    assert abs(win_rate + draw_rate + loss_rate - 1.0) < 1e-6


def test_evaluate_agent_rates_in_unit_interval() -> None:
    agent, _ = train_agent(seed=42, epsilon_strategy="constant")
    win_rate, draw_rate, loss_rate = evaluate_agent(agent, n_episodes=20, seed=42)
    assert 0.0 <= win_rate <= 1.0
    assert 0.0 <= draw_rate <= 1.0
    assert 0.0 <= loss_rate <= 1.0


def test_evaluate_agent_zero_episodes() -> None:
    agent, _ = train_agent(seed=42, epsilon_strategy="constant")
    win_rate, draw_rate, loss_rate = evaluate_agent(agent, n_episodes=0, seed=42)
    assert win_rate == 0.0
    assert draw_rate == 0.0
    assert loss_rate == 0.0


def test_evaluate_agent_deterministic() -> None:
    """Same agent state, n_episodes, and seed must give the same result."""
    agent_a, _ = train_agent(seed=42, epsilon_strategy="constant")
    agent_b, _ = train_agent(seed=42, epsilon_strategy="constant")
    assert evaluate_agent(agent_a, n_episodes=10, seed=42) == evaluate_agent(
        agent_b, n_episodes=10, seed=42
    )


def test_evaluate_agent_trained_outperforms_zero() -> None:
    """A trained agent must achieve a strictly positive win rate.

    With random-opponent play, a trivially trained agent should win some
    fraction of games; a no-op implementation that never trains would
    fail this test.
    """
    agent, _ = train_agent(seed=42, epsilon_strategy="constant")
    win_rate, _, _ = evaluate_agent(agent, n_episodes=50, seed=42)
    assert win_rate > 0.0


def test_evaluate_agent_different_seeds_differ() -> None:
    """Different evaluation seeds should generally yield different outcomes."""
    agent, _ = train_agent(seed=42, epsilon_strategy="constant")
    r1 = evaluate_agent(agent, n_episodes=10, seed=100)
    r2 = evaluate_agent(agent, n_episodes=10, seed=200)
    assert r1 != r2


# ── USE_SYMMETRY constant ────────────────────────────────────────────────────


def test_use_symmetry_is_true() -> None:
    assert USE_SYMMETRY is True
