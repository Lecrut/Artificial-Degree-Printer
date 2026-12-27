import pytest
import random
from baseline_player import BaselinePlayer, BOARD_SIZE, PLAYER_X, PLAYER_O
from parameters import EPSILON_START, EPSILON_END


class TestConstants:
    def test_board_size(self):
        assert BOARD_SIZE == 3

    def test_player_x(self):
        assert PLAYER_X == 'X'
        assert isinstance(PLAYER_X, str)

    def test_player_o(self):
        assert PLAYER_O == 'O'
        assert isinstance(PLAYER_O, str)


class TestInit:
    def test_attributes_stored(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2, epsilon_strategy='fixed')
        assert bp.alpha == 0.5
        assert bp.gamma == 0.7
        assert bp.epsilon == 0.2
        assert bp.epsilon_strategy == 'fixed'

    def test_default_epsilon_strategy(self):
        bp = BaselinePlayer(alpha=0.1, gamma=0.9, epsilon=0.3)
        assert bp.epsilon_strategy == 'fixed'

    def test_has_required_attributes(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        assert hasattr(bp, 'epsilon_start')
        assert hasattr(bp, 'epsilon_end')
        assert hasattr(bp, 'initial_epsilon')
        assert hasattr(bp, 'training')

    def test_training_starts_false(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        assert bp.training is False

    def test_initial_epsilon_matches_constructor(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.3)
        assert bp.initial_epsilon == 0.3


class TestReset:
    def test_reset_clears_q_tables(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('X', '.', '.', '.', 'O', '.', '.', '.', '.')
        bp.update(state, 0, 1.0, ('X', '.', '.', '.', 'O', '.', '.', '.', '.'), True, 'X')
        q_x = bp.get_q_table('X')
        assert len(q_x) > 0
        bp.reset()
        assert len(bp.get_q_table('X')) == 0
        assert len(bp.get_q_table('O')) == 0

    def test_reset_preserves_hyperparams(self):
        bp = BaselinePlayer(alpha=0.3, gamma=0.8, epsilon=0.15, epsilon_strategy='fixed')
        bp.reset()
        assert bp.alpha == 0.3
        assert bp.gamma == 0.8
        assert bp.epsilon_strategy == 'fixed'


class TestGetQTable:
    def test_empty_initially(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        assert bp.get_q_table('X') == {}
        assert bp.get_q_table('O') == {}

    def test_raises_for_invalid_player(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        with pytest.raises(ValueError):
            bp.get_q_table('Z')

    def test_returns_same_object(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        table = bp.get_q_table('X')
        table['dummy_state'] = {0: 1.0}
        assert bp.get_q_table('X')['dummy_state'] == {0: 1.0}


class TestUpdate:
    def test_terminal_win_update(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('X', 'X', 'X', '.', 'O', 'O', '.', '.', '.')
        next_state = ('X', 'X', 'X', '.', 'O', 'O', 'O', '.', '.')
        bp.update(state, 6, 1.0, next_state, True, 'X')
        q_table = bp.get_q_table('X')
        assert state in q_table
        assert q_table[state][6] == pytest.approx(0.5)

    def test_non_terminal_update_uses_bellman(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        next_state = ('O', '.', '.', '.', '.', '.', '.', '.', '.')
        bp.update(next_state, 0, 0.0, next_state, False, 'X')
        bp.update(state, 4, 0.0, next_state, False, 'X')
        q_table = bp.get_q_table('X')
        max_next = max(q_table[next_state].values())
        expected = 0.5 * (0.0 + 0.7 * max_next - 0.0)
        assert q_table[state][4] == pytest.approx(expected)

    def test_update_player_o(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('X', '.', '.', 'O', '.', '.', '.', '.', '.')
        next_state = ('X', '.', '.', 'O', '.', '.', '.', '.', 'O')
        bp.update(state, 8, -1.0, next_state, True, 'O')
        q_o = bp.get_q_table('O')
        assert state in q_o
        assert q_o[state][8] == pytest.approx(-0.5)
        assert bp.get_q_table('X') == {}

    def test_invalid_player_raises(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        with pytest.raises(ValueError):
            bp.update(('.',) * 9, 0, 1.0, (('.',) * 9), True, 'Z')

    def test_lazy_initialization(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('X', 'X', 'X', '.', 'O', 'O', '.', '.', '.')
        bp.update(state, 6, 1.0, state, True, 'X')
        assert state in bp.get_q_table('X')

    def test_multiple_updates_same_state(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        bp.update(state, 0, 1.0, state, True, 'X')
        bp.update(state, 1, -1.0, state, True, 'X')
        q_table = bp.get_q_table('X')
        assert q_table[state][0] == pytest.approx(0.5)
        assert q_table[state][1] == pytest.approx(-0.5)

    def test_repeated_update_converges(self):
        """After repeated terminal updates with same reward, Q-value converges to the reward."""
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        for _ in range(20):
            bp.update(state, 0, 1.0, state, True, 'X')
        assert bp.get_q_table('X')[state][0] == pytest.approx(1.0, abs=1e-6)

    def test_gamma_zero_ignores_future(self):
        """With gamma=0 the update reduces to Q += alpha * reward, ignoring future."""
        bp = BaselinePlayer(alpha=0.5, gamma=0.0, epsilon=0.2)
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        next_state = ('O', '.', '.', '.', '.', '.', '.', '.', '.')
        bp.update(next_state, 0, 1.0, next_state, True, 'X')
        bp.update(state, 4, 0.5, next_state, False, 'X')
        q_table = bp.get_q_table('X')
        # Q = 0 + 0.5 * (0.5 + 0.0 * max_next - 0) = 0.25
        assert q_table[state][4] == pytest.approx(0.25)

    def test_alpha_one_sets_q_to_target(self):
        """With alpha=1.0 the Q-value is set directly to the target."""
        bp = BaselinePlayer(alpha=1.0, gamma=0.7, epsilon=0.2)
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        bp.update(state, 3, 1.0, state, True, 'X')
        assert bp.get_q_table('X')[state][3] == pytest.approx(1.0)

    def test_non_terminal_uses_max_of_all_next_actions(self):
        """The Bellman update uses the maximum Q-value across all actions in next_state."""
        bp = BaselinePlayer(alpha=0.5, gamma=0.9, epsilon=0.2)
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        next_state = ('O', '.', '.', '.', '.', '.', '.', '.', '.')
        # Set multiple actions in next_state with different values
        bp.update(next_state, 0, 0.5, next_state, True, 'X')
        bp.update(next_state, 1, 2.0, next_state, True, 'X')
        bp.update(next_state, 2, -1.0, next_state, True, 'X')
        bp.update(state, 4, 0.0, next_state, False, 'X')
        q_table = bp.get_q_table('X')
        max_next = 2.0  # highest value set for next_state
        expected = 0.5 * (0.0 + 0.9 * max_next - 0.0)
        assert q_table[state][4] == pytest.approx(expected)


class TestSelectAction:
    def test_returns_valid_action(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        action = bp.select_action(state, legal, False)
        assert action in legal

    def test_greedy_selects_highest_q(self):
        """In greedy mode the action with highest Q-value is selected."""
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        legal = [0, 1, 2]
        bp.update(state, 0, 1.0, state, True, 'X')
        bp.update(state, 1, -1.0, state, True, 'X')
        bp.update(state, 2, 0.5, state, True, 'X')
        selected = bp.select_action(state, legal, False)
        assert selected == 0

    def test_evaluation_ignores_epsilon(self):
        """During evaluation (training=False) selection is purely greedy regardless of epsilon."""
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.99, epsilon_strategy='fixed')
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        legal = [0, 1, 2]
        bp.update(state, 1, 1.0, state, True, 'X')
        for _ in range(20):
            selected = bp.select_action(state, legal, False)
            assert selected == 1

    def test_unseen_state_returns_legal_action(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('X', 'X', 'X', 'O', 'O', '.', '.', '.', '.')
        legal = [6, 7, 8]
        selected = bp.select_action(state, legal, False)
        assert selected in legal

    def test_training_mode_explores(self):
        """With epsilon=1.0 and training=True, random actions are selected."""
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=1.0, epsilon_strategy='fixed')
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        selected = set()
        for _ in range(200):
            selected.add(bp.select_action(state, legal, True))
        assert len(selected) > 1

    def test_training_mode_infers_player_role_x(self):
        """When equal X and O marks on board (0 each), it infers X's turn."""
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        bp.update(state, 4, 1.0, state, True, 'X')
        selected = bp.select_action(state, legal, False)
        assert selected == 4

    def test_training_mode_infers_player_role_o(self):
        """When one more X than O on board, it infers O's turn."""
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('X', '.', '.', '.', '.', '.', '.', '.', '.')
        legal = [1, 2, 3, 4, 5, 6, 7, 8]
        bp.update(state, 0, 1.0, state, True, 'O')
        selected = bp.select_action(state, legal, False)
        assert selected == 0

    def test_empty_legal_actions_returns_negative_one(self):
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('X', 'O', 'X', 'X', 'O', 'O', 'O', 'X', 'X')
        selected = bp.select_action(state, [], False)
        assert selected == -1

    def test_dynamic_epsilon_starts_high(self):
        """With dynamic strategy and epsilon=EPSILON_START, early training explores broadly."""
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=EPSILON_START, epsilon_strategy='dynamic')
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        selected = set()
        for i in range(500):
            selected.add(bp.select_action(state, legal, True))
        assert len(selected) > 3

    def test_tie_break_lowest_index(self):
        """When all Q-values are 0 (unseen), lowest legal action index is selected."""
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        legal = [3, 5, 7]
        selected = bp.select_action(state, legal, False)
        assert selected == 3

    def test_training_mode_with_low_epsilon_mostly_greedy(self):
        """With very low epsilon, training mode mostly selects greedy action."""
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.01, epsilon_strategy='fixed')
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        legal = [0, 1, 2]
        bp.update(state, 1, 1.0, state, True, 'X')
        bp.update(state, 0, -1.0, state, True, 'X')
        bp.update(state, 2, -1.0, state, True, 'X')
        # With epsilon=0.01, ~99% should be greedy (action 1)
        selections = [bp.select_action(state, legal, True) for _ in range(100)]
        greedy_count = selections.count(1)
        assert greedy_count >= 90

    def test_evaluation_returns_int(self):
        """select_action always returns an integer."""
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        action = bp.select_action(state, legal, False)
        assert isinstance(action, int)

    def test_select_action_does_not_modify_q_table(self):
        """select_action does not alter the Q-table."""
        bp = BaselinePlayer(alpha=0.5, gamma=0.7, epsilon=0.2)
        state = ('.', '.', '.', '.', '.', '.', '.', '.', '.')
        legal = [0, 1, 2]
        bp.update(state, 1, 1.0, state, True, 'X')
        q_before = dict(bp.get_q_table('X')[state])
        bp.select_action(state, legal, False)
        q_after = dict(bp.get_q_table('X')[state])
        assert q_before == q_after
