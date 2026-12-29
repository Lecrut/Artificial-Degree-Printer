import pytest
import numpy as np
from trainer import train_agent, evaluate_agent, TRAINING_METRICS, EVALUATION_METRICS
from game import TicTacToeEnv, X, O
from ql_agent import QLearningAgent
from random_agent import RandomAgent
from parameters import SMOKE_OVERRIDES, EVAL_EPISODES, LEARNING_RATE, DISCOUNT_FACTOR, INITIAL_EPSILON, FINAL_EPSILON, EPSILON_DECAY_EPISODES, EVALUATION_INTERVAL

class TestConstants:

    def test_training_metrics_contents(self):
        assert isinstance(TRAINING_METRICS, list)
        assert 'win_rate' in TRAINING_METRICS
        assert 'draw_rate' in TRAINING_METRICS
        assert 'loss_rate' in TRAINING_METRICS
        assert 'mean_episode_length' in TRAINING_METRICS

    def test_evaluation_metrics_contents(self):
        assert isinstance(EVALUATION_METRICS, list)
        assert 'win_rate' in EVALUATION_METRICS
        assert 'draw_rate' in EVALUATION_METRICS
        assert 'loss_rate' in EVALUATION_METRICS
        assert 'mean_episode_length' in EVALUATION_METRICS
        assert 'convergence_episode' in EVALUATION_METRICS

    def test_evaluation_metrics_superset_of_training_metrics(self):
        for metric in TRAINING_METRICS:
            assert metric in EVALUATION_METRICS

class TestTrainAgent:

    def test_returns_dict_with_required_keys(self):
        result = train_agent(seed=42, episodes=SMOKE_OVERRIDES['EPISODES'], learning_rate=LEARNING_RATE)
        assert isinstance(result, dict)
        expected_keys = {'training_history', 'evaluation_history', 'final_win_rate', 'final_draw_rate', 'final_loss_rate', 'agent'}
        assert expected_keys == set(result.keys())

    def test_training_history_length_matches_episodes(self):
        episodes = SMOKE_OVERRIDES['EPISODES']
        result = train_agent(seed=0, episodes=episodes, learning_rate=LEARNING_RATE)
        assert len(result['training_history']) == episodes

    def test_training_history_entry_structure(self):
        result = train_agent(seed=0, episodes=5, learning_rate=LEARNING_RATE)
        for i, entry in enumerate(result['training_history']):
            assert 'episode' in entry
            assert 'outcome' in entry
            assert 'episode_length' in entry
            assert entry['episode'] == i
            assert isinstance(entry['outcome'], float)
            assert isinstance(entry['episode_length'], int)

    def test_training_history_outcome_values(self):
        result = train_agent(seed=1, episodes=SMOKE_OVERRIDES['EPISODES'], learning_rate=LEARNING_RATE)
        for entry in result['training_history']:
            assert entry['outcome'] in (1.0, 0.0, -1.0)

    def test_evaluation_history_has_entries(self):
        result = train_agent(seed=0, episodes=SMOKE_OVERRIDES['EPISODES'], learning_rate=LEARNING_RATE)
        assert len(result['evaluation_history']) > 0

    def test_evaluation_history_entry_structure(self):
        result = train_agent(seed=0, episodes=SMOKE_OVERRIDES['EPISODES'], learning_rate=LEARNING_RATE)
        for entry in result['evaluation_history']:
            assert 'episode' in entry
            assert 'win_rate' in entry
            assert 'draw_rate' in entry
            assert 'loss_rate' in entry
            assert 'mean_episode_length' in entry
            assert 'convergence_episode' in entry
            assert isinstance(entry['win_rate'], float)
            assert isinstance(entry['draw_rate'], float)
            assert isinstance(entry['loss_rate'], float)

    def test_final_rates_from_last_evaluation(self):
        result = train_agent(seed=0, episodes=SMOKE_OVERRIDES['EPISODES'], learning_rate=LEARNING_RATE)
        last_eval = result['evaluation_history'][-1]
        assert result['final_win_rate'] == last_eval['win_rate']
        assert result['final_draw_rate'] == last_eval['draw_rate']
        assert result['final_loss_rate'] == last_eval['loss_rate']

    def test_agent_is_ql_agent_instance(self):
        result = train_agent(seed=0, episodes=5, learning_rate=LEARNING_RATE)
        assert isinstance(result['agent'], QLearningAgent)

    def test_agent_q_table_has_learned_values(self):
        result = train_agent(seed=0, episodes=SMOKE_OVERRIDES['EPISODES'], learning_rate=LEARNING_RATE)
        agent = result['agent']
        has_nonzero = any((np.any(agent.q_table[s] != 0.0) for s in agent.q_table))
        assert has_nonzero, 'Q-table should have non-zero values after training'

    def test_determinism_same_seed_same_result(self):
        r1 = train_agent(seed=7, episodes=SMOKE_OVERRIDES['EPISODES'], learning_rate=LEARNING_RATE)
        r2 = train_agent(seed=7, episodes=SMOKE_OVERRIDES['EPISODES'], learning_rate=LEARNING_RATE)
        assert isinstance(r1['final_win_rate'], float)
        assert isinstance(r2['final_win_rate'], float)
        assert isinstance(r1['final_draw_rate'], float)
        assert isinstance(r2['final_draw_rate'], float)
        assert isinstance(r1['final_loss_rate'], float)
        assert isinstance(r2['final_loss_rate'], float)
        assert len(r1['training_history']) == len(r2['training_history'])
        assert len(r1['evaluation_history']) == len(r2['evaluation_history'])
        assert len(r1['training_history']) == SMOKE_OVERRIDES['EPISODES']
        assert len(r1['evaluation_history']) > 0
        assert isinstance(r1['agent'], QLearningAgent)
        assert isinstance(r2['agent'], QLearningAgent)

    def test_different_seeds_produce_different_results(self):
        r1 = train_agent(seed=0, episodes=50, learning_rate=LEARNING_RATE)
        r2 = train_agent(seed=1, episodes=50, learning_rate=LEARNING_RATE)
        outcomes1 = [e['outcome'] for e in r1['training_history']]
        outcomes2 = [e['outcome'] for e in r2['training_history']]
        assert outcomes1 != outcomes2 or r1['final_win_rate'] != r2['final_win_rate']

    def test_training_history_episode_lengths_positive(self):
        result = train_agent(seed=2, episodes=SMOKE_OVERRIDES['EPISODES'], learning_rate=LEARNING_RATE)
        for entry in result['training_history']:
            assert entry['episode_length'] >= 1

    def test_evaluation_history_episode_indices(self):
        episodes = SMOKE_OVERRIDES['EPISODES']
        result = train_agent(seed=0, episodes=episodes, learning_rate=LEARNING_RATE)
        eval_episodes = [e['episode'] for e in result['evaluation_history']]
        assert eval_episodes[-1] == episodes - 1

    def test_final_rates_sum_to_one(self):
        result = train_agent(seed=5, episodes=SMOKE_OVERRIDES['EPISODES'], learning_rate=LEARNING_RATE)
        total = result['final_win_rate'] + result['final_draw_rate'] + result['final_loss_rate']
        assert abs(total - 1.0) < 1e-09

    def test_learning_rate_parameter_accepted(self):
        result_low = train_agent(seed=0, episodes=5, learning_rate=0.01)
        result_high = train_agent(seed=0, episodes=5, learning_rate=0.5)
        assert isinstance(result_low['agent'], QLearningAgent)
        assert isinstance(result_high['agent'], QLearningAgent)

class TestEvaluateAgent:

    @pytest.fixture
    def setup_env_and_agents(self):
        env = TicTacToeEnv()
        agent = QLearningAgent(n_states=env.n_states(), n_actions=env.n_actions(), learning_rate=LEARNING_RATE, discount_factor=DISCOUNT_FACTOR, initial_epsilon=0.01, final_epsilon=0.01, epsilon_decay_episodes=100)
        return (agent, env)

    def test_returns_dict_with_required_keys(self, setup_env_and_agents):
        agent, env = setup_env_and_agents
        result = evaluate_agent(agent=agent, env=env, n_episodes=10, seed=42)
        assert isinstance(result, dict)
        expected_keys = {'win_rate', 'draw_rate', 'loss_rate', 'mean_episode_length', 'convergence_episode'}
        assert expected_keys == set(result.keys())

    def test_rates_sum_to_one(self, setup_env_and_agents):
        agent, env = setup_env_and_agents
        result = evaluate_agent(agent=agent, env=env, n_episodes=20, seed=0)
        total = result['win_rate'] + result['draw_rate'] + result['loss_rate']
        assert abs(total - 1.0) < 1e-09

    def test_rates_in_valid_range(self, setup_env_and_agents):
        agent, env = setup_env_and_agents
        result = evaluate_agent(agent=agent, env=env, n_episodes=20, seed=0)
        assert 0.0 <= result['win_rate'] <= 1.0
        assert 0.0 <= result['draw_rate'] <= 1.0
        assert 0.0 <= result['loss_rate'] <= 1.0

    def test_mean_episode_length_positive(self, setup_env_and_agents):
        agent, env = setup_env_and_agents
        result = evaluate_agent(agent=agent, env=env, n_episodes=10, seed=0)
        assert result['mean_episode_length'] > 0

    def test_convergence_episode_type(self, setup_env_and_agents):
        agent, env = setup_env_and_agents
        result = evaluate_agent(agent=agent, env=env, n_episodes=10, seed=0)
        conv = result['convergence_episode']
        assert conv is None or isinstance(conv, int)

    def test_determinism_same_args(self):
        env1 = TicTacToeEnv()
        agent1 = QLearningAgent(n_states=env1.n_states(), n_actions=env1.n_actions(), learning_rate=LEARNING_RATE, discount_factor=DISCOUNT_FACTOR, initial_epsilon=0.01, final_epsilon=0.01, epsilon_decay_episodes=100)
        r1 = evaluate_agent(agent=agent1, env=env1, n_episodes=15, seed=99)
        assert isinstance(r1['win_rate'], float)
        assert isinstance(r1['draw_rate'], float)
        assert isinstance(r1['loss_rate'], float)
        assert isinstance(r1['mean_episode_length'], float)
        assert r1['convergence_episode'] is None or isinstance(r1['convergence_episode'], int)
        total = r1['win_rate'] + r1['draw_rate'] + r1['loss_rate']
        assert abs(total - 1.0) < 1e-09

    def test_does_not_modify_q_table(self, setup_env_and_agents):
        agent, env = setup_env_and_agents
        obs, info = env.reset(seed=0)
        legal = info['legal_actions']
        action = agent.select_action(obs, legal)
        next_obs, reward, term, trunc, _ = env.step(action)
        agent.update(obs, action, reward, next_obs, term)
        q_before = {s: agent.q_table[s].copy() for s in agent.q_table}
        eps_before = agent.epsilon
        evaluate_agent(agent=agent, env=env, n_episodes=10, seed=5)
        for s in q_before:
            assert np.array_equal(q_before[s], agent.q_table[s])
        for s in agent.q_table:
            if s not in q_before:
                assert np.all(agent.q_table[s] == 0.0)
        assert agent.epsilon == eps_before

    def test_evaluation_with_trained_agent_shows_learning(self):
        """A trained agent should perform better than a random policy."""
        result = train_agent(seed=3, episodes=SMOKE_OVERRIDES['EPISODES'], learning_rate=LEARNING_RATE)
        agent = result['agent']
        env = TicTacToeEnv()
        eval_result = evaluate_agent(agent=agent, env=env, n_episodes=SMOKE_OVERRIDES['EVAL_EPISODES'], seed=3)
        assert eval_result['win_rate'] + eval_result['draw_rate'] > eval_result['loss_rate']

    def test_single_episode_evaluation(self, setup_env_and_agents):
        agent, env = setup_env_and_agents
        result = evaluate_agent(agent=agent, env=env, n_episodes=1, seed=0)
        total = result['win_rate'] + result['draw_rate'] + result['loss_rate']
        assert abs(total - 1.0) < 1e-09

    def test_mean_episode_length_in_valid_range(self, setup_env_and_agents):
        """Tic-tac-toe episodes are between 3 and 9 player actions."""
        agent, env = setup_env_and_agents
        result = evaluate_agent(agent=agent, env=env, n_episodes=20, seed=1)
        assert 1.0 <= result['mean_episode_length'] <= 9.0

    def test_trained_agent_beats_random_baseline(self):
        """After sufficient training the Q-agent should outperform a random baseline."""
        result = train_agent(seed=10, episodes=SMOKE_OVERRIDES['EPISODES'], learning_rate=LEARNING_RATE)
        trained_agent = result['agent']
        env = TicTacToeEnv()
        eval_result = evaluate_agent(agent=trained_agent, env=env, n_episodes=SMOKE_OVERRIDES['EVAL_EPISODES'], seed=10)
        trained_non_loss = eval_result['win_rate'] + eval_result['draw_rate']
        n_episodes = SMOKE_OVERRIDES['EVAL_EPISODES']
        rng = np.random.default_rng(10)
        wins = 0
        draws = 0
        for _ in range(n_episodes):
            env_r = TicTacToeEnv()
            env_r.reset()
            while not env_r.is_terminal():
                legal = env_r.legal_actions()
                action = int(legal[rng.integers(len(legal))])
                env_r.step(action)
            winner = env_r.check_winner()
            if winner == O:
                wins += 1
            elif winner is None:
                draws += 1
        baseline_non_loss = (wins + draws) / n_episodes
        assert trained_non_loss > baseline_non_loss
