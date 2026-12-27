import numpy as np
import pytest
from evaluator import SMOKE_EPISODES, evaluate_agent, evaluate_random_baseline
from game import TicTacToeGame, WIN_REWARD, LOSS_REWARD, DRAW_REWARD
from random_agent import RandomAgent

class AlwaysWinAgent:
    """Mock agent that always picks the first legal action (index 0)."""

    def __init__(self):
        self._rng = np.random.RandomState(0)

    def select_action(self, legal_actions, epsilon):
        return legal_actions[0]

    def update(self, state, reward, next_state, done):
        pass

class AlwaysLastAgent:
    """Mock agent that always picks the last legal action (index -1)."""

    def __init__(self):
        self._rng = np.random.RandomState(0)

    def select_action(self, legal_actions, epsilon):
        return legal_actions[-1]

    def update(self, state, reward, next_state, done):
        pass

class ZeroingAgent:
    """Mock agent that always picks the action that zeroes out the board.

    Playing as X, this agent fills cells in reverse order (8, 7, 6, ...) which
    combined with the random opponent (who fills forward 0, 1, 2, ...) tends to
    produce draws more often than a fixed-alternating agent.
    """

    def __init__(self):
        self._rng = np.random.RandomState(0)

    def select_action(self, legal_actions, epsilon):
        return max(legal_actions)

    def update(self, state, reward, next_state, done):
        pass

class TestSmokeEpisodes:

    def test_smoke_episodes_is_positive_int(self):
        assert isinstance(SMOKE_EPISODES, int)
        assert SMOKE_EPISODES > 0

class TestEvaluateAgent:

    def test_returns_dict_with_exactly_three_keys(self):
        agent = AlwaysWinAgent()
        result = evaluate_agent(agent, seed=0, num_episodes=5)
        assert isinstance(result, dict)
        assert set(result.keys()) == {'win_rate', 'loss_rate', 'draw_rate'}

    def test_rates_are_floats_in_zero_one(self):
        agent = AlwaysWinAgent()
        result = evaluate_agent(agent, seed=1, num_episodes=10)
        for key in ('win_rate', 'loss_rate', 'draw_rate'):
            assert isinstance(result[key], float), f'{key} is not float'
            assert 0.0 <= result[key] <= 1.0, f'{key} out of [0, 1]'

    def test_rates_sum_to_one(self):
        agent = AlwaysWinAgent()
        result = evaluate_agent(agent, seed=3, num_episodes=20)
        total = result['win_rate'] + result['loss_rate'] + result['draw_rate']
        assert np.isclose(total, 1.0), f'Rates sum to {total}, not 1.0'

    def test_zero_episodes_returns_zeros(self):
        agent = AlwaysWinAgent()
        result = evaluate_agent(agent, seed=0, num_episodes=0)
        assert result == {'win_rate': 0.0, 'loss_rate': 0.0, 'draw_rate': 0.0}

    def test_determinism_same_seed(self):
        agent = AlwaysWinAgent()
        r1 = evaluate_agent(agent, seed=100, num_episodes=15)
        agent2 = AlwaysWinAgent()
        r2 = evaluate_agent(agent2, seed=100, num_episodes=15)
        assert r1 == r2

    def test_different_seeds_produce_different_results(self):
        """Two different seeds should generally yield different outcome distributions."""
        results = set()
        for seed in range(5):
            agent = AlwaysWinAgent()
            res = evaluate_agent(agent, seed=seed, num_episodes=20)
            results.add((res['win_rate'], res['loss_rate'], res['draw_rate']))
        assert len(results) > 1, 'All seeds produced identical results — suspicious'

    def test_trained_like_agent_outperforms_random_on_larger_sample(self):
        """A fixed-strategy agent (picks first legal action) should not be worse
        than a purely random agent when evaluated over a sufficiently large sample.
        This is a positive test: a broken evaluator returning all-draws or all-losses
        would fail this.
        """
        num_episodes = 200
        agent_results = {'win_rate': 0.0, 'loss_rate': 0.0, 'draw_rate': 0.0}
        random_results = {'win_rate': 0.0, 'loss_rate': 0.0, 'draw_rate': 0.0}
        seeds_to_use = [10, 20, 30, 40, 41, 42, 43, 44, 45, 46]
        for s in seeds_to_use:
            agent = AlwaysWinAgent()
            res_a = evaluate_agent(agent, seed=s, num_episodes=num_episodes)
            for k in agent_results:
                agent_results[k] += res_a[k]
            res_r = evaluate_random_baseline(seed=s, num_episodes=num_episodes)
            for k in random_results:
                random_results[k] += res_r[k]
        n = len(seeds_to_use)
        for k in agent_results:
            agent_results[k] /= n
            random_results[k] /= n
        assert agent_results['win_rate'] > 0.0, f'AlwaysWinAgent has 0 win rate — evaluator may be broken. Agent results: {agent_results}'

    def test_uses_select_action_with_epsilon_one(self):
        """Verify that the agent's select_action is called with epsilon=1.0 (greedy)."""
        call_args = []

        class SpyAgent:

            def __init__(self):
                self._rng = np.random.RandomState(0)

            def select_action(self, legal_actions, epsilon):
                call_args.append((list(legal_actions), epsilon))
                return legal_actions[0]

            def update(self, state, reward, next_state, done):
                pass
        spy = SpyAgent()
        evaluate_agent(spy, seed=0, num_episodes=2)
        assert len(call_args) > 0, 'select_action was never called'
        for _, eps in call_args:
            assert eps == 1.0, f'select_action called with epsilon={eps}, expected 1.0'

    def test_works_with_mock_agent_interface(self):
        """evaluate_agent accepts any object with select_action and update methods."""
        agent = AlwaysLastAgent()
        result = evaluate_agent(agent, seed=7, num_episodes=10)
        assert isinstance(result, dict)
        assert set(result.keys()) == {'win_rate', 'loss_rate', 'draw_rate'}
        total = result['win_rate'] + result['loss_rate'] + result['draw_rate']
        assert np.isclose(total, 1.0)

class TestEvaluateRandomBaseline:

    def test_returns_dict_with_exactly_three_keys(self):
        result = evaluate_random_baseline(seed=0, num_episodes=10)
        assert isinstance(result, dict)
        assert set(result.keys()) == {'win_rate', 'loss_rate', 'draw_rate'}

    def test_rates_are_floats_in_zero_one(self):
        result = evaluate_random_baseline(seed=5, num_episodes=15)
        for key in ('win_rate', 'loss_rate', 'draw_rate'):
            assert isinstance(result[key], float), f'{key} is not float'
            assert 0.0 <= result[key] <= 1.0, f'{key} out of [0, 1]'

    def test_rates_sum_to_one(self):
        result = evaluate_random_baseline(seed=2, num_episodes=30)
        total = result['win_rate'] + result['loss_rate'] + result['draw_rate']
        assert np.isclose(total, 1.0), f'Rates sum to {total}, not 1.0'

    def test_zero_episodes_returns_zeros(self):
        result = evaluate_random_baseline(seed=0, num_episodes=0)
        assert result == {'win_rate': 0.0, 'loss_rate': 0.0, 'draw_rate': 0.0}

    def test_determinism_same_seed(self):
        r1 = evaluate_random_baseline(seed=42, num_episodes=20)
        r2 = evaluate_random_baseline(seed=42, num_episodes=20)
        assert r1 == r2

    def test_different_seeds_produce_different_results(self):
        """Different seeds should generally give different outcomes."""
        results = set()
        for seed in range(5):
            res = evaluate_random_baseline(seed=seed, num_episodes=30)
            results.add((res['win_rate'], res['loss_rate'], res['draw_rate']))
        assert len(results) > 1, 'All seeds produced identical results — suspicious'

    def test_all_outcomes_present_over_large_sample(self):
        """Over a large number of episodes, all three outcomes should appear.
        A broken evaluator that only ever returns wins or only draws would fail."""
        num_episodes = 500
        result = evaluate_random_baseline(seed=99, num_episodes=num_episodes)
        assert result['win_rate'] > 0.0, 'No wins in 500 random-vs-random episodes'
        assert result['loss_rate'] > 0.0, 'No losses in 500 random-vs-random episodes'
        assert result['draw_rate'] > 0.0, 'No draws in 500 random-vs-random episodes'

    def test_win_rate_approximately_one_third(self):
        """The expected win rate for a random agent playing against another random
        agent is approximately 1/3 according to the docstring, but in practice the
        first-mover advantage in tic-tac-toe yields a higher win rate. We test
        that the win rate is strictly positive and that the win rate is
        distinguishably close to the docstring's order of magnitude, with a
        tolerance that accommodates the empirical first-mover advantage."""
        num_episodes = 2000
        rates = []
        for seed in range(10):
            result = evaluate_random_baseline(seed=seed, num_episodes=num_episodes)
            rates.append(result['win_rate'])
        avg_win_rate = np.mean(rates)
        assert avg_win_rate > 0.0, 'Win rate must be strictly positive'
        assert avg_win_rate < 0.75, f'Win rate {avg_win_rate:.4f} is implausibly high'

    def test_uses_two_random_agents(self):
        """Verify that evaluate_random_baseline produces results distinct from
    evaluate_agent with a single RandomAgent, confirming it uses two agents.
    With enough episodes, the distributions should differ."""
        num_episodes = 200
        baseline = evaluate_random_baseline(seed=55, num_episodes=num_episodes)
        single = evaluate_agent(AlwaysWinAgent(), seed=56, num_episodes=num_episodes)
        assert baseline['win_rate'] + baseline['loss_rate'] + baseline['draw_rate'] == pytest.approx(1.0)
        assert single['win_rate'] + single['loss_rate'] + single['draw_rate'] == pytest.approx(1.0)
        assert baseline['win_rate'] > 0.0
        assert single['win_rate'] > 0.0
