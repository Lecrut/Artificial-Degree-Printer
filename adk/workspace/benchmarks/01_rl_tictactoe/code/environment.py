"""Środowisko uczenia ze wzmocnieniem (MDP) dla gry w kółko i krzyżyk, implementujące interfejs reset i step zgodny z konwencją RL."""
import numpy as np
from game import create_empty_board, check_winner, get_valid_moves, is_terminal, apply_move
from config import REWARD_WIN, REWARD_LOSE, REWARD_DRAW, REWARD_STEP

class TicTacToeEnv:
    """Klasa środowiska RL dla gry w kółko i krzyżyk, zarządzająca stanem gry i rozgrywaniem ruchów z agenta w imieniu gracza X."""
    board: list[int]
    current_player: int

    def reset(self, seed: int | None=None) -> list[int]:
        """Inicjalizuje grę, zwracając pusty stan planszy (lista dziewięciu zera). Ustawia gracza X (wartość 1) jako aktywnego gracza. Zwraca kopię wewnętrznej planszy, aby modyfikacje zwróconej listy nie zmieniały stanu środowiska. Powtarzalne wywołanie reset() przywraca środowisko do tego samego stanu początkowego."""
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        else:
            self.rng = np.random.default_rng()
        self.board = create_empty_board()
        self.current_player = 1
        return self.board.copy()

    def step(self, action: int) -> tuple[list[int], float, bool, dict[str, list[int]]]:
        """Stosuje ruch wybrany przez agenta (gracz X). Zwraca krotkę (observed_state, reward, terminated, info). Observed_state to lista dziewięciu int reprezentująca planszę bezpośrednio po ruchu agenta (zanim gracz O wykona swój ruch). Reward jest przyznawany wyłącznie na podstawie wyniku ruchu agenta: REWARD_WIN (1.0) jeśli ruch wygrywa grę, REWARD_LOSE (-1.0) jeśli ruch pozwala graczowi O wygrać, REWARD_DRAW (0.0) jeśli ruch kończy grę remisem, lub REWARD_STEP (-0.01) jeśli gra się nie skończyła. Terminated to True tylko jeśli gra się zakończyła po ruchu agenta. Info to słownik, w którym klucz 'valid_moves' (list[int]) zawiera listę dozwolonych ruchów dla gracza X w następnym kroku (jeśli gra się nie zakończyła) lub pustą listę, gdy gra się zakończyła."""
        if is_terminal(self.board):
            return (self.board.copy(), REWARD_LOSE, True, {'valid_moves': []})
        if self.board[action] != 0:
            return (self.board.copy(), REWARD_LOSE, True, {'valid_moves': []})
        agent_board = apply_move(self.board, action)
        self.board = agent_board
        self.current_player = 2
        winner = check_winner(agent_board)
        if winner == 'X':
            return (agent_board.copy(), REWARD_WIN, True, {'valid_moves': []})
        if winner == 'draw':
            return (agent_board.copy(), REWARD_DRAW, True, {'valid_moves': []})
        valid_moves = get_valid_moves(agent_board)
        if not valid_moves:
            return (agent_board.copy(), REWARD_DRAW, True, {'valid_moves': []})
        opponent_move = int(self.rng.choice(valid_moves))
        opponent_board = apply_move(agent_board, opponent_move)
        self.board = opponent_board
        self.current_player = 1
        opponent_winner = check_winner(opponent_board)
        if opponent_winner == 'O':
            return (opponent_board.copy(), REWARD_LOSE, True, {'valid_moves': []})
        if opponent_winner == 'draw':
            return (opponent_board.copy(), REWARD_DRAW, True, {'valid_moves': []})
        next_valid_moves = get_valid_moves(opponent_board)
        return (opponent_board.copy(), REWARD_STEP, False, {'valid_moves': next_valid_moves})
