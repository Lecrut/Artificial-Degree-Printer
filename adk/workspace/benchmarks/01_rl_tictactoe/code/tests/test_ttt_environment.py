import pytest
from ttt_environment import TicTacToeEnvironment

class TestTicTacToeEnvironment:

    def test_reset(self):
        env = TicTacToeEnvironment()
        state, info = env.reset()
        assert state == 0
        assert 'board' in info
        assert 'turn' in info
        assert 'reward' in info
        assert info['turn'] == 0
        assert info['reward'] == 0.0
        assert info['board'] == (0, 0, 0, 0, 0, 0, 0, 0, 0)

    def test_attributes_after_reset(self):
        env = TicTacToeEnvironment()
        env.reset()
        assert env.board == (0, 0, 0, 0, 0, 0, 0, 0, 0)
        assert env.turn == 0

    def test_valid_actions_empty_board(self):
        env = TicTacToeEnvironment()
        env.reset()
        assert env.valid_actions() == [0, 1, 2, 3, 4, 5, 6, 7, 8]

    def test_valid_actions_after_move(self):
        env = TicTacToeEnvironment()
        env.reset()
        env.step(0, 1)
        valid = env.valid_actions()
        assert 0 not in valid
        assert 1 not in valid
        assert len(valid) == 7
        assert valid == [2, 3, 4, 5, 6, 7, 8]

    def test_step_agent_win(self):
        env = TicTacToeEnvironment()
        env.reset()
        env.step(0, 1)
        env.step(3, 4)
        state, reward, done, info = env.step(6, 2)
        assert done is True
        assert reward == 1.0
        assert info['board'][0] == 1
        assert info['board'][3] == 1
        assert info['board'][6] == 1
        assert info['board'][2] == 0
        assert state == 11349

    def test_step_opponent_win(self):
        env = TicTacToeEnvironment()
        env.reset()
        env.step(0, 1)
        env.step(2, 4)
        state, reward, done, info = env.step(3, 7)
        assert done is True
        assert reward == -1.0
        assert info['board'][1] == 2
        assert info['board'][4] == 2
        assert info['board'][7] == 2
        assert state == 12075

    def test_step_draw(self):
        env = TicTacToeEnvironment()
        env.reset()
        env.step(0, 1)
        env.step(2, 3)
        env.step(5, 4)
        env.step(7, 6)
        state, reward, done, info = env.step(8, 8)
        assert done is True
        assert reward == 1.0
        assert len(info['board']) == 9

    def test_invalid_action_out_of_bounds(self):
        env = TicTacToeEnvironment()
        env.reset()
        with pytest.raises(ValueError):
            env.step(9, 0)

    def test_invalid_action_occupied(self):
        env = TicTacToeEnvironment()
        env.reset()
        env.step(0, 1)
        with pytest.raises(ValueError):
            env.step(0, 2)

    def test_invalid_action_game_over(self):
        env = TicTacToeEnvironment()
        env.reset()
        env.step(0, 1)
        env.step(3, 4)
        env.step(6, 2)
        with pytest.raises(ValueError):
            env.step(7, 8)

    def test_valid_actions_game_over(self):
        env = TicTacToeEnvironment()
        env.reset()
        env.step(0, 1)
        env.step(3, 4)
        env.step(6, 2)
        assert env.valid_actions() == []
