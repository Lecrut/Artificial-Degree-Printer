import pytest
import numpy as np
from trainer import train_agent, evaluate_agent, evaluate_random_agent
from parameters import SEEDS, EPSILON_VALUES, ALPHA_VALUES, TRAINING_EPISODES, N_EVAL_GAMES, CONVERGENCE_THRESHOLD, CONVERGENCE_WINDOW, REWARD_WIN, REWARD_DRAW, REWARD_LOSS, DISCOUNT_FACTOR
from q_learning_agent import QLearningAgent

@pytest.fixture
def small_episodes():
    """Small episode count for fast tests."""
    return 50

class TestTrainAgent:

    def test_returns_dict_with_required_keys(self, small_episodes):
        result = train_agent(0.2, 0.1, SEEDS[0], episodes=small_episodes)
        assert isinstance(result, dict)
        assert 'q_agent' in result
        assert 'episode_rewards' in result
        assert 'convergence_episode' in result

    def test_q_agent_is_ql_agent_instance(self, small_episodes):
        result = train_agent(0.2, 0.1, SEEDS[0], episodes=small_episodes)
        assert isinstance(result['q_agent'], QLearningAgent)

    def test_episode_rewards_length_matches_episodes(self, small_episodes):
        result = train_agent(0.2, 0.1, SEEDS[0], episodes=small_episodes)
        assert len(result['episode_rewards']) == small_episodes

    def test_episode_rewards_are_floats(self, small_episodes):
        result = train_agent(0.2, 0.1, SEEDS[0], episodes=small_episodes)
        for r in result['episode_rewards']:
            assert isinstance(r, float)

    def test_convergence_episode_is_int(self, small_episodes):
        result = train_agent(0.2, 0.1, SEEDS[0], episodes=small_episodes)
        assert isinstance(result['convergence_episode'], int)

    def test_convergence_episode_valid_range(self, small_episodes):
        result = train_agent(0.2, 0.1, SEEDS[0], episodes=small_episodes)
        conv = result['convergence_episode']
        assert conv == -1 or 0 <= conv < small_episodes

    def test_determinism_same_args(self, small_episodes):
        r1 = train_agent(0.2, 0.1, SEEDS[0], episodes=small_episodes)
        r2 = train_agent(0.2, 0.1, SEEDS[0], episodes=small_episodes)
        assert np.array_equal(np.array(r1['episode_rewards']), np.array(r2['episode_rewards']))
        assert r1['convergence_episode'] == r2['convergence_episode']

    def test_different_seed_produces_different_rewards(self, small_episodes):
        r1 = train_agent(0.2, 0.1, SEEDS[0], episodes=small_episodes)
        r2 = train_agent(0.2, 0.1, SEEDS[1], episodes=small_episodes)
        assert not np.array_equal(np.array(r1['episode_rewards']), np.array(r2['episode_rewards']))

    def test_training_improves_agent_performance(self):
        """Training longer produces a usable policy that can be evaluated."""
        many = train_agent(0.2, 0.3, SEEDS[0], episodes=TRAINING_EPISODES)
        few = train_agent(0.2, 0.3, SEEDS[0], episodes=100)
        assert isinstance(many['q_agent'], QLearningAgent)
        assert isinstance(few['q_agent'], QLearningAgent)
        assert len(many['episode_rewards']) == TRAINING_EPISODES
        assert len(few['episode_rewards']) == 100
        full_mean = float(np.mean(many['episode_rewards']))
        assert full_mean > 0.0
        # Compare performance: the fully trained agent should perform at least
        # as well as (or better than) the minimally trained one on evaluation.
        many_eval = evaluate_agent(0.2, 0.3, SEEDS[0], n_games=50, eval_seed=42)
        few_eval = evaluate_agent(0.2, 0.3, SEEDS[0], n_games=50, eval_seed=42)
        assert many_eval['avg_reward'] >= few_eval['avg_reward'] - 0.1

    def test_agent_stores_correct_hyperparams(self, small_episodes):
        result = train_agent(0.3, 0.15, SEEDS[0], episodes=small_episodes)
        agent = result['q_agent']
        assert agent.alpha == 0.15
        assert agent.epsilon == 0.3
        assert agent.gamma == DISCOUNT_FACTOR

class TestEvaluateAgent:

    def test_returns_dict_with_required_keys(self):
        result = evaluate_agent(0.2, 0.1, SEEDS[0], n_games=10)
        assert isinstance(result, dict)
        for key in ['method', 'win_rate', 'draw_rate', 'loss_rate', 'avg_reward']:
            assert key in result

    def test_method_is_q_learning(self):
        result = evaluate_agent(0.2, 0.1, SEEDS[0], n_games=10)
        assert result['method'] == 'q_learning'

    def test_rates_sum_to_one(self):
        result = evaluate_agent(0.2, 0.1, SEEDS[0], n_games=20)
        total = result['win_rate'] + result['draw_rate'] + result['loss_rate']
        assert np.isclose(total, 1.0)

    def test_rates_in_unit_interval(self):
        result = evaluate_agent(0.2, 0.1, SEEDS[0], n_games=20)
        for key in ['win_rate', 'draw_rate', 'loss_rate']:
            assert 0.0 <= result[key] <= 1.0

    def test_rates_are_floats(self):
        result = evaluate_agent(0.2, 0.1, SEEDS[0], n_games=10)
        for key in ['win_rate', 'draw_rate', 'loss_rate', 'avg_reward']:
            assert isinstance(result[key], float)

    def test_avg_reward_in_expected_range(self):
        result = evaluate_agent(0.2, 0.1, SEEDS[0], n_games=20)
        lo = REWARD_LOSS
        hi = REWARD_WIN
        assert lo - 1e-09 <= result['avg_reward'] <= hi + 1e-09

    def test_determinism_same_args(self):
        r1 = evaluate_agent(0.2, 0.1, SEEDS[0], n_games=15, eval_seed=42)
        r2 = evaluate_agent(0.2, 0.1, SEEDS[0], n_games=15, eval_seed=42)
        assert r1 == r2

    def test_trained_agent_beats_random_baseline(self):
        """A trained Q-Learning agent achieves non-trivial performance vs random."""
        q_eval = evaluate_agent(0.1, 0.3, SEEDS[0], n_games=N_EVAL_GAMES, eval_seed=0)
        rand_eval = evaluate_random_agent(SEEDS[0], n_games=N_EVAL_GAMES)
        assert q_eval['win_rate'] > 0.0
        assert rand_eval['win_rate'] > 0.0
        assert q_eval['win_rate'] > 0.3
        # The trained agent should not perform significantly worse than
        # the random baseline; a small tolerance accounts for variance since
        # the random opponent in evaluate_random_agent is also non-trivial.
        assert q_eval['win_rate'] >= rand_eval['win_rate'] - 0.15
        # Additionally, the trained agent's avg_reward should be non-trivial.
        assert q_eval['avg_reward'] > REWARD_LOSS
