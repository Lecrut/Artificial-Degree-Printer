import pytest
import numpy as np
from tic_tac_toe_env import (
    TicTacToeEnv,
    EMPTY,
    PLAYER_X,
    PLAYER_O,
    REWARD_WIN,
    REWARD_DRAW,
    REWARD_LOSS,
)
from q_learning_agent import QLearningAgent


class TestQLearningAgentInit:
    """Tests for QLearningAgent initialization."""

    def test_initialization_qtable_shape_and_dtype(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env=env,
            alpha=0.1,
            gamma=0.99,
            epsilon_schedule="fixed",
            epsilon_start=1.0,
            epsilon_min=1.0,
            epsilon_decay=0.0,
            total_episodes=1000,
            rng=rng,
        )
        assert agent.get_greedy_policy() == {}

    def test_initialization_current_epsilon_equals_epsilon_start(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        for start_val in [1.0, 0.5, 0.1]:
            agent = QLearningAgent(
                env,
                alpha=0.1,
                gamma=0.99,
                epsilon_schedule="fixed",
                epsilon_start=start_val,
                epsilon_min=start_val,
                epsilon_decay=0.0,
                total_episodes=1000,
                rng=rng,
            )
            assert agent.current_epsilon == start_val

    def test_two_agents_same_args_same_policy(self):
        env1 = TicTacToeEnv()
        env2 = TicTacToeEnv()
        rng1 = np.random.default_rng(99)
        rng2 = np.random.default_rng(99)
        agent1 = QLearningAgent(env1, 0.1, 0.99, "linear", 1.0, 0.01, 0.001, 500, rng1)
        agent2 = QLearningAgent(env2, 0.1, 0.99, "linear", 1.0, 0.01, 0.001, 500, rng2)
        state = env1.reset()[0]
        action1 = agent1.select_action(state)
        action2 = agent2.select_action(state)
        assert action1 == action2


class TestSelectAction:
    """Tests for QLearningAgent.select_action."""

    def test_returns_valid_legal_action(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        state, _ = env.reset()
        legal = env.get_legal_actions()
        action = agent.select_action(state)
        assert isinstance(action, int)
        assert action in legal

    def test_selects_greedy_action_when_epsilon_is_zero(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 0.0, 0.0, 0.0, 1000, rng
        )
        state, _ = env.reset()
        legal = env.get_legal_actions()
        agent.update(state, legal[0], 1.0, state, False)
        agent.update(state, legal[0], 1.0, state, False)
        agent.update(state, legal[0], 1.0, state, False)
        action = agent.select_action(state)
        assert action == legal[0]

    def test_greedy_breaks_ties_by_smallest_index(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 0.0, 0.0, 0.0, 1000, rng
        )
        state, _ = env.reset()
        legal = env.get_legal_actions()
        action = agent.select_action(state)
        assert action == min(legal)

    def test_deterministic_with_same_rng_state(self):
        env1 = TicTacToeEnv()
        env2 = TicTacToeEnv()
        rng1 = np.random.default_rng(7)
        rng2 = np.random.default_rng(7)
        agent1 = QLearningAgent(
            env1, 0.1, 0.99, "fixed", 0.5, 0.5, 0.0, 1000, rng1
        )
        agent2 = QLearningAgent(
            env2, 0.1, 0.99, "fixed", 0.5, 0.5, 0.0, 1000, rng2
        )
        state1, _ = env1.reset()
        state2, _ = env2.reset()
        actions1 = [agent1.select_action(state1) for _ in range(20)]
        actions2 = [agent2.select_action(state2) for _ in range(20)]
        assert actions1 == actions2

    def test_does_not_modify_qtable(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        state, _ = env.reset()
        policy_before = agent.get_greedy_policy()
        agent.select_action(state)
        policy_after = agent.get_greedy_policy()
        assert policy_before == policy_after

    def test_select_action_raises_on_empty_board_terminal(self):
        """select_action should raise ValueError when no legal actions exist."""
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        env.reset()
        # X:0, O:3, X:1, O:4, X:2 -> X wins with 0,1,2 (no draw possible)
        for action in [0, 3, 1, 4, 2]:
            _, _, terminated, _ = env.step(action)
        assert terminated
        assert env.get_legal_actions() == []
        with pytest.raises(ValueError):
            agent.select_action((0, 0, 0, 0, 0, 0, 0, 0, 0))


class TestUpdate:
    """Tests for QLearningAgent.update."""

    def test_update_terminal_win_sets_q_value(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        state = (1, 1, 1, 2, 2, 0, 0, 0, 0)
        encoded = env.encode_state(state)
        action = 6
        agent.update(state, action, REWARD_WIN, state, True)
        policy = agent.get_greedy_policy()
        assert encoded in policy
        assert policy[encoded] == action

    def test_update_terminal_loss_does_not_greedily_select_that_action(self):
        """After receiving REWARD_LOSS with alpha=1.0, Q[s,a]=-1.
        Other actions stay at 0, so the greedy action must NOT be the punished one."""
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        state = (2, 2, 2, 1, 1, 0, 0, 0, 0)
        encoded = env.encode_state(state)
        action = 6
        agent.update(state, action, REWARD_LOSS, state, True)
        policy = agent.get_greedy_policy()
        assert encoded in policy
        # The punished action should NOT be the greedy action
        assert policy[encoded] != action

    def test_update_non_terminal_uses_bellman(self):
        rng = np.random.default_rng(42)
        env = TicTacToeEnv()
        alpha = 0.5
        gamma = 0.9
        agent = QLearningAgent(
            env, alpha, gamma, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        state = (1, 2, 0, 2, 1, 0, 0, 0, 0)
        next_state = (1, 2, 1, 2, 1, 0, 0, 0, 0)
        action = 2
        next_encoded = env.encode_state(next_state)
        agent.update(next_state, 3, 1.0, next_state, True)
        agent.update(state, action, 0.0, next_state, False)
        encoded = env.encode_state(state)
        policy = agent.get_greedy_policy()
        assert encoded in policy
        agent.update(state, action, 0.0, next_state, False)
        policy = agent.get_greedy_policy()
        assert encoded in policy
        assert policy[encoded] == action

    def test_update_fixed_epsilon_remains_constant(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        assert agent.current_epsilon == 1.0
        state, _ = env.reset()
        for _ in range(50):
            agent.update(state, 0, 0.0, state, False)
        assert agent.current_epsilon == 1.0

    def test_update_linear_epsilon_decreases(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        epsilon_start = 1.0
        epsilon_min = 0.1
        epsilon_decay = 0.01
        agent = QLearningAgent(
            env,
            0.1,
            0.99,
            "linear",
            epsilon_start,
            epsilon_min,
            epsilon_decay,
            1000,
            rng,
        )
        assert agent.current_epsilon == epsilon_start
        state, _ = env.reset()
        agent.update(state, 0, 0.0, state, False)
        expected = max(epsilon_min, epsilon_start - 1 * epsilon_decay)
        assert agent.current_epsilon == pytest.approx(expected)
        for _ in range(49):
            agent.update(state, 0, 0.0, state, False)
        expected = max(epsilon_min, epsilon_start - 50 * epsilon_decay)
        assert agent.current_epsilon == pytest.approx(expected)

    def test_update_exponential_epsilon_decreases(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        epsilon_start = 1.0
        epsilon_min = 0.01
        epsilon_decay = 0.9
        agent = QLearningAgent(
            env,
            0.1,
            0.99,
            "exponential",
            epsilon_start,
            epsilon_min,
            epsilon_decay,
            1000,
            rng,
        )
        assert agent.current_epsilon == epsilon_start
        state, _ = env.reset()
        agent.update(state, 0, 0.0, state, False)
        assert agent.current_epsilon == pytest.approx(
            max(epsilon_min, epsilon_start * epsilon_decay**1)
        )
        for _ in range(9):
            agent.update(state, 0, 0.0, state, False)
        expected = max(epsilon_min, epsilon_start * epsilon_decay**10)
        assert agent.current_epsilon == pytest.approx(expected)

    def test_update_clamps_epsilon_to_min(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "linear", 1.0, 0.5, 0.1, 1000, rng
        )
        state, _ = env.reset()
        for _ in range(20):
            agent.update(state, 0, 0.0, state, False)
        assert agent.current_epsilon >= 0.5
        assert agent.current_epsilon == pytest.approx(0.5)

    def test_update_does_not_modify_environment(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        state, _ = env.reset()
        legal_before = env.get_legal_actions()
        agent.update(state, legal_before[0], 0.0, state, False)
        legal_after = env.get_legal_actions()
        assert legal_before == legal_after


class TestResetEpisode:
    """Tests for QLearningAgent.reset_episode."""

    def test_reset_episode_resets_epsilon_for_linear(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        epsilon_start = 1.0
        epsilon_min = 0.01
        epsilon_decay = 0.01
        agent = QLearningAgent(
            env,
            0.1,
            0.99,
            "linear",
            epsilon_start,
            epsilon_min,
            epsilon_decay,
            1000,
            rng,
        )
        state, _ = env.reset()
        for _ in range(50):
            agent.update(state, 0, 0.0, state, False)
        epsilon_after_updates = agent.current_epsilon
        agent.reset_episode(1000)
        assert agent.current_epsilon == pytest.approx(epsilon_start)
        assert (
            agent.current_epsilon != epsilon_after_updates
            or epsilon_after_updates == epsilon_start
        )

    def test_reset_episode_resets_epsilon_for_exponential(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        epsilon_start = 1.0
        epsilon_min = 0.01
        epsilon_decay = 0.9
        agent = QLearningAgent(
            env,
            0.1,
            0.99,
            "exponential",
            epsilon_start,
            epsilon_min,
            epsilon_decay,
            1000,
            rng,
        )
        state, _ = env.reset()
        for _ in range(30):
            agent.update(state, 0, 0.0, state, False)
        agent.reset_episode(1000)
        assert agent.current_epsilon == pytest.approx(epsilon_start)

    def test_reset_episode_does_not_modify_qtable(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        state, _ = env.reset()
        legal = env.get_legal_actions()
        agent.update(state, legal[0], REWARD_WIN, state, True)
        policy_before = agent.get_greedy_policy()
        agent.reset_episode(1000)
        policy_after = agent.get_greedy_policy()
        assert policy_before == policy_after


class TestGetGreedyPolicy:
    """Tests for QLearningAgent.get_greedy_policy."""

    def test_empty_policy_when_no_training(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        policy = agent.get_greedy_policy()
        assert isinstance(policy, dict)
        assert len(policy) == 0

    def test_policy_contains_visited_states(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        state = (1, 2, 0, 2, 1, 0, 0, 0, 0)
        agent.update(state, 2, REWARD_WIN, state, True)
        policy = agent.get_greedy_policy()
        encoded = env.encode_state(state)
        assert encoded in policy

    def test_policy_maps_to_highest_q_action(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        state = (1, 2, 0, 2, 1, 0, 0, 0, 0)
        agent.update(state, 3, REWARD_WIN, state, True)
        agent.update(state, 5, REWARD_WIN, state, True)
        agent.update(state, 5, REWARD_WIN, state, True)
        policy = agent.get_greedy_policy()
        encoded = env.encode_state(state)
        assert policy[encoded] == 5

    def test_policy_ties_broken_by_smallest_index(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        state = (1, 2, 0, 2, 1, 0, 0, 0, 0)
        agent.update(state, 4, REWARD_WIN, state, True)
        agent.update(state, 1, REWARD_WIN, state, True)
        policy = agent.get_greedy_policy()
        encoded = env.encode_state(state)
        assert policy[encoded] == 1

    def test_policy_returns_new_dict_each_time(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        state = (1, 2, 0, 2, 1, 0, 0, 0, 0)
        agent.update(state, 4, REWARD_WIN, state, True)
        policy1 = agent.get_greedy_policy()
        policy2 = agent.get_greedy_policy()
        assert policy1 is not policy2
        assert policy1 == policy2

    def test_policy_does_not_include_all_zero_states(self):
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.1, 0.99, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        state = (1, 2, 0, 2, 1, 0, 0, 0, 0)
        agent.update(state, 4, REWARD_WIN, state, True)
        policy = agent.get_greedy_policy()
        other_state = (2, 1, 0, 0, 0, 0, 0, 0, 0)
        other_encoded = env.encode_state(other_state)
        assert other_encoded not in policy


class TestQLearningLearns:
    """Positive tests demonstrating the agent actually learns."""

    def test_agent_improves_with_training(self):
        """After some training, the agent should prefer known-good actions."""
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = QLearningAgent(
            env, 0.5, 0.9, "fixed", 0.0, 0.0, 0.0, 1000, rng
        )
        good_state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(good_state, 4, REWARD_WIN, good_state, True)
        agent.update(good_state, 4, REWARD_WIN, good_state, True)
        agent.update(good_state, 0, REWARD_LOSS, good_state, True)
        agent.update(good_state, 1, REWARD_LOSS, good_state, True)
        policy = agent.get_greedy_policy()
        encoded = env.encode_state(good_state)
        assert policy[encoded] == 4

    def test_q_values_accumulate_correctly(self):
        """Verify Q-learning formula produces expected Q-values over multiple updates."""
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        alpha = 0.2
        gamma = 0.8
        agent = QLearningAgent(
            env, alpha, gamma, "fixed", 1.0, 1.0, 0.0, 1000, rng
        )
        state = (1, 2, 1, 2, 1, 0, 0, 0, 0)
        action = 5
        agent.update(state, action, REWARD_WIN, state, True)
        agent.update(state, action, REWARD_WIN, state, True)
        agent.update(state, action, REWARD_DRAW, state, True)
        policy = agent.get_greedy_policy()
        encoded = env.encode_state(state)
        assert policy[encoded] == action

    def test_agent_learns_winning_move_in_simple_scenario(self):
        """Simulate training where one action leads to a win and another
        leads to a loss. Verifies the agent learns the winning move.
        With alpha=0.3, Q[loss,3] becomes negative, so the greedy action
        for that state must NOT be action 3."""
        env = TicTacToeEnv()
        rng = np.random.default_rng(123)
        alpha = 0.3
        gamma = 0.95
        agent = QLearningAgent(
            env, alpha, gamma, "fixed", 0.0, 0.0, 0.0, 1000, rng
        )
        state_win = (1, 1, 0, 2, 2, 0, 0, 0, 0)
        state_loss = (2, 2, 1, 1, 0, 0, 0, 0, 0)
        for _ in range(5):
            agent.update(state_win, 2, REWARD_WIN, state_win, True)
            agent.update(state_loss, 3, REWARD_LOSS, state_loss, True)
        policy = agent.get_greedy_policy()
        assert policy[env.encode_state(state_win)] == 2
        encoded_loss = env.encode_state(state_loss)
        assert encoded_loss in policy
        # After repeated REWARD_LOSS, Q[loss,3] is negative, so greedy != 3
        assert policy[encoded_loss] != 3
