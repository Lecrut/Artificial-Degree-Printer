import pytest
from q_learning_agent import QLearningAgent

class TestQLearningAgentInit:

    def test_stores_hyperparameters(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.2, seed=42)
        assert agent.alpha == 0.1
        assert agent.gamma == 0.9
        assert agent.epsilon == 0.2

    def test_q_table_starts_empty(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.2, seed=42)
        assert agent.q_table == {}
        assert isinstance(agent.q_table, dict)

    def test_deterministic_construction(self):
        a1 = QLearningAgent(alpha=0.5, gamma=0.95, epsilon=0.1, seed=7)
        a2 = QLearningAgent(alpha=0.5, gamma=0.95, epsilon=0.1, seed=7)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        moves = [0, 1, 2, 3, 4]
        a1.q_table[state, 2] = 5.0
        a2.q_table[state, 2] = 5.0
        actions1 = [a1.select_action(moves, training=True, state=state) for _ in range(20)]
        actions2 = [a2.select_action(moves, training=True, state=state) for _ in range(20)]
        assert actions1 == actions2
        assert actions1.count(2) > 10

class TestSelectAction:

    def test_returns_int_from_legal_moves(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.2, seed=0)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        moves = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        for training in [True, False]:
            action = agent.select_action(moves, training=training, state=state)
            assert isinstance(action, int)
            assert action in moves

    def test_raises_on_empty_legal_moves(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.2, seed=0)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        with pytest.raises(ValueError):
            agent.select_action([], training=True, state=state)
        with pytest.raises(ValueError):
            agent.select_action([], training=False, state=state)

    def test_evaluation_mode_is_greedy_deterministic(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=0.3, seed=42)
        state = (0, 1, 2, 0, 0, 0, 0, 0, 0)
        agent.q_table[state, 0] = 5.0
        agent.q_table[state, 1] = 2.0
        moves = [0, 1, 2, 3]
        results = [agent.select_action(moves, training=False, state=state) for _ in range(10)]
        assert all((r == 0 for r in results))

    def test_evaluation_mode_breaks_ties_by_lowest_index(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.5, seed=99)
        state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state, 3] = 1.0
        agent.q_table[state, 5] = 1.0
        agent.q_table[state, 7] = 1.0
        moves = [3, 5, 7]
        results = [agent.select_action(moves, training=False, state=state) for _ in range(10)]
        assert all((r == 3 for r in results))

    def test_training_explores_randomly_with_epsilon_1(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=1.0, seed=10)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state, 0] = 10.0
        agent.q_table[state, 1] = 10.0
        agent.q_table[state, 2] = 10.0
        agent.q_table[state, 3] = 10.0
        agent.q_table[state, 4] = 10.0
        agent.q_table[state, 5] = 10.0
        agent.q_table[state, 6] = 10.0
        agent.q_table[state, 7] = 10.0
        agent.q_table[state, 8] = 10.0
        moves = list(range(9))
        seen = set()
        for _ in range(200):
            action = agent.select_action(moves, training=True, state=state)
            seen.add(action)
        assert len(seen) > 1

    def test_training_uses_greedy_mostly(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.01, seed=5)
        state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state, 0] = 10.0
        agent.q_table[state, 1] = 1.0
        agent.q_table[state, 2] = 1.0
        moves = [0, 1, 2]
        results = [agent.select_action(moves, training=True, state=state) for _ in range(1000)]
        count0 = results.count(0)
        assert count0 >= 950
        count1 = results.count(1)
        count2 = results.count(2)
        assert count1 + count2 >= 5

    def test_unvisited_actions_treated_as_zero(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, seed=3)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state, 2] = -5.0
        moves = [2, 5, 8]
        action = agent.select_action(moves, training=False, state=state)
        assert action == 5

    def test_selects_negative_q_value_when_best(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=0.1, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state, 1] = -5.0
        agent.q_table[state, 3] = -1.0
        agent.update(state, 1, -1.0, next_state, done=True)
        assert abs(agent.q_table[state, 1] - -3.0) < 1e-09
        assert agent.q_table[state, 3] == -1.0

    def test_epsilon_one_always_random(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=1.0, seed=77)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state, 4] = 999.0
        moves = [0, 1, 4]
        results = [agent.select_action(moves, training=True, state=state) for _ in range(1000)]
        count4 = results.count(4)
        count0 = results.count(0)
        count1 = results.count(1)
        assert count0 > 0
        assert count1 > 0
        assert count4 < 950

class TestUpdate:

    def test_returns_none(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.2, seed=0)
        result = agent.update(state=(0, 0, 0, 0, 0, 0, 0, 0, 0), action=0, reward=1.0, next_state=(1, 0, 0, 0, 0, 0, 0, 0, 0), done=True)
        assert result is None

    def test_done_true_uses_bellman_without_gamma(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=0.1, seed=0)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state, 0] = 0.0
        agent.update(state, 0, 1.0, next_state, done=True)
        expected = 0.5 * (1.0 - 0.0)
        assert abs(agent.q_table[state, 0] - expected) < 1e-09

    def test_done_false_uses_full_bellman(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1, seed=0)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state, 0] = 0.0
        agent.q_table[next_state, 0] = 2.0
        agent.q_table[next_state, 1] = 5.0
        agent.q_table[next_state, 2] = 3.0
        agent.update(state, 0, 1.0, next_state, done=False)
        expected = 0.1 * (1.0 + 0.9 * 5.0 - 0.0)
        assert abs(agent.q_table[state, 0] - expected) < 1e-09

    def test_update_modifies_q_table_in_place(self):
        agent = QLearningAgent(alpha=0.2, gamma=0.8, epsilon=0.1, seed=0)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        assert len(agent.q_table) == 0
        agent.update(state, 4, 1.0, next_state, done=True)
        assert len(agent.q_table) > 0
        assert (state, 4) in agent.q_table

    def test_missing_q_values_treated_as_zero_done_true(self):
        agent = QLearningAgent(alpha=1.0, gamma=0.9, epsilon=0.1, seed=0)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 2, -1.0, next_state, done=True)
        assert abs(agent.q_table[state, 2] - -1.0) < 1e-09

    def test_missing_next_state_values_treated_as_zero_done_false(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=0.1, seed=0)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state, 0] = 0.0
        agent.update(state, 0, 1.0, next_state, done=False)
        expected = 0.5 * (1.0 + 0.9 * 0.0 - 0.0)
        assert abs(agent.q_table[state, 0] - expected) < 1e-09

    def test_repeated_updates_converge(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.0, epsilon=0.1, seed=0)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        for _ in range(50):
            agent.update(state, 3, 1.0, next_state, done=True)
        assert abs(agent.q_table[state, 3] - 1.0) < 1e-09

    def test_done_false_with_zero_gamma_matches_done_true(self):
        agent_g0 = QLearningAgent(alpha=0.3, gamma=0.0, epsilon=0.1, seed=0)
        agent_dt = QLearningAgent(alpha=0.3, gamma=0.9, epsilon=0.1, seed=0)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent_g0.q_table[state, 5] = 2.0
        agent_g0.q_table[next_state, 0] = 100.0
        agent_g0.update(state, 5, 1.0, next_state, done=False)
        agent_dt.q_table[state, 5] = 2.0
        agent_dt.q_table[next_state, 0] = 100.0
        agent_dt.update(state, 5, 1.0, next_state, done=True)
        assert abs(agent_g0.q_table[state, 5] - agent_dt.q_table[state, 5]) < 1e-09
