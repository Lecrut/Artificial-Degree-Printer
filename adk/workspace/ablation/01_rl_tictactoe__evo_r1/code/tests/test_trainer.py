import pytest
from q_learning_agent import QLearningAgent
from trainer import train_agent, evaluate_trained_agent, CONVERGENCE_WINDOW, CONVERGENCE_THRESHOLD


def test_train_agent_returns_expected_structure():
    """train_agent returns (QLearningAgent, dict) with the three declared keys."""
    agent, history = train_agent(
        alpha=0.5, gamma=0.5, epsilon_strategy="dynamic",
        training_episodes=20, seed=42,
    )
    assert isinstance(agent, QLearningAgent)
    assert isinstance(history, dict)
    assert set(history.keys()) == {"training_history", "converged_at", "episodes"}
    assert history["episodes"] == 20


def test_train_agent_history_length():
    """training_history is a list of floats whose length equals training_episodes."""
    n = 30
    _, history = train_agent(
        alpha=0.5, gamma=0.5, epsilon_strategy="fixed_0.1",
        training_episodes=n, seed=42,
    )
    th = history["training_history"]
    assert isinstance(th, list)
    assert len(th) == n
    assert all(isinstance(v, float) for v in th)


def test_train_agent_deterministic():
    """Two identical calls produce identical Q-tables and histories."""
    kw = dict(alpha=0.5, gamma=0.5, epsilon_strategy="dynamic", training_episodes=20, seed=42)
    agent_a, hist_a = train_agent(**kw)
    agent_b, hist_b = train_agent(**kw)
    assert hist_a == hist_b
    assert agent_a.get_q_table() == agent_b.get_q_table()


def test_train_agent_zero_episodes():
    """training_episodes=0 yields empty history, None converged_at, empty Q-table."""
    agent, history = train_agent(
        alpha=0.5, gamma=0.5, epsilon_strategy="dynamic",
        training_episodes=0, seed=42,
    )
    assert isinstance(agent, QLearningAgent)
    assert history["training_history"] == []
    assert history["converged_at"] is None
    assert history["episodes"] == 0
    assert agent.get_q_table() == {}


def test_train_agent_populates_q_table():
    """After training the Q-table is non-empty (positive behavioural test)."""
    agent, _ = train_agent(
        alpha=0.5, gamma=0.5, epsilon_strategy="dynamic",
        training_episodes=100, seed=42,
    )
    qt = agent.get_q_table()
    assert isinstance(qt, dict)
    assert len(qt) > 0
    for state_key, action_dict in qt.items():
        assert isinstance(state_key, tuple)
        assert isinstance(action_dict, dict)
        for action_val, q_val in action_dict.items():
            assert isinstance(action_val, int)
            assert isinstance(q_val, float)


def test_train_agent_history_nonzero():
    """After enough episodes the rolling win-rate in training_history is > 0."""
    n = 200
    _, history = train_agent(
        alpha=0.5, gamma=0.5, epsilon_strategy="dynamic",
        training_episodes=n, seed=42,
    )
    th = history["training_history"]
    assert len(th) == n
    assert max(th) > 0.0


def test_train_agent_converged_at_is_int_or_none():
    """converged_at is None or a non-negative integer within range."""
    n = 100
    _, history = train_agent(
        alpha=0.5, gamma=0.5, epsilon_strategy="dynamic",
        training_episodes=n, seed=42,
    )
    ca = history["converged_at"]
    assert ca is None or (isinstance(ca, int) and 0 <= ca < n)


def test_evaluate_trained_agent_returns_expected_structure():
    """evaluate_trained_agent returns a dict with the seven declared keys."""
    agent, _ = train_agent(
        alpha=0.5, gamma=0.5, epsilon_strategy="dynamic",
        training_episodes=50, seed=42,
    )
    result = evaluate_trained_agent(agent, evaluation_games=10, seed=42)
    assert isinstance(result, dict)
    assert set(result.keys()) == {
        "win_rate", "draw_rate", "loss_rate", "n_games", "wins", "draws", "losses",
    }


def test_evaluate_trained_agent_rates_are_valid():
    """All rate values are floats in [0.0, 1.0] and n_games matches input."""
    agent, _ = train_agent(
        alpha=0.5, gamma=0.5, epsilon_strategy="dynamic",
        training_episodes=30, seed=42,
    )
    n = 20
    result = evaluate_trained_agent(agent, evaluation_games=n, seed=42)
    for key in ("win_rate", "draw_rate", "loss_rate"):
        assert isinstance(result[key], float)
        assert 0.0 <= result[key] <= 1.0
    assert result["n_games"] == n


def test_evaluate_trained_agent_counts_consistent():
    """wins, draws, losses are non-negative ints and their sum equals n_games."""
    agent, _ = train_agent(
        alpha=0.5, gamma=0.5, epsilon_strategy="dynamic",
        training_episodes=30, seed=42,
    )
    n = 15
    result = evaluate_trained_agent(agent, evaluation_games=n, seed=42)
    w, d, l = result["wins"], result["draws"], result["losses"]
    assert isinstance(w, int) and w >= 0
    assert isinstance(d, int) and d >= 0
    assert isinstance(l, int) and l >= 0
    assert w + d + l == n
    assert result["losses"] == n - w - d


def test_evaluate_trained_agent_rates_sum_to_one():
    """win_rate + draw_rate + loss_rate equals 1.0 (up to floating-point tolerance)."""
    agent, _ = train_agent(
        alpha=0.5, gamma=0.5, epsilon_strategy="dynamic",
        training_episodes=30, seed=42,
    )
    result = evaluate_trained_agent(agent, evaluation_games=20, seed=42)
    total = result["win_rate"] + result["draw_rate"] + result["loss_rate"]
    assert abs(total - 1.0) < 1e-9


def test_evaluate_trained_agent_zero_games():
    """evaluation_games=0 yields all-zero rates and zero counts."""
    agent, _ = train_agent(
        alpha=0.5, gamma=0.5, epsilon_strategy="dynamic",
        training_episodes=5, seed=42,
    )
    result = evaluate_trained_agent(agent, evaluation_games=0, seed=42)
    for key in ("win_rate", "draw_rate", "loss_rate"):
        assert result[key] == 0.0
    for key in ("n_games", "wins", "draws", "losses"):
        assert result[key] == 0


def test_evaluate_trained_agent_deterministic():
    """Two calls with the same agent state and seed produce identical results."""
    agent, _ = train_agent(
        alpha=0.5, gamma=0.5, epsilon_strategy="dynamic",
        training_episodes=30, seed=42,
    )
    r1 = evaluate_trained_agent(agent, evaluation_games=20, seed=42)
    r2 = evaluate_trained_agent(agent, evaluation_games=20, seed=42)
    assert r1 == r2


def test_trained_agent_learns():
    """A trained agent achieves win_rate substantially above untrained baseline (positive test)."""
    agent, _ = train_agent(
        alpha=0.5, gamma=0.5, epsilon_strategy="dynamic",
        training_episodes=500, seed=42,
    )
    result = evaluate_trained_agent(agent, evaluation_games=50, seed=123)
    assert result["win_rate"] > 0.5


def test_evaluate_does_not_modify_q_table():
    """evaluate_trained_agent leaves the agent's Q-table unchanged."""
    agent, _ = train_agent(
        alpha=0.5, gamma=0.5, epsilon_strategy="dynamic",
        training_episodes=20, seed=42,
    )
    qt_before = dict(agent.get_q_table())
    qt_snapshot = {s: dict(a) for s, a in qt_before.items()}
    evaluate_trained_agent(agent, evaluation_games=10, seed=42)
    qt_after = agent.get_q_table()
    assert qt_after == qt_snapshot


def test_constants_are_correct():
    """CONVERGENCE_WINDOW and CONVERGENCE_THRESHOLD match the declared values."""
    assert CONVERGENCE_WINDOW == 500
    assert CONVERGENCE_THRESHOLD == 0.5
