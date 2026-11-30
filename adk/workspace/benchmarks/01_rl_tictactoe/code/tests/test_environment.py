import pytest
from src.environment import TicTacToeEnvironment

class TestTicTacToeEnvironment:

    def test_init_attributes(self):
        env = TicTacToeEnvironment()
        assert isinstance(env.board, tuple)
        assert len(env.board) == 9
        assert all((b == 0 for b in env.board))
        assert env.current_player == 1
        assert env.done == False

    def test_reset_returns_initial_board(self):
        env = TicTacToeEnvironment()
        env.step(0)
        env.step(1)
        state = env.reset()
        assert isinstance(state, tuple)
        assert len(state) == 9
        assert all((s == 0 for s in state))
        assert env.current_player == 1
        assert env.done == False
        assert env.board == state

    def test_get_valid_actions_empty_board(self):
        env = TicTacToeEnvironment()
        actions = env.get_valid_actions()
        assert isinstance(actions, list)
        assert len(actions) == 9
        assert sorted(actions) == list(range(9))

    def test_get_valid_actions_partial_board(self):
        env = TicTacToeEnvironment()
        env.step(0)
        actions = env.get_valid_actions()
        assert isinstance(actions, list)
        assert len(actions) == 7

    def test_get_valid_actions_terminated_game(self):
        env = TicTacToeEnvironment()
        env.board = (1, 2, 1, 1, 2, 2, 2, 1, 1)
        env.done = True
        actions = env.get_valid_actions()
        assert isinstance(actions, list)
        assert actions == []

    def test_step_valid_move_updates_board(self):
        env = TicTacToeEnvironment()
        board, reward, done, info = env.step(0)
        assert isinstance(board, tuple)
        assert len(board) == 9
        assert isinstance(reward, float)
        assert isinstance(done, bool)
        assert isinstance(info, dict)
        assert 'valid' in info
        assert 'winner' in info
        assert 'legal_actions' in info
        assert info['valid'] is True
        assert board[0] == 1
        assert done is False
        assert len(info['legal_actions']) == 7
        assert env.current_player == 1

    def test_step_invalid_move(self):
        env = TicTacToeEnvironment()
        board, reward, done, info = env.step(99)
        assert info['valid'] is False
        assert reward == 0.0
        assert done is False
        assert env.current_player == 1
        assert env.board == (0, 0, 0, 0, 0, 0, 0, 0, 0)

    def test_check_winner_ongoing(self):
        env = TicTacToeEnvironment()
        env.step(0)
        assert env.check_winner() == 0

    def test_check_winner_win_player1(self):
        env = TicTacToeEnvironment()
        env.board = (1, 1, 1, 2, 2, 2, 0, 0, 0)
        assert env.check_winner() == 1

    def test_check_winner_win_player2(self):
        env = TicTacToeEnvironment()
        env.board = (2, 2, 2, 1, 1, 1, 0, 0, 0)
        assert env.check_winner() == 2

    def test_check_winner_draw(self):
        env = TicTacToeEnvironment()
        env.board = (1, 2, 1, 1, 2, 2, 2, 1, 1)
        assert env.check_winner() == -1

    def test_full_game_random_opponent(self):
        env = TicTacToeEnvironment()
        steps = 0
        max_steps = 9
        while not env.done and steps < max_steps:
            valid_actions = env.get_valid_actions()
            if not valid_actions:
                break
            action = valid_actions[0]
            _, _, _, _ = env.step(action)
            steps += 1
        assert env.done is True
        assert env.check_winner() in [-1, 1, 2]
