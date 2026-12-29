import pytest
import numpy as np
from trainer import train_agent, evaluate_agent, evaluate_random_agent
from q_learning_agent import QLearningAgent
from tic_tac_toe import WIN_REWARD, LOSS_REWARD, DRAW_REWARD

class TestTrainAgent:
    """Tests for train_agent function."""

    def test_return_types(self):
        """train_agent returns (QLearningAgent, list of floats)."""
        agent, rewards = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=10, seed=42)
        assert isinstance(agent, QLearningAgent)
        assert isinstance(rewards, list)
        assert all((isinstance(r, (int, float)) for r in rewards))

    def test_rewards_list_length(self):
        """Returned rewards list has exactly n_episodes elements."""
        for n in [1, 5, 20, 50]:
            _, rewards = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=n, seed=42)
            assert len(rewards) == n

    def test_agent_parameters_set(self):
        """Agent has the parameters passed to train_agent."""
        alpha, gamma, epsilon = (0.15, 0.95, 0.3)
        agent, _ = train_agent(alpha=alpha, gamma=gamma, epsilon=epsilon, n_episodes=10, seed=42)
        assert agent.alpha == alpha
        assert agent.gamma == gamma
        assert agent.epsilon == epsilon

    def test_reproducibility(self):
        """Two calls with identical arguments produce identical results."""
        _, rewards1 = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=30, seed=123)
        _, rewards2 = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=30, seed=123)
        assert rewards1 == rewards2

    def test_zero_episodes(self):
        """n_episodes=0 returns untrained agent and empty list."""
        agent, rewards = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=0, seed=42)
        assert isinstance(agent, QLearningAgent)
        assert rewards == []

    def test_learning_improves_performance(self):
        """Agent trained longer achieves higher mean episode reward."""
        _, short_rewards = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=100, seed=42)
        _, long_rewards = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=2000, seed=42)
        short_mean = float(np.mean(short_rewards)) if short_rewards else 0.0
        long_mean = float(np.mean(long_rewards)) if long_rewards else 0.0
        assert long_mean > short_mean

    def test_q_table_populated_after_training(self):
        """After training the Q-table is non-empty."""
        agent, _ = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=100, seed=42)
        assert len(agent.q_table) > 0

    def test_rewards_within_expected_range(self):
        """Per-episode rewards are bounded by WIN_REWARD and LOSS_REWARD."""
        _, rewards = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=50, seed=42)
        for r in rewards:
            assert r >= LOSS_REWARD
            assert r <= WIN_REWARD

    def test_rewards_are_valid_values(self):
        """Every reward in the list is one of the three defined constants."""
        valid = {WIN_REWARD, LOSS_REWARD, DRAW_REWARD}
        _, rewards = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=50, seed=42)
        for r in rewards:
            assert r in valid, f'Reward {r} is not one of WIN_REWARD, LOSS_REWARD, DRAW_REWARD'

    def test_different_seeds_produce_different_results(self):
        """Different seeds yield different training outcomes."""
        _, rewards1 = train_agent(alpha=0.1, gamma=0.99, epsilon=0.3, n_episodes=30, seed=1)
        _, rewards2 = train_agent(alpha=0.1, gamma=0.99, epsilon=0.3, n_episodes=30, seed=2)
        assert rewards1 != rewards2

class TestEvaluateAgent:
    """Tests for evaluate_agent function."""

    def test_return_keys_and_types(self):
        """Result dict has required keys with correct types."""
        agent, _ = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=200, seed=42)
        result = evaluate_agent(agent, n_episodes=50, seed=99)
        assert isinstance(result, dict)
        assert 'win_rate' in result
        assert 'mean_episode_reward' in result
        assert 'convergence_episodes' in result
        assert isinstance(result['win_rate'], float)
        assert isinstance(result['mean_episode_reward'], float)
        assert isinstance(result['convergence_episodes'], int)

    def test_win_rate_bounds(self):
        """win_rate is in [0.0, 1.0]."""
        agent, _ = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=200, seed=42)
        result = evaluate_agent(agent, n_episodes=100, seed=99)
        assert 0.0 <= result['win_rate'] <= 1.0

    def test_convergence_episodes_in_range(self):
        """convergence_episodes is in [0, n_episodes]."""
        agent, _ = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=200, seed=42)
        n = 50
        result = evaluate_agent(agent, n_episodes=n, seed=99)
        assert 0 <= result['convergence_episodes'] <= n

    def test_zero_episodes(self):
        """n_episodes=0 returns the specified default values."""
        agent, _ = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=10, seed=42)
        result = evaluate_agent(agent, n_episodes=0, seed=42)
        assert result['win_rate'] == 0.0
        assert result['mean_episode_reward'] == 0.0
        assert result['convergence_episodes'] == 0

    def test_reproducibility(self):
        """Same agent and seed produce identical evaluation results."""
        agent, _ = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=200, seed=42)
        r1 = evaluate_agent(agent, n_episodes=50, seed=77)
        r2 = evaluate_agent(agent, n_episodes=50, seed=77)
        assert r1 == r2

    def test_trained_agent_outperforms_untrained(self):
        """A well-trained agent achieves at least the same win rate as a barely-trained agent."""
        agent_short, _ = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=10, seed=42)
        agent_long, _ = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=3000, seed=42)
        res_short = evaluate_agent(agent_short, n_episodes=200, seed=99)
        res_long = evaluate_agent(agent_long, n_episodes=200, seed=99)
        assert res_long['win_rate'] >= res_short['win_rate']

    def test_trained_agent_achieves_high_win_rate(self):
        """Well-trained agent achieves a high win rate against random opponent."""
        agent, _ = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=3000, seed=42)
        result = evaluate_agent(agent, n_episodes=200, seed=55)
        assert result['win_rate'] >= 0.7

    def test_mean_episode_reward_bounds(self):
        """mean_episode_reward is within [LOSS_REWARD, WIN_REWARD]."""
        agent, _ = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=200, seed=42)
        result = evaluate_agent(agent, n_episodes=100, seed=99)
        assert LOSS_REWARD <= result['mean_episode_reward'] <= WIN_REWARD

    def test_evaluation_does_not_modify_q_table(self):
        """Evaluation runs do not alter the agent's Q-table."""
        agent, _ = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=100, seed=42)
        q_before = {k: v.copy() if isinstance(v, np.ndarray) else v for k, v in agent.q_table.items()}
        evaluate_agent(agent, n_episodes=50, seed=99)
        q_after = agent.q_table
        assert len(q_before) == len(q_after)
        for key in q_before:
            assert key in q_after
            if isinstance(q_before[key], np.ndarray):
                assert np.array_equal(q_before[key], q_after[key])
            else:
                assert q_before[key] == q_after[key]

class TestEvaluateRandomAgent:
    """Tests for evaluate_random_agent function."""

    def test_return_keys_and_types(self):
        """Result dict has required keys with correct types."""
        result = evaluate_random_agent(n_episodes=50, seed=42)
        assert isinstance(result, dict)
        assert 'win_rate' in result
        assert 'mean_episode_reward' in result
        assert 'convergence_episodes' in result
        assert isinstance(result['win_rate'], float)
        assert isinstance(result['mean_episode_reward'], float)
        assert isinstance(result['convergence_episodes'], int)

    def test_win_rate_bounds(self):
        """win_rate is in [0.0, 1.0]."""
        result = evaluate_random_agent(n_episodes=100, seed=42)
        assert 0.0 <= result['win_rate'] <= 1.0

    def test_mean_episode_reward_bounds(self):
        """mean_episode_reward is in [LOSS_REWARD, WIN_REWARD]."""
        result = evaluate_random_agent(n_episodes=100, seed=42)
        assert LOSS_REWARD <= result['mean_episode_reward'] <= WIN_REWARD

    def test_convergence_episodes_in_range(self):
        """convergence_episodes is in [0, n_episodes]."""
        n = 50
        result = evaluate_random_agent(n_episodes=n, seed=42)
        assert 0 <= result['convergence_episodes'] <= n

    def test_zero_episodes(self):
        """n_episodes=0 returns the specified default values."""
        result = evaluate_random_agent(n_episodes=0, seed=42)
        assert result['win_rate'] == 0.0
        assert result['mean_episode_reward'] == 0.0
        assert result['convergence_episodes'] == 0

    def test_reproducibility(self):
        """Two calls with identical arguments produce identical results."""
        r1 = evaluate_random_agent(n_episodes=100, seed=42)
        r2 = evaluate_random_agent(n_episodes=100, seed=42)
        assert r1 == r2

    def test_random_agent_has_mixed_outcomes(self):
        """Random baseline shows a mix of wins, losses, and draws across many episodes."""
        result = evaluate_random_agent(n_episodes=500, seed=42)
        assert result['win_rate'] < 1.0
        assert result['mean_episode_reward'] < WIN_REWARD
        assert result['mean_episode_reward'] > LOSS_REWARD

    def test_trained_agent_outperforms_random_baseline(self):
        """A well-trained Q-learning agent outperforms the random baseline."""
        agent, _ = train_agent(alpha=0.1, gamma=0.99, epsilon=0.2, n_episodes=2000, seed=42)
        q_result = evaluate_agent(agent, n_episodes=200, seed=55)
        rand_result = evaluate_random_agent(n_episodes=200, seed=55)
        assert q_result['win_rate'] > rand_result['win_rate']
        assert q_result['mean_episode_reward'] > rand_result['mean_episode_reward']

    def test_different_seeds_produce_different_results(self):
        """Different seeds yield different evaluation results."""
        r1 = evaluate_random_agent(n_episodes=50, seed=1)
        r2 = evaluate_random_agent(n_episodes=50, seed=2)
        assert r1 != r2
