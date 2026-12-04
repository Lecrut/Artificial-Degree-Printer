"""Ocenia skuteczność agenta Q-Learningu i agenta bazowego w grze w kółko i krzyżyk poprzez prowadzenie serii epizodów testowych i obliczanie metryk wygranych, przegranych i remisów."""
from src.tictactoe_environment import TicTacToeEnv
from src.q_learning_agent import QLearningAgent
from src.random_agent import RandomAgent
_OUTCOME_WIN: int = 1
_OUTCOME_LOSS: int = -1
_OUTCOME_DRAW: int = 0
_PLAYER_X: int = 0
_PLAYER_O: int = 1
_EPSILON_EVAL: float = 0.0
_SEED_SHIFT_O: int = 2
_SYMBOL_X: str = 'X'
_SYMBOL_O: str = 'O'
_MAX_MOVES: int = 9
_WIN_LINES: tuple[tuple[int, ...], ...] = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))

def _evaluate_game_result(board: str) -> int:
    """Sprawdza planszę i zwraca wynik gry z perspektywy gracza X (1: wygrana, -1: przegrana, 0: remis)."""
    for line in _WIN_LINES:
        i, j, k = line
        if board[i] == _SYMBOL_X and board[j] == _SYMBOL_X and (board[k] == _SYMBOL_X):
            return _OUTCOME_WIN
        if board[i] == _SYMBOL_O and board[j] == _SYMBOL_O and (board[k] == _SYMBOL_O):
            return _OUTCOME_LOSS
    return _OUTCOME_DRAW

def _run_single_match(player_x: QLearningAgent | RandomAgent, player_o: RandomAgent) -> int:
    """Przeprowadza pojedynczy epizod gry i zwraca wynik z perspektywy gracza X."""
    env = TicTacToeEnv()
    reset_result = env.reset()
    state: str = ' ' * _MAX_MOVES
    if reset_result is not None:
        if isinstance(reset_result, dict):
            state = reset_result.get('state', state)
        elif isinstance(reset_result, str):
            state = reset_result
    for _ in range(_MAX_MOVES):
        if env.game_over:
            break
        if env.current_player == _PLAYER_X:
            if isinstance(player_x, QLearningAgent):
                action = player_x.choose_action(state, _EPSILON_EVAL)
            else:
                action = player_x.choose_action(state)
        else:
            action = player_o.choose_action(state)
        if action is None or action == -1:
            env.game_over = True
            break
        step_result = env.step(action)
        if step_result is None:
            env.game_over = True
            break
        if isinstance(step_result, dict):
            state = step_result.get('state', state)
            if step_result.get('done', False):
                env.game_over = True
                break
        elif isinstance(step_result, (tuple, list)):
            if len(step_result) >= 1:
                env.game_over = bool(step_result[0])
                break
            else:
                env.game_over = True
                break
        else:
            env.game_over = True
            break
    return _evaluate_game_result(state)

def evaluate_agents(q_agent: QLearningAgent, test_episodes: int, seed: int) -> dict:
    """Prowadzi serię pojedynków testowych dla wyćwiczonych agenta Q-Learningu (grającego jako X) przeciwko agentowi losowemu (grającemu jako O) oraz porównuje go z parą agentów losowych. Zwraca słownik, którego klucze to 'q_learner_vs_random' i 'random_vs_random'. Wartością dla każdego klucza jest słownik metryk dla gracza X (pierwszego w parze), z kluczami 'win_rate', 'loss_rate', 'draw_rate' jako wartości typu float z zakresu [0, 1]. Parametr seed gwarantuje determinizm wyników: dwa wywołania z tym samym seedem zwrócą identyczne wartości metryk, poprzez inicjalizację instancji agentów losowych z odpowiednimi ziarnami (seed dla 'q_learner_vs_random' oraz seed+1 dla 'random_vs_random')."""
    results_q: dict[str, int] = {'win': 0, 'loss': 0, 'draw': 0}
    results_r: dict[str, int] = {'win': 0, 'loss': 0, 'draw': 0}
    random_agent_1 = RandomAgent(seed=seed)
    for _ in range(test_episodes):
        outcome = _run_single_match(q_agent, random_agent_1)
        if outcome == _OUTCOME_WIN:
            results_q['win'] += 1
        elif outcome == _OUTCOME_LOSS:
            results_q['loss'] += 1
        else:
            results_q['draw'] += 1
    random_agent_2 = RandomAgent(seed=seed + 1)
    random_agent_3 = RandomAgent(seed=seed + _SEED_SHIFT_O)
    for _ in range(test_episodes):
        outcome = _run_single_match(random_agent_2, random_agent_3)
        if outcome == _OUTCOME_WIN:
            results_r['win'] += 1
        elif outcome == _OUTCOME_LOSS:
            results_r['loss'] += 1
        else:
            results_r['draw'] += 1
    total = float(test_episodes) if test_episodes > 0 else 1.0
    metrics_q = {'win_rate': results_q['win'] / total, 'loss_rate': results_q['loss'] / total, 'draw_rate': results_q['draw'] / total}
    metrics_r = {'win_rate': results_r['win'] / total, 'loss_rate': results_r['loss'] / total, 'draw_rate': results_r['draw'] / total}
    return {'q_learner_vs_random': metrics_q, 'random_vs_random': metrics_r}
