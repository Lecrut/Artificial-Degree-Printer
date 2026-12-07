import pytest
from tictactoe.game import TicTacToeGame, N_CELLS

class TestTicTacToeGame:

    def test_constants(self):
        assert N_CELLS == 9

    def test_reset_initial_state(self) -> None:
        game = TicTacToeGame()
        state = game.reset()
        assert isinstance(state, str)
        assert len(state) == 9
        assert state == '         '
        assert game.current_player == 'X'
        assert game.winner is None
        assert game.is_terminal is False

    def test_step_basic_move(self) -> None:
        game = TicTacToeGame()
        game.reset()
        reward, next_state, done, info = game.step(4)
        assert reward == 0.0
        assert done is False
        assert isinstance(next_state, str)
        assert len(next_state) == 9
        assert next_state == '    X    '
        assert info['winner'] is None
        assert 4 not in info['valid_actions']
        assert len(info['valid_actions']) == 8

    def test_win_detection_x(self) -> None:
        game = TicTacToeGame()
        game.reset()
        # Sequence: X(0), O(4), X(1), O(5), X(2)
        game.step(0) # X at 0
        game.step(4) # O at 4
        game.step(1) # X at 1
        game.step(5) # O at 5
        reward, next_state, done, info = game.step(2) # X at 2 -> Row 0 is XXX
        
        # Verify state string matches actual board layout
        # Board: X X X
        #        O . O
        #        . . .
        expected_state = 'XXXO O   '
        
        assert done is True
        assert reward == 1.0
        assert isinstance(next_state, str)
        assert next_state == expected_state
        assert game.winner == 'X'
        assert info['winner'] == 'X'
        assert info['valid_actions'] == []

    def test_win_detection_o(self) -> None:
        game = TicTacToeGame()
        game.reset()
        # Sequence: X(0), O(2), X(1), O(4), X(3), O(7)
        # Wait, let's trace carefully to ensure O wins.
        # X moves first.
        # 1. X: 0
        # 2. O: 2
        # 3. X: 1
        # 4. O: 4
        # 5. X: 3
        # Board after step 5: 
        # X X O
        # O . X
        # . . .
        # Current player is O. Valid actions: 6, 7, 8.
        # If O plays 7: 
        # 6. O: 7
        # Board: 
        # X X O
        # O O X
        # . . .
        # O wins? Row 1 is O O X. No. Col 1 is X O . No. 
        # Let's re-evaluate a sequence where O definitely wins.
        # X: 0, O: 1, X: 2, O: 4, X: 3, O: 8
        # 1. X: 0
        # 2. O: 1
        # 3. X: 2
        # 4. O: 4
        # 5. X: 3
        # Board: 
        # X O X
        # . O .
        # . . .
        # O plays 8.
        # Board: 
        # X O X
        # . O .
        # . . O
        # O wins Col 2? No, Col 2 is X . O. Diagonal 0-4-8 is X O O. No.
        # 
        # Let's try a standard O win: Anti-diagonal 2-4-6
        # X: 0, O: 2, X: 1, O: 4, X: 3, O: 6
        # 1. X: 0
        # 2. O: 2
        # 3. X: 1
        # 4. O: 4
        # 5. X: 3
        # Board: 
        # X X O
        # O . X
        # . . .
        # O plays 6
        # Board: 
        # X X O
        # O O X
        # O . .
        # O wins Row 1 (O O X? No, indices 3,4,5 are O, ., X. Wait. Index 3 is O, 4 is O, 5 is X. So Row 1 is O O X. Not a win).
        # 
        # Let's try Col 1 (1, 4, 7)
        # X: 0, O: 1, X: 2, O: 4, X: 3, O: 7
        # 1. X: 0
        # 2. O: 1
        # 3. X: 2
        # 4. O: 4
        # 5. X: 3
        # Board: 
        # X O X
        # . O .
        # . . .
        # O plays 7
        # Board: 
        # X O X
        # . O .
        # . O .
        # O wins Col 1 (1, 4, 7 are all O). Yes.
        # 
        # So sequence: 0, 1, 2, 4, 3, 7
        game.step(0) # X
        game.step(1) # O
        game.step(2) # X
        game.step(4) # O
        game.step(3) # X
        reward, next_state, done, info = game.step(7) # O
        
        # Expected board:
        # X O X
        # . O .
        # . O .
        expected_state = 'XOX O O '
        
        assert done is True
        assert reward == 1.0
        assert isinstance(next_state, str)
        assert next_state == expected_state
        assert game.winner == 'O'
        assert info['winner'] == 'O'
        assert info['valid_actions'] == []

    def test_draw(self):
        game = TicTacToeGame()
        game.reset()
        game.step(0)
        game.step(1)
        game.step(2)
        game.step(5)
        game.step(4)
        game.step(6)
        game.step(7)
        game.step(8)
        reward, next_state, done, info = game.step(3)
        assert done is True
        assert reward == 0.0
        assert game.winner == 'draw'
        assert game.is_terminal is True
        assert info['winner'] == 'draw'
        assert info['valid_actions'] == []

    def test_get_valid_actions_initial(self):
        game = TicTacToeGame()
        game.reset()
        valid = game.get_valid_actions()
        assert valid == [0, 1, 2, 3, 4, 5, 6, 7, 8]

    def test_get_valid_actions_after_move(self):
        game = TicTacToeGame()
        game.reset()
        game.step(0)
        valid = game.get_valid_actions()
        assert 0 not in valid
        assert len(valid) == 8

    def test_get_valid_actions_terminal(self):
        game = TicTacToeGame()
        game.reset()
        game.step(0)
        game.step(1)
        game.step(4)
        game.step(2)
        game.step(8)
        assert game.is_terminal
        valid = game.get_valid_actions()
        assert valid == []

    def test_step_on_terminal_state(self) -> None:
        game = TicTacToeGame()
        game.reset()
        game.step(0)
        game.step(1)
        game.step(4)
        game.step(2)
        game.step(8)
        expected_state = 'XOO X  X '
        assert game.is_terminal is True
        assert game.winner == 'X'
        reward, next_state, done, info = game.step(5)
        assert done is True
        assert reward == 0.0
        assert isinstance(next_state, str)
        assert next_state == expected_state
        assert info['winner'] == 'X'
        assert info['valid_actions'] == []

    def test_board_representation(self):
        game = TicTacToeGame()
        game.reset()
        assert isinstance(game.board, tuple)
        assert len(game.board) == 9
        assert all((isinstance(c, str) for c in game.board))
        game.step(0)
        assert game.board[0] == 'X'
        game.step(1)
        assert game.board[1] == 'O'