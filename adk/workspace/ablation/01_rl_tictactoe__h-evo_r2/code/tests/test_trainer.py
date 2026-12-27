import numpy as np
import pytest
from tic_tac_toe import REWARD_WIN, REWARD_LOSS, REWARD_DRAW, TicTacToeEnv, random_policy
from q_learning_agent import QLearningAgent
from trainer import train_qlearning, evaluate_greedy

def test_train_qlearning_returns_tuple_of_two():
    episodes = 30
    result = train_qlearning(alpha=0.1, gamma=0.9, epsilon=0.2, train_episodes=episodes, seed=42)
    assert isinstance(result, tuple)
    assert len(result) == 2
    records, agent = result
    assert isinstance(records, list)
    assert len(records) == episodes
    assert isinstance(agent, QLearningAgent)

def test_train_qlearning_zero_episodes_returns_empty():
    result = train_qlearning(alpha=0.1, gamma=0.9, epsilon=0.2, train_episodes=0, seed=42)
    assert isinstance(result, tuple)
    assert len(result) == 2
    records, agent = result
    assert records == []
    assert isinstance(agent, QLearningAgent)
    assert len(agent.get_q_table()) == 0

def test_train_qlearning_record_keys_and_types():
    records, agent = train_qlearning(alpha=0.1, gamma=0.9, epsilon=0.2, train_episodes=5, seed=1)
    for i, record in enumerate(records):
        assert isinstance(record, dict)
        assert set(record.keys()) == {'episode', 'result', 'cumulative_reward'}
        assert isinstance(record['episode'], int)
        assert isinstance(record['result'], (int, float))
        assert isinstance(record['cumulative_reward'], (int, float))

def test_train_qlearning_episode_numbers_are_1_indexed_sequential():
    records, agent = train_qlearning(alpha=0.1, gamma=0.9, epsilon=0.2, train_episodes=10, seed=7)
    episode_nums = [rec['episode'] for rec in records]
    assert episode_nums == list(range(1, 11))

def test_train_qlearning_result_values_are_valid_rewards():
    valid = {REWARD_WIN, REWARD_LOSS, REWARD_DRAW}
    records, agent = train_qlearning(alpha=0.1, gamma=0.9, epsilon=0.2, train_episodes=50, seed=42)
    for record in records:
        assert record['result'] in valid, f"Unexpected reward: {record['result']}"

def test_train_qlearning_cumulative_equals_terminal_reward():
    records, agent = train_qlearning(alpha=0.1, gamma=0.9, epsilon=0.2, train_episodes=20, seed=99)
    for record in records:
        assert record['cumulative_reward'] == pytest.approx(record['result'])

def test_train_qlearning_determinism():
    r1, a1 = train_qlearning(alpha=0.15, gamma=0.95, epsilon=0.3, train_episodes=30, seed=123)
    r2, a2 = train_qlearning(alpha=0.15, gamma=0.95, epsilon=0.3, train_episodes=30, seed=123)
    assert len(r1) == len(r2)
    for a, b in zip(r1, r2):
        assert a['episode'] == b['episode']
        assert a['result'] == b['result']
        assert a['cumulative_reward'] == b['cumulative_reward']
    assert a1.get_q_table() == a2.get_q_table()

def test_train_qlearning_different_seeds_differ():
    r1, _ = train_qlearning(alpha=0.1, gamma=0.9, epsilon=0.2, train_episodes=100, seed=1)
    r2, _ = train_qlearning(alpha=0.1, gamma=0.9, epsilon=0.2, train_episodes=100, seed=999)
    results1 = [rec['result'] for rec in r1]
    results2 = [rec['result'] for rec in r2]
    assert results1 != results2

def test_train_qlearning_learning_improves():
    records, agent = train_qlearning(alpha=0.5, gamma=0.9, epsilon=0.2, train_episodes=500, seed=42)
    chunk = len(records) // 5
    early_win_rate = sum((1 for r in records[:chunk] if r['result'] == REWARD_WIN)) / chunk
    late_win_rate = sum((1 for r in records[-chunk:] if r['result'] == REWARD_WIN)) / chunk
    assert late_win_rate > early_win_rate

def test_evaluate_greedy_returns_dict_with_correct_keys():
    _, agent = train_qlearning(alpha=0.5, gamma=0.9, epsilon=0.2, train_episodes=200, seed=42)
    metrics = evaluate_greedy(agent, eval_episodes=50, seed=42)
    assert isinstance(metrics, dict)
    assert set(metrics.keys()) == {'win_rate', 'avg_reward', 'convergence_episode', 'q_table_size'}
    assert isinstance(metrics['win_rate'], float)
    assert isinstance(metrics['avg_reward'], float)
    assert isinstance(metrics['convergence_episode'], int)
    assert isinstance(metrics['q_table_size'], int)

def test_evaluate_greedy_win_rate_in_range():
    _, agent = train_qlearning(alpha=0.5, gamma=0.9, epsilon=0.2, train_episodes=200, seed=42)
    metrics = evaluate_greedy(agent, eval_episodes=50, seed=42)
    assert 0.0 <= metrics['win_rate'] <= 1.0

def test_evaluate_greedy_zero_eval_returns_zeros():
    _, agent = train_qlearning(alpha=0.1, gamma=0.9, epsilon=0.2, train_episodes=10, seed=42)
    metrics = evaluate_greedy(agent, eval_episodes=0, seed=42)
    assert metrics['win_rate'] == 0.0
    assert metrics['avg_reward'] == 0.0
    assert metrics['convergence_episode'] == 0
    assert isinstance(metrics['win_rate'], float)
    assert isinstance(metrics['avg_reward'], float)
    assert isinstance(metrics['convergence_episode'], int)

def test_evaluate_greedy_determinism():
    _, agent = train_qlearning(alpha=0.5, gamma=0.9, epsilon=0.2, train_episodes=100, seed=42)
    m1 = evaluate_greedy(agent, eval_episodes=30, seed=42)
    m2 = evaluate_greedy(agent, eval_episodes=30, seed=42)
    for key in m1:
        assert m1[key] == m2[key]

def test_evaluate_greedy_trained_beats_random():
    _, agent = train_qlearning(alpha=0.5, gamma=0.9, epsilon=0.2, train_episodes=500, seed=42)
    metrics = evaluate_greedy(agent, eval_episodes=200, seed=42)
    rng = np.random.default_rng(100)
    env = TicTacToeEnv()
    wins = 0
    eval_n = 200
    for _ in range(eval_n):
        env.reset(seed=int(rng.integers(0, 2 ** 31)))
        while not env.is_terminal():
            action = random_policy(env.legal_actions(), rng)
            result, _, done, _ = env.step(action)
            if done:
                if result == REWARD_WIN:
                    wins += 1
    random_wr = wins / eval_n if eval_n > 0 else 0.0
    assert metrics['win_rate'] > random_wr
