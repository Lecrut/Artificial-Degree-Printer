import pytest
import numpy as np
from trainer import train_agent, record_training_progress, DEFAULT_CHECKPOINT_INTERVAL
from tic_tac_toe_env import TicTacToeEnv, PLAYER_X, PLAYER_O, REWARD_WIN, REWARD_LOSS
from q_learning_agent import QLearningAgent
from random_agent import RandomAgent


def _make_agent(env, schedule='fixed', eps_start=1.0, eps_min=1.0, decay=0.0, total_episodes=10, seed=42):
    rng = np.random.default_rng(seed)
    return QLearningAgent(
        env=env, alpha=0.1, gamma=0.99,
        epsilon_schedule=schedule, epsilon_start=eps_start,
        epsilon_min=eps_min, epsilon_decay=decay,
        total_episodes=total_episodes, rng=rng,
    )


class TestTrainAgent:
    def test_returns_same_agent_object(self):
        env = TicTacToeEnv()
        agent = _make_agent(env)
        opponent = RandomAgent(env, np.random.default_rng(99))
        returned = train_agent(env, agent, opponent, 2, np.random.default_rng(7))
        assert returned is agent

    def test_zero_episodes_returns_unmodified(self):
        env = TicTacToeEnv()
        agent = _make_agent(env)
        opponent = RandomAgent(env, np.random.default_rng(99))
        returned = train_agent(env, agent, opponent, 0, np.random.default_rng(7))
        assert returned is agent
        policy = returned.get_greedy_policy()
        assert policy == {}

    def test_trains_q_values_nonzero(self):
        env = TicTacToeEnv()
        agent = _make_agent(env, schedule='fixed', eps_start=0.3, eps_min=0.3)
        opponent = RandomAgent(env, np.random.default_rng(99))
        train_agent(env, agent, opponent, 20, np.random.default_rng(7))
        policy = agent.get_greedy_policy()
        assert len(policy) > 0

    def test_completes_and_returns_agent(self):
        env = TicTacToeEnv()
        agent = _make_agent(env, schedule='linear', eps_start=1.0, eps_min=0.1, decay=0.005, total_episodes=15)
        opponent = RandomAgent(env, np.random.default_rng(99))
        returned = train_agent(env, agent, opponent, 15, np.random.default_rng(7))
        assert returned is agent
        policy = returned.get_greedy_policy()
        assert len(policy) > 0

    def test_epsilon_reflects_linear_schedule(self):
        env = TicTacToeEnv()
        agent = _make_agent(env, schedule='linear', eps_start=1.0, eps_min=0.1, decay=0.005, total_episodes=50)
        opponent = RandomAgent(env, np.random.default_rng(99))
        train_agent(env, agent, opponent, 50, np.random.default_rng(7))
        assert agent.current_epsilon < 1.0
        assert agent.current_epsilon >= 0.1

    def test_deterministic_with_same_seeds(self):
        def run_once():
            env = TicTacToeEnv()
            agent = _make_agent(env, seed=42, schedule='fixed', eps_start=0.3, eps_min=0.3)
            opponent = RandomAgent(env, np.random.default_rng(99))
            train_agent(env, agent, opponent, 10, np.random.default_rng(7))
            return dict(agent.get_greedy_policy())

        p1 = run_once()
        p2 = run_once()
        assert p1 == p2

    def test_agent_has_positive_learning(self):
        env = TicTacToeEnv()
        agent = _make_agent(env, schedule='fixed', eps_start=0.3, eps_min=0.3)
        opponent = RandomAgent(env, np.random.default_rng(99))
        train_agent(env, agent, opponent, 50, np.random.default_rng(7))
        policy = agent.get_greedy_policy()
        assert len(policy) > 0, "Agent policy should be non-empty after 50 episodes of training"


class TestRecordTrainingProgress:
    def test_returns_list(self):
        env = TicTacToeEnv()
        agent = _make_agent(env)
        opponent = RandomAgent(env, np.random.default_rng(99))
        result = record_training_progress(
            agent, opponent, env, 10, 5, np.random.default_rng(7)
        )
        assert isinstance(result, list)

    def test_zero_episodes_returns_empty(self):
        env = TicTacToeEnv()
        agent = _make_agent(env)
        opponent = RandomAgent(env, np.random.default_rng(99))
        result = record_training_progress(
            agent, opponent, env, 0, 10, np.random.default_rng(7)
        )
        assert result == []

    def test_correct_number_of_checkpoints(self):
        env = TicTacToeEnv()
        agent = _make_agent(env)
        opponent = RandomAgent(env, np.random.default_rng(99))
        for num_ep, interval in [(10, 5), (7, 3), (6, 6)]:
            result = record_training_progress(
                agent, opponent, env, num_ep, interval, np.random.default_rng(7)
            )
            expected = -(-num_ep // interval)  # ceil division
            assert len(result) == expected, (
                f"Expected {expected} checkpoints for {num_ep} episodes / interval {interval}, got {len(result)}"
            )

    def test_entry_keys_and_types(self):
        env = TicTacToeEnv()
        agent = _make_agent(env)
        opponent = RandomAgent(env, np.random.default_rng(99))
        result = record_training_progress(
            agent, opponent, env, 10, 5, np.random.default_rng(7)
        )
        assert len(result) > 0
        for entry in result:
            assert isinstance(entry, dict)
            assert set(entry.keys()) == {'episode', 'win_rate', 'epsilon'}
            assert isinstance(entry['episode'], int)
            assert isinstance(entry['win_rate'], float)
            assert isinstance(entry['epsilon'], float)

    def test_win_rate_in_valid_range(self):
        env = TicTacToeEnv()
        agent = _make_agent(env)
        opponent = RandomAgent(env, np.random.default_rng(99))
        result = record_training_progress(
            agent, opponent, env, 20, 5, np.random.default_rng(7)
        )
        for entry in result:
            assert 0.0 <= entry['win_rate'] <= 1.0, (
                f"win_rate {entry['win_rate']} not in [0, 1]"
            )

    def test_episode_numbers_are_1_indexed_checkpoints(self):
        env = TicTacToeEnv()
        agent = _make_agent(env)
        opponent = RandomAgent(env, np.random.default_rng(99))
        result = record_training_progress(
            agent, opponent, env, 10, 5, np.random.default_rng(7)
        )
        assert result[0]['episode'] == 5
        assert result[-1]['episode'] == 10
        assert len(result) == 2

    def test_non_divisible_last_checkpoint(self):
        env = TicTacToeEnv()
        agent = _make_agent(env)
        opponent = RandomAgent(env, np.random.default_rng(99))
        result = record_training_progress(
            agent, opponent, env, 7, 3, np.random.default_rng(7)
        )
        expected_count = -(-7 // 3)  # ceil(7/3) = 3
        assert len(result) == expected_count
        assert result[0]['episode'] == 3
        assert result[1]['episode'] == 6
        assert result[2]['episode'] == 7

    def test_trains_agent_q_values(self):
        env = TicTacToeEnv()
        agent = _make_agent(env, schedule='fixed', eps_start=0.3, eps_min=0.3)
        opponent = RandomAgent(env, np.random.default_rng(99))
        record_training_progress(
            agent, opponent, env, 30, 10, np.random.default_rng(7)
        )
        policy = agent.get_greedy_policy()
        assert len(policy) > 0, "Agent should have learned some Q-values during training"

    def test_deterministic_same_seeds(self):
        def run_once():
            env = TicTacToeEnv()
            agent = _make_agent(env, seed=42, schedule='fixed', eps_start=0.3, eps_min=0.3)
            opponent = RandomAgent(env, np.random.default_rng(99))
            return record_training_progress(
                agent, opponent, env, 10, 5, np.random.default_rng(7)
            )

        r1 = run_once()
        r2 = run_once()
        assert len(r1) == len(r2)
        for a, b in zip(r1, r2):
            assert a['episode'] == b['episode']
            assert a['win_rate'] == pytest.approx(b['win_rate'])
            assert a['epsilon'] == pytest.approx(b['epsilon'])

    def test_default_checkpoint_interval_is_100(self):
        assert DEFAULT_CHECKPOINT_INTERVAL == 100
