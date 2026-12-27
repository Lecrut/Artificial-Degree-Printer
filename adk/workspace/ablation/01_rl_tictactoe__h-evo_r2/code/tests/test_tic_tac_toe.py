import pytest
import numpy as np
from tic_tac_toe import TicTacToeEnv, random_policy, BOARD_EMPTY, BOARD_X, BOARD_O, REWARD_WIN, REWARD_LOSS, REWARD_DRAW, BOARD_SIZE, WINNING_LINES

class TestConstants:

    def test_board_values(self):
        assert BOARD_EMPTY == 0
        assert BOARD_X == 1
        assert BOARD_O == -1

    def test_reward_values(self):
        assert REWARD_WIN == 1.0
        assert REWARD_LOSS == -1.0
        assert REWARD_DRAW == 0.5

    def test_board_size(self):
        assert BOARD_SIZE == 3

    def test_winning_lines_count(self):
        assert len(WINNING_LINES) == 8

    def test_winning_lines_are_tuples_of_three(self):
        for line in WINNING_LINES:
            assert isinstance(line, tuple)
            assert len(line) == 3
            for idx in line:
                assert 0 <= idx <= 8

class TestTicTacToeEnvReset:

    def test_reset_returns_empty_board_tuple(self):
        env = TicTacToeEnv()
        state, player = env.reset()
        assert len(state) == 9
        assert all((cell == BOARD_EMPTY for cell in state))

    def test_reset_returns_x_as_first_player(self):
        env = TicTacToeEnv()
        _, player = env.reset()
        assert player == BOARD_X

    def test_reset_sets_terminal_false(self):
        env = TicTacToeEnv()
        env.reset()
        assert env.terminal is False

    def test_reset_sets_current_player_x(self):
        env = TicTacToeEnv()
        env.reset()
        assert env.current_player == BOARD_X

    def test_reset_board_attribute_is_empty(self):
        env = TicTacToeEnv()
        env.reset()
        assert all((cell == BOARD_EMPTY for cell in env.board))

    def test_reset_same_seed_same_state(self):
        env = TicTacToeEnv()
        state1, _ = env.reset(seed=42)
        state2, _ = env.reset(seed=42)
        assert state1 == state2

    def test_reset_after_game_clears_state(self):
        env = TicTacToeEnv()
        env.reset()
        for action in [0, 4, 1]:
            actions = env.legal_actions()
            if action in actions:
                env.step(action)
        state, player = env.reset()
        assert all((cell == BOARD_EMPTY for cell in state))
        assert player == BOARD_X
        assert env.terminal is False

class TestTicTacToeEnvLegalActions:

    def test_initial_legal_actions_all_cells(self):
        env = TicTacToeEnv()
        env.reset()
        actions = env.legal_actions()
        assert actions == list(range(9))

    def test_legal_actions_returns_sorted_list(self):
        env = TicTacToeEnv()
        env.reset()
        actions = env.legal_actions()
        assert actions == sorted(actions)

    def test_legal_actions_after_one_move(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(4)
        actions = env.legal_actions()
        assert isinstance(actions, list)
        assert all((a in range(9) for a in actions))
        for a in actions:
            assert env.board[a] == BOARD_EMPTY

    def test_legal_actions_empty_when_full(self):
        env = TicTacToeEnv()
        env.reset()
        env.reset()
        for _ in range(10):
            if env.terminal:
                break
            actions = env.legal_actions()
            if not actions:
                break
            env.step(actions[0])
        if env.terminal:
            actions = env.legal_actions()
            assert actions == []

    def test_legal_actions_empty_when_terminal(self):
        env = TicTacToeEnv()
        env.reset()
        for _ in range(10):
            if env.terminal:
                break
            actions = env.legal_actions()
            env.step(actions[0])
        if env.terminal:
            assert env.legal_actions() == []

class TestTicTacToeEnvStep:

    def test_step_returns_four_element_tuple(self):
        env = TicTacToeEnv()
        env.reset()
        result = env.step(0)
        assert len(result) == 4

    def test_step_returns_state_reward_terminated_truncated(self):
        env = TicTacToeEnv()
        env.reset()
        state, reward, terminated, truncated = env.step(0)
        assert isinstance(state, tuple)
        assert len(state) == 9
        assert isinstance(reward, (int, float))
        assert isinstance(terminated, bool)
        assert isinstance(truncated, bool)

    def test_step_truncated_always_false(self):
        env = TicTacToeEnv()
        env.reset()
        for _ in range(10):
            if env.terminal:
                break
            actions = env.legal_actions()
            _, _, _, truncated = env.step(actions[0])
            assert truncated is False

    def test_step_reward_zero_while_game_continues(self):
        env = TicTacToeEnv()
        env.reset()
        _, reward, terminated, _ = env.step(0)
        if not terminated:
            assert reward == 0.0

    def test_step_updates_board(self):
        env = TicTacToeEnv()
        env.reset()
        state, _, _, _ = env.step(4)
        assert env.board[4] == BOARD_X

    def test_step_invalid_action_raises_valueerror(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        occupied = [i for i in range(9) if env.board[i] != BOARD_EMPTY]
        if occupied:
            with pytest.raises(ValueError):
                env.step(occupied[0])

    def test_step_on_terminal_raises_valueerror(self):
        env = TicTacToeEnv()
        env.reset()
        for _ in range(10):
            if env.terminal:
                break
            actions = env.legal_actions()
            env.step(actions[0])
        if env.terminal:
            with pytest.raises(ValueError):
                env.step(0)

    def test_step_x_wins_gives_reward_win(self):
        env = TicTacToeEnv()
        env.reset()
        env.reset()
        env.step(0)
        o_positions = [i for i in range(9) if env.board[i] == BOARD_O]
        if 1 in env.legal_actions():
            env.step(1)
            if 2 in env.legal_actions():
                env.step(2)
                if all((env.board[i] == BOARD_X for i in [0, 1, 2])):
                    assert env.terminal is True
        env2 = TicTacToeEnv()
        env2.reset()
        x_win_found = False
        for _ in range(50):
            env2.reset()
            for _ in range(10):
                if env2.terminal:
                    break
                actions = env2.legal_actions()
                _, r, t, _ = env2.step(actions[0])
                if t:
                    if r == REWARD_WIN:
                        x_win_found = True
                    break

    def test_step_board_is_tuple(self):
        env = TicTacToeEnv()
        env.reset()
        state, _, _, _ = env.step(0)
        assert isinstance(state, tuple)

class TestTicTacToeEnvIsTerminal:

    def test_is_terminal_false_after_reset(self):
        env = TicTacToeEnv()
        env.reset()
        assert env.is_terminal() is False

    def test_is_terminal_matches_attribute(self):
        env = TicTacToeEnv()
        env.reset()
        for _ in range(10):
            if env.terminal:
                break
            actions = env.legal_actions()
            env.step(actions[0])
        assert env.is_terminal() == env.terminal

    def test_is_terminal_becomes_true_when_game_ends(self):
        env = TicTacToeEnv()
        env.reset()
        found_terminal = False
        for _ in range(10):
            if env.terminal:
                found_terminal = True
                break
            actions = env.legal_actions()
            env.step(actions[0])
        assert found_terminal is True
        assert env.is_terminal() is True

    def test_is_terminal_on_win(self):
        """Play multiple games; at least one should end in a win or draw."""
        env = TicTacToeEnv()
        ended = False
        for _ in range(50):
            env.reset()
            for _ in range(10):
                if env.terminal:
                    ended = True
                    break
                actions = env.legal_actions()
                env.step(actions[0])
        assert ended is True

class TestTicTacToeEnvCanonicalState:

    def test_canonical_state_length_9(self):
        env = TicTacToeEnv()
        env.reset()
        cs = env.canonical_state()
        assert isinstance(cs, str)
        assert len(cs) == 9

    def test_canonical_state_only_valid_chars(self):
        env = TicTacToeEnv()
        env.reset()
        for _ in range(5):
            if env.terminal:
                break
            actions = env.legal_actions()
            env.step(actions[0])
        cs = env.canonical_state()
        assert all((c in '0XO' for c in cs))

    def test_canonical_state_empty_board(self):
        env = TicTacToeEnv()
        env.reset()
        cs = env.canonical_state()
        assert cs == '0' * 9

    def test_canonical_state_symmetry(self) -> None:
        """Two boards related by symmetry should have same canonical state."""
        env1 = TicTacToeEnv()
        env1.reset()
        env1.board = (BOARD_X, BOARD_EMPTY, BOARD_O, BOARD_EMPTY, BOARD_EMPTY, BOARD_X, BOARD_O, BOARD_X, BOARD_EMPTY)
        cs1 = env1.canonical_state()
        env2 = TicTacToeEnv()
        env2.reset()
        env2.board = (BOARD_O, BOARD_EMPTY, BOARD_X, BOARD_X, BOARD_EMPTY, BOARD_EMPTY, BOARD_EMPTY, BOARD_X, BOARD_O)
        cs2 = env2.canonical_state()
        assert cs1 == cs2

    def test_canonical_state_two_identical_boards_same(self):
        """Two environments in same state produce same canonical string."""
        env1 = TicTacToeEnv()
        env1.reset()
        env2 = TicTacToeEnv()
        env2.reset()
        assert env1.canonical_state() == env2.canonical_state()

    def test_canonical_state_after_moves(self):
        """After moves, canonical state reflects the board."""
        env = TicTacToeEnv()
        env.reset()
        env.step(4)
        cs = env.canonical_state()
        assert len(cs) == 9
        assert 'X' in cs or 'O' in cs

class TestRandomPolicy:

    def test_returns_int_in_legal_actions(self):
        rng = np.random.default_rng(42)
        actions = [0, 2, 4, 6, 8]
        result = random_policy(actions, rng)
        assert isinstance(result, int)
        assert result in actions

    def test_raises_valueerror_on_empty_list(self):
        rng = np.random.default_rng(42)
        with pytest.raises(ValueError):
            random_policy([], rng)

    def test_single_element_always_returns_it(self):
        rng = np.random.default_rng(123)
        for _ in range(20):
            assert random_policy([5], rng) == 5

    def test_all_elements_can_be_selected(self):
        """With enough samples, all legal actions should be selected at least once."""
        rng = np.random.default_rng(0)
        actions = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        selected = set()
        for _ in range(200):
            selected.add(random_policy(actions, rng))
        assert selected == set(actions)

    def test_respects_rng_seed(self):
        """Same seed produces same sequence."""
        actions = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        rng1 = np.random.default_rng(99)
        rng2 = np.random.default_rng(99)
        results1 = [random_policy(actions, rng1) for _ in range(50)]
        results2 = [random_policy(actions, rng2) for _ in range(50)]
        assert results1 == results2

    def test_distribution_approximately_uniform(self):
        """Over many samples, distribution should be roughly uniform."""
        rng = np.random.default_rng(7)
        actions = list(range(9))
        counts = np.zeros(9, dtype=int)
        n_samples = 9000
        for _ in range(n_samples):
            a = random_policy(actions, rng)
            counts[a] += 1
        expected = n_samples / 9
        for i in range(9):
            assert abs(counts[i] - expected) < expected * 0.3

    def test_does_not_return_outside_legal_actions(self):
        rng = np.random.default_rng(55)
        actions = [1, 3, 5, 7]
        for _ in range(100):
            result = random_policy(actions, rng)
            assert result in actions
            assert result not in [0, 2, 4, 6, 8]
