"""Moduł wejściowy eksperymentu: przeprowadza pełną wielczynnikową analizę (sweep po α, γ, ε-strategy), uruchamiając dla każdej kombinacji parametrów trening i ewaluację z zadaną liczbą powtórzeń, a wyniki zapisuje do results.csv w formacie method,metric,value,setting."""
import pandas as pd
import numpy as np
from game import TicTacToeEnv
from q_learning_agent import QLearningAgent
from random_agent import RandomAgent
from training import train_agent
from evaluation import evaluate_agent, compute_learning_speed
from parameters import ALPHA_LEVELS, GAMMA_LEVELS, EPSILON_STRATEGIES, N_REPETITIONS, SEEDS, TRAINING_EPISODES, TEST_GAMES, ROLLING_WINDOW, LEARNING_THRESHOLD, SMOKE_OVERRIDES, LABELS
_METRIC_WIN_RATE: str = 'win_rate'
_METRIC_LEARNING_SPEED: str = 'learning_speed'
_METRIC_MEAN_REWARD: str = 'mean_reward_per_episode'
_METHOD_Q_LEARNING: str = 'q_learning'
_METHOD_RANDOM_AGENT: str = 'random_agent'

def run_experiment() -> None:
    """Przeprowadza pełną wielczynnikową analizę eksperymentalną.

    Sweepuje po wszystkich kombinacjach parametrów: α z ALPHA_LEVELS, γ z
    GAMMA_LEVELS oraz ε-strategy z EPSILON_STRATEGIES. Dla każdej kombinacji
    uruchamia N_REPETITIONS powtórzeń, każde z ziarnem z listy SEEDS. Zapisuje
    wyniki do results.csv w katalogu roboczym.
    """
    import itertools
    _n_reps = N_REPETITIONS
    _n_episodes = TRAINING_EPISODES
    _n_test = TEST_GAMES
    _seeds = list(SEEDS)
    _alphas = list(ALPHA_LEVELS)
    _gammas = list(GAMMA_LEVELS)
    _epsilons = list(EPSILON_STRATEGIES)
    _window = ROLLING_WINDOW
    _threshold = LEARNING_THRESHOLD
    rows: list[dict[str, str | int | float]] = []
    for alpha, gamma, eps_strat in itertools.product(_alphas, _gammas, _epsilons):
        setting_str = f'alpha={alpha};gamma={gamma};epsilon_strategy={eps_strat}'
        _wr_all: list[float] = []
        _ls_all: list[float] = []
        _mr_all: list[float] = []
        for rep in range(_n_reps):
            seed = _seeds[rep % len(_seeds)]
            env = TicTacToeEnv()
            agent = QLearningAgent(alpha=alpha, gamma=gamma, epsilon=1.0, strategy=eps_strat, n_actions=9, seed=seed)
            opponent = RandomAgent(n_actions=9, seed=seed)
            reward_history = train_agent(env, agent, opponent, _n_episodes, seed)
            mean_reward: float = float(np.mean(reward_history)) if reward_history else 0.0
            mean_wr, _rwr_eval, _gr = evaluate_agent(env, agent, opponent, _n_test, _window, seed)
            ls = compute_learning_speed(reward_history, _threshold)
            _wr_all.append(mean_wr)
            _ls_all.append(float(ls))
            _mr_all.append(mean_reward)
        rows.append({'method': _METHOD_Q_LEARNING, 'metric': _METRIC_WIN_RATE, 'value': float(np.mean(_wr_all)), 'std_dev': float(np.std(_wr_all, ddof=1)) if _n_reps > 1 else 0.0, 'n_runs': _n_reps, 'setting': setting_str})
        rows.append({'method': _METHOD_Q_LEARNING, 'metric': _METRIC_LEARNING_SPEED, 'value': float(np.mean(_ls_all)), 'std_dev': float(np.std(_ls_all, ddof=1)) if _n_reps > 1 else 0.0, 'n_runs': _n_reps, 'setting': setting_str})
        rows.append({'method': _METHOD_Q_LEARNING, 'metric': _METRIC_MEAN_REWARD, 'value': float(np.mean(_mr_all)), 'std_dev': float(np.std(_mr_all, ddof=1)) if _n_reps > 1 else 0.0, 'n_runs': _n_reps, 'setting': setting_str})
    _wr_base: list[float] = []
    _mr_base: list[float] = []
    for _rep in range(_n_reps):
        _seed = _seeds[_rep % len(_seeds)] if _seeds else 0
        _env = TicTacToeEnv()
        _ql_base = QLearningAgent(alpha=0.0, gamma=0.0, epsilon=0.0, strategy='constant', n_actions=9, seed=_seed)
        _ra = RandomAgent(n_actions=9, seed=_seed)
        _wr_b, _rwr_b, _gr_b = evaluate_agent(_env, _ql_base, _ra, _n_test, _window, _seed)
        _wr_base.append(_wr_b)
        _mr_base.append(float(np.mean(_gr_b)) if _gr_b else 0.0)
    for _metric, _vals in [(_METRIC_WIN_RATE, _wr_base), (_METRIC_MEAN_REWARD, _mr_base)]:
        rows.append({'method': _METHOD_RANDOM_AGENT, 'metric': _metric, 'value': float(np.mean(_vals)), 'std_dev': float(np.std(_vals, ddof=1)) if _n_reps > 1 else 0.0, 'n_runs': _n_reps, 'setting': ''})
    _ql_rows = [r for r in rows if r['method'] == _METHOD_Q_LEARNING and r['setting'] != '']
    for _metric in [_METRIC_WIN_RATE, _METRIC_LEARNING_SPEED, _METRIC_MEAN_REWARD]:
        _metric_rows = [r for r in _ql_rows if r['metric'] == _metric]
        _pooled_vals: list[float] = []
        for _r in _metric_rows:
            _n = int(_r['n_runs'])
            _pooled_vals.extend([float(_r['value'])] * _n)
        _total_runs = sum((int(r['n_runs']) for r in _metric_rows))
        rows.append({'method': _METHOD_Q_LEARNING, 'metric': _metric, 'value': float(np.mean(_pooled_vals)) if _pooled_vals else 0.0, 'std_dev': float(np.std(_pooled_vals, ddof=1)) if len(_pooled_vals) > 1 else 0.0, 'n_runs': _total_runs, 'setting': ''})
    df = pd.DataFrame(rows)
    df.to_csv('results.csv', index=False)
