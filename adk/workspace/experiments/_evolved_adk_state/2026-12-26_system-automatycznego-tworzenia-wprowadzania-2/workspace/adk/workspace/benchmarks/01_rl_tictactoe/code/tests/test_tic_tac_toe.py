import pytest
import numpy as np
from tic_tac_toe import TicTacToeEnv, RandomOpponent, BOARD_SIZE, N_CELLS, EMPTY, AGENT_MARK, OPPONENT_MARK, N_ACTIONS

class TestConstants:
    """Tests for module-level constants."""

    def test_board_size(self):
        assert BOARD_SIZE == 3

    def test_n_cells(self):
        assert N_CELLS == 9

    def test_n_cells_equals_board_size_squared(self):
        assert N_CELLS == BOARD_SIZE ** 2

    def test_empty_value(self):
        assert EMPTY == 0

    def test_agent_mark_value(self):
        assert AGENT_MARK == 1

    def test_opponent_mark_value(self):
        assert OPPONENT_MARK == -1

    def test_n_actions(self):
        assert N_ACTIONS == 9

    def test_agent_and_opponent_marks_differ(self):
        assert AGENT_MARK != OPPONENT_MARK

class TestTicTacToeEnv:
    """Tests for TicTacToeEnv class."""

    def test_class_attributes(self):
        env = TicTacToeEnv()
        assert env.n_actions == N_ACTIONS
        assert env.agent_mark == AGENT_MARK
        assert env.opponent_mark == OPPONENT_MARK

    def test_reset_returns_tuple_of_observation_and_info(self):
        env = TicTacToeEnv()
        result = env.reset()
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_reset_observation_shape_and_values(self):
        env = TicTacToeEnv()
        observation, info = env.reset(seed=42)
        assert isinstance(observation, tuple)
        assert len(observation) == N_CELLS
        assert all((cell in (EMPTY, AGENT_MARK, OPPONENT_MARK) for cell in observation))

    def test_reset_info_has_terminal_false(self):
        env = TicTacToeEnv()
        _, info = env.reset(seed=42)
        assert isinstance(info, dict)
        assert info['terminal'] is False

    def test_reset_with_seed_is_deterministic(self):
        env1 = TicTacToeEnv()
        env2 = TicTacToeEnv()
        obs1, _ = env1.reset(seed=123)
        obs2, _ = env2.reset(seed=123)
        assert obs1 == obs2

    def test_reset_with_none_seed_does_not_raise(self):
        env = TicTacToeEnv()
        observation, info = env.reset()
        assert isinstance(observation, tuple)
        assert len(observation) == N_CELLS

    def test_step_returns_five_tuple(self):
        env = TicTacToeEnv()
        env.reset(seed=42)
        observation, _ = env.reset(seed=42)
        valid = env.get_valid_actions(observation)
        action = valid[0]
        result = env.step(action)
        assert isinstance(result, tuple)
        assert len(result) == 5

    def test_step_returns_observation_reward_terminated_truncated_info(self):
        env = TicTacToeEnv()
        env.reset(seed=42)
        observation, _ = env.reset(seed=42)
        valid = env.get_valid_actions(observation)
        action = valid[0]
        obs, reward, terminated, truncated, info = env.step(action)
        assert isinstance(obs, tuple)
        assert len(obs) == N_CELLS
        assert isinstance(reward, float)
        assert isinstance(terminated, bool)
        assert isinstance(truncated, bool)
        assert isinstance(info, dict)

    def test_truncated_always_false(self):
        env = TicTacToeEnv()
        env.reset(seed=42)
        observation, _ = env.reset(seed=42)
        valid = env.get_valid_actions(observation)
        obs, reward, terminated, truncated, info = env.step(valid[0])
        assert truncated is False

    def test_step_on_terminal_raises_runtime_error(self):
        env = TicTacToeEnv()
        env.reset(seed=42)
        observation, _ = env.reset(seed=42)
        done = False
        for _ in range(20):
            valid = env.get_valid_actions(observation)
            if not valid:
                break
            action = valid[0]
            observation, reward, terminated, trunc, info = env.step(action)
            if terminated:
                done = True
                break
        assert done, 'Game should have reached a terminal state'
        with pytest.raises(RuntimeError):
            env.step(0)

    def test_step_reward_positive_on_agent_win(self):
        """Test that agent can get +1 reward. We play multiple seeds to find a win."""
        found_win = False
        for seed in range(100):
            env = TicTacToeEnv()
            observation, _ = env.reset(seed=seed)
            for _ in range(10):
                valid = env.get_valid_actions(observation)
                if not valid:
                    break
                action = valid[0]
                observation, reward, terminated, trunc, info = env.step(action)
                if reward == 1.0:
                    found_win = True
                    break
                if terminated:
                    break
            if found_win:
                break
        assert found_win, 'Agent should be able to win with some seed/strategy'

    def test_step_reward_values_in_range(self):
        env = TicTacToeEnv()
        env.reset(seed=42)
        observation, _ = env.reset(seed=42)
        valid = env.get_valid_actions(observation)
        obs, reward, terminated, trunc, info = env.step(valid[0])
        assert reward in (-1.0, 0.0, 1.0)

    def test_get_valid_actions_empty_board(self):
        env = TicTacToeEnv()
        empty_board = (EMPTY,) * N_CELLS
        valid = env.get_valid_actions(empty_board)
        assert valid == list(range(N_CELLS))
        assert len(valid) == 9

    def test_get_valid_actions_some_filled(self):
        env = TicTacToeEnv()
        board = (AGENT_MARK, OPPONENT_MARK, EMPTY, EMPTY, AGENT_MARK, OPPONENT_MARK, EMPTY, EMPTY, EMPTY)
        valid = env.get_valid_actions(board)
        assert valid == [2, 3, 6, 7, 8]

    def test_get_valid_actions_full_board(self):
        env = TicTacToeEnv()
        full_board = (AGENT_MARK, OPPONENT_MARK, AGENT_MARK, OPPONENT_MARK, AGENT_MARK, OPPONENT_MARK, AGENT_MARK, OPPONENT_MARK, AGENT_MARK)
        valid = env.get_valid_actions(full_board)
        assert valid == []

    def test_get_valid_actions_returns_sorted_list(self):
        env = TicTacToeEnv()
        board = (OPPONENT_MARK, EMPTY, AGENT_MARK, EMPTY, EMPTY, EMPTY, AGENT_MARK, EMPTY, EMPTY)
        valid = env.get_valid_actions(board)
        assert valid == sorted(valid)
        assert isinstance(valid, list)

    def test_get_valid_actions_all_ints(self):
        env = TicTacToeEnv()
        board = (EMPTY,) * N_CELLS
        valid = env.get_valid_actions(board)
        assert all((isinstance(v, int) for v in valid))

    def test_render_returns_string(self):
        env = TicTacToeEnv()
        env.reset(seed=42)
        result = env.render()
        assert isinstance(result, str)

    def test_render_shows_board_structure(self):
        env = TicTacToeEnv()
        env.reset(seed=42)
        rendered = env.render()
        lines = rendered.strip().split('\n')
        assert len(lines) == 3

    def test_render_uses_correct_symbols(self):
        env = TicTacToeEnv()
        env.reset(seed=42)
        rendered = env.render()
        assert '.' in rendered

    def test_render_does_not_modify_state(self):
        env = TicTacToeEnv()
        env.reset(seed=42)
        obs1, _ = env.reset(seed=42)
        env.render()
        obs2, _ = env.reset(seed=42)
        assert obs1 == obs2

    def test_step_agent_marks_board_correctly(self):
        """After a step, the agent's mark should appear on the board."""
        env = TicTacToeEnv()
        env.reset(seed=42)
        observation, _ = env.reset(seed=42)
        valid = env.get_valid_actions(observation)
        action = valid[0]
        new_obs, reward, terminated, truncated, info = env.step(action)
        assert AGENT_MARK in new_obs

    def test_step_opponent_also_moves(self):
        """After a step, opponent's mark should also appear (unless game ended)."""
        env = TicTacToeEnv()
        env.reset(seed=42)
        observation, _ = env.reset(seed=42)
        valid = env.get_valid_actions(observation)
        action = valid[0]
        new_obs, reward, terminated, truncated, info = env.step(action)
        if not terminated:
            assert OPPONENT_MARK in new_obs

    def test_opponent_moves_first_deterministic_sequence(self):
        """Two resets with same seed produce same game sequence."""
        env1 = TicTacToeEnv()
        env2 = TicTacToeEnv()
        obs1, _ = env1.reset(seed=999)
        obs2, _ = env2.reset(seed=999)
        valid1 = env1.get_valid_actions(obs1)
        valid2 = env2.get_valid_actions(obs2)
        assert obs1 == obs2
        assert valid1 == valid2
        action = valid1[0]
        new_obs1, r1, t1, tr1, i1 = env1.step(action)
        new_obs2, r2, t2, tr2, i2 = env2.step(action)
        assert new_obs1 == new_obs2
        assert r1 == r2

    def test_step_with_invalid_action_raises(self):
        """Step with action out of range should raise an error."""
        env = TicTacToeEnv()
        env.reset(seed=42)
        with pytest.raises((ValueError, IndexError, RuntimeError)):
            env.step(9)

    def test_game_terminates_on_draw(self):
        """A game should be able to end in a draw (terminated=True, reward=0)."""
        found_draw = False
        for seed in range(200):
            env = TicTacToeEnv()
            observation, _ = env.reset(seed=seed)
            for _ in range(10):
                valid = env.get_valid_actions(observation)
                if not valid:
                    break
                action = valid[len(valid) // 2]
                observation, reward, terminated, trunc, info = env.step(action)
                if terminated:
                    if reward == 0.0:
                        found_draw = True
                    break
            if found_draw:
                break
        assert found_draw, 'Should be able to find a draw game'

class TestRandomOpponent:
    """Tests for RandomOpponent class."""

    def test_get_action_returns_int(self):
        opponent = RandomOpponent()
        board = (EMPTY,) * N_CELLS
        action = opponent.get_action(board)
        assert isinstance(action, int)

    def test_get_action_returns_valid_cell_index(self):
        opponent = RandomOpponent()
        board = (EMPTY,) * N_CELLS
        for _ in range(50):
            action = opponent.get_action(board)
            assert 0 <= action < N_CELLS

    def test_get_action_selects_from_empty_cells_only(self):
        opponent = RandomOpponent()
        board = (AGENT_MARK, OPPONENT_MARK, AGENT_MARK, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        valid_indices = {3, 4, 5, 6, 7, 8}
        for _ in range(100):
            action = opponent.get_action(board)
            assert action in valid_indices

    def test_get_action_raises_on_full_board(self):
        opponent = RandomOpponent()
        full_board = (AGENT_MARK, OPPONENT_MARK, AGENT_MARK, OPPONENT_MARK, AGENT_MARK, OPPONENT_MARK, AGENT_MARK, OPPONENT_MARK, AGENT_MARK)
        with pytest.raises(RuntimeError):
            opponent.get_action(full_board)

    def test_get_action_single_empty_cell(self):
        opponent = RandomOpponent()
        board = (AGENT_MARK, OPPONENT_MARK, AGENT_MARK, OPPONENT_MARK, EMPTY, OPPONENT_MARK, AGENT_MARK, OPPONENT_MARK, AGENT_MARK)
        action = opponent.get_action(board)
        assert action == 4

    def test_get_action_varies_over_calls(self):
        """With multiple empty cells, the opponent should not always pick the same one."""
        opponent = RandomOpponent()
        board = (EMPTY,) * N_CELLS
        actions = set()
        for _ in range(50):
            actions.add(opponent.get_action(board))
        assert len(actions) > 1

    def test_get_action_deterministic_with_seed(self):
        """RandomOpponent is deterministic when random state is controlled."""
        np.random.seed(42)
        board = (EMPTY,) * N_CELLS
        action1 = RandomOpponent().get_action(board)
        np.random.seed(42)
        action2 = RandomOpponent().get_action(board)
        assert action1 == action2

    def test_get_action_all_empty_cells_covered(self):
        """Given enough samples, all empty cells should be chosen at least once."""
        opponent = RandomOpponent()
        board = (EMPTY, AGENT_MARK, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        valid_indices = {0, 2, 3, 4, 5, 6, 7, 8}
        actions_seen = set()
        for _ in range(200):
            actions_seen.add(opponent.get_action(board))
        assert actions_seen == valid_indices
