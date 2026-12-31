"""The project of benchmark 01 (tabular Q-learning in tic-tac-toe against a random player) as the agents built it in
the live runs of 23.-29.11, cleaned so that it works, with the mistakes they made on the way (see
`recorded_pathfinding.py` for how a mistake is bound to its place)."""

from __future__ import annotations

from adk.mocks import mistakes as m
from adk.mocks.level_rows import LEVEL_ROWS

ENTRYPOINT = "experiment.py:run_experiment"
PLOTS = "plots.py:plot_results"
PARAMETERS = "params.py"
METRICS = ["win_rate", "draw_rate", "loss_rate"]
THESIS_STATEMENT = (
    "Agent uczony tabelarycznym Q-learningiem wygrywa z graczem losowym w kółko i krzyżyk znacznie częściej niż gracz "
    "losowy na jego miejscu."
)
BASELINE_COMPARISON = "Gracz losowy na miejscu agenta, przeciw temu samemu losowemu przeciwnikowi."
BASELINE_SOURCE = "none: the random player is the baseline the prompt names"
CHAPTERS = [
    ("Wprowadzenie", "introduction"),
    ("Podstawy uczenia ze wzmocnieniem", "literature"),
    ("Model gry i agenta", "method"),
    ("Przebieg eksperymentu i wyniki", "experiments"),
    ("Wnioski", "conclusions"),
]

PARAMS = '''"""Research parameters: the training, the evaluation and the rewards."""
N_EPISODES: int = 3000
EVAL_GAMES: int = 300
ALPHA: float = 0.3
GAMMA: float = 0.9
EPSILON: float = 0.2
WIN_REWARD: float = 1.0
DRAW_REWARD: float = 0.5
LOSS_REWARD: float = -1.0
BOARD_CELLS: int = 9
RANDOM_SEEDS: list[int] = [3, 7, 11]
EPSILON_LEVELS: list[float] = [0.0, 0.2, 0.5]
SMOKE_OVERRIDES: dict = {}
LABELS: dict[str, str] = {"win_rate": "Win rate", "draw_rate": "Draw rate", "loss_rate": "Loss rate"}
'''

ENVIRONMENT = '''"""Tic-tac-toe on nine cells: X plays 1 and moves first, O plays -1."""
import params

LINES: list[tuple[int, int, int]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


class TicTacToeEnv:
    """The board as nine cells (0 empty, 1 X, -1 O), the player to move, the winner (0 for none) and whether the
    game is over."""

    board: list[int]
    player: int
    winner: int
    done: bool

    def __init__(self) -> None:
        """A new game."""
        self.reset()

    def reset(self) -> tuple[int, ...]:
        """Empties the board; X to move. Returns the state (the nine cells)."""
        self.board = [0] * params.BOARD_CELLS
        self.player = 1
        self.winner = 0
        self.done = False
        return tuple(self.board)

    def valid_actions(self) -> list[int]:
        """The empty cells."""
        return [i for i, cell in enumerate(self.board) if cell == 0]

    def step(self, action: int) -> tuple[tuple[int, ...], bool]:
        """Puts the mark of the player to move on `action`; returns (state, done). The game is over when a line holds
        three of that mark (it is the winner) or no cell is empty."""
        self.board[action] = self.player
        if any(self.board[a] == self.board[b] == self.board[c] == self.player for a, b, c in LINES):
            self.winner = self.player
            self.done = True
        elif not self.valid_actions():
            self.done = True
        self.player = -self.player
        return tuple(self.board), self.done
'''

BASELINE = '''"""The baseline player: a uniformly random empty cell."""
import random


class RandomAgent:
    """Plays a random empty cell; `seed` makes it reproducible."""

    def __init__(self, seed: int) -> None:
        """Seeds its generator."""
        self._rng = random.Random(seed)

    def act(self, state: tuple[int, ...], valid_actions: list[int]) -> int:
        """One of `valid_actions`, chosen uniformly."""
        return self._rng.choice(valid_actions)
'''

QLEARNER = '''"""Tabular Q-learning for one side of the board."""
import random


class QLearningAgent:
    """Q-values of (state, action) pairs, 0.0 until learned; epsilon-greedy while learning."""

    def __init__(self, alpha: float, gamma: float, epsilon: float, seed: int) -> None:
        """The learning rate, the discount, the exploration rate and the seed of the exploration."""
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self._rng = random.Random(seed)
        self._q: dict[tuple[tuple[int, ...], int], float] = {}

    def value(self, state: tuple[int, ...], action: int) -> float:
        """The learned value of `action` in `state` (0.0 if never updated)."""
        return self._q.get((state, action), 0.0)

    def greedy(self, state: tuple[int, ...], valid_actions: list[int]) -> int:
        """The action of the highest value (the first of equals)."""
        return max(valid_actions, key=lambda action: self.value(state, action))

    def act(self, state: tuple[int, ...], valid_actions: list[int]) -> int:
        """A random action with probability epsilon, else the greedy one."""
        if self._rng.random() < self.epsilon:
            return self._rng.choice(valid_actions)
        return self.greedy(state, valid_actions)

    def update(self, state: tuple[int, ...], action: int, reward: float, next_state: tuple[int, ...], next_actions: list[int]) -> None:
        """Moves the value toward reward + gamma * the best value of next_state (0.0 when next_actions is empty)."""
        best = max((self.value(next_state, a) for a in next_actions), default=0.0)
        old = self.value(state, action)
        self._q[(state, action)] = old + self.alpha * (reward + self.gamma * best - old)
'''

TRAINER = '''"""Training of the Q-learning agent as X against the random player."""
import params
from baseline import RandomAgent
from environment import TicTacToeEnv
from qlearner import QLearningAgent


def _reward(env: TicTacToeEnv) -> float:
    if env.winner == 1:
        return params.WIN_REWARD
    return params.LOSS_REWARD if env.winner == -1 else params.DRAW_REWARD


def run_training(n_episodes: int, seed: int) -> QLearningAgent:
    """Trains a QLearningAgent (params.ALPHA, params.GAMMA, params.EPSILON) as X against a RandomAgent as O for
    `n_episodes` games; the reward comes at the end of a game (WIN_REWARD, DRAW_REWARD or LOSS_REWARD of params)."""
    agent = QLearningAgent(params.ALPHA, params.GAMMA, params.EPSILON, seed)
    opponent = RandomAgent(seed)
    env = TicTacToeEnv()
    for _ in range(n_episodes):
        state = env.reset()
        while not env.done:
            action = agent.act(state, env.valid_actions())
            after, done = env.step(action)
            if not done:
                after, done = env.step(opponent.act(after, env.valid_actions()))
            agent.update(state, action, _reward(env) if done else 0.0, after, [] if done else env.valid_actions())
            state = after
    return agent
'''

# 01 of 29.11: `opponent.act(observation)` against `act(state, valid_actions)`. Caught when the code runs: a failed
# verdict charged to trainer.py (TypeError, missing valid_actions).
TRAINER_WRONG_CALL = TRAINER.replace("opponent.act(after, env.valid_actions())", "opponent.act(after)")

_EXPERIMENT_HEAD = '''"""Trains an agent per seed and plays it, and the random baseline, against the random player."""
import csv
import statistics

import params
import trainer
from baseline import RandomAgent
from environment import TicTacToeEnv

METHODS: list[str] = ["qlearning", "random"]


def run_experiment() -> None:
    """For every seed of `params.RANDOM_SEEDS` trains an agent (`trainer.run_training(params.N_EPISODES, seed)`) and
    plays `params.EVAL_GAMES` games as X against a RandomAgent: with the trained agent's greedy policy (method
    `qlearning`) and with a RandomAgent in its place (method `random`). Writes results.csv: one row per method and
    metric (`win_rate`, `draw_rate`, `loss_rate`), the seeds aggregated (mean, std_dev, n_runs), and a row per level of
    `params.EPSILON_LEVELS`."""
'''

_EXPERIMENT_BODY = '''    found: dict[tuple[str, str], list[float]] = {}
    for seed in params.RANDOM_SEEDS:
        agent = trainer.run_training(params.N_EPISODES, seed)
        players = {"qlearning": agent.greedy, "random": RandomAgent(seed).act}
        for method in METHODS:
            outcomes = [_play(players[method], RandomAgent(seed + game)) for game in range(params.EVAL_GAMES)]
            for metric, mark in (("win_rate", WIN), ("draw_rate", 0), ("loss_rate", -WIN)):
                found.setdefault((method, metric), []).append(outcomes.count(mark) / params.EVAL_GAMES)
    with open("results.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["method", "metric", "value", "std_dev", "n_runs"])
        for (method, metric), values in found.items():
            writer.writerow([method, metric, statistics.mean(values), statistics.stdev(values), len(values)])
    _add_level_rows(params.EPSILON_LEVELS, "epsilon")


def _play(policy, opponent: RandomAgent) -> int:
    env = TicTacToeEnv()
    state = env.reset()
    while not env.done:
        state, done = env.step(policy(state, env.valid_actions()))
        if not done:
            state, _ = env.step(opponent.act(state, env.valid_actions()))
    return env.winner
'''

EXPERIMENT = _EXPERIMENT_HEAD.replace('METHODS: list[str] = ["qlearning", "random"]\n', 'METHODS: list[str] = ["qlearning", "random"]\nWIN: int = 1  # the mark of X, the side the evaluated player takes\n') + _EXPERIMENT_BODY + LEVEL_ROWS

# 01 of 29.11 (3x API_MISSING [experiment.py]): the interface declares a constant the answer does not define.
EXPERIMENT_WITHOUT_CONSTANT = EXPERIMENT.replace('METHODS: list[str] = ["qlearning", "random"]\n', "")
# 01 of 23.11 (win_rate 0.0 in 3 of 3 runs, every gate passed): the outcome counted against a mark no game ever has.
EXPERIMENT_WRONG_MARK = EXPERIMENT.replace("WIN: int = 1  # the mark of X", "WIN: int = 2  # the mark of X")

PLOTS_MODULE = '''"""The win rate of both methods, drawn from results.csv."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

FIGURES_DIR: str = "figures"
FIGURE_FILE: str = "win_rate.png"
FIGURE_DPI: int = 150


def plot_results() -> None:
    """Reads results.csv and saves figures/win_rate.png: the mean win rate of every method, the spread as error bars."""
    table = pd.read_csv("results.csv")
    wins = table[table["metric"] == "win_rate"]
    figure, axes = plt.subplots()
    axes.bar(wins["method"], wins["value"], yerr=wins["std_dev"])
    axes.set_ylabel("win rate")
    os.makedirs(FIGURES_DIR, exist_ok=True)
    figure.savefig(os.path.join(FIGURES_DIR, FIGURE_FILE), dpi=FIGURE_DPI)
    plt.close(figure)
'''

INTERFACES = {
    "params.py": PARAMS, "environment.py": ENVIRONMENT, "baseline.py": BASELINE, "qlearner.py": QLEARNER,
    "trainer.py": TRAINER, "experiment.py": EXPERIMENT, "plots.py": PLOTS_MODULE,
}
CODE = dict(INTERFACES)

TESTS = {
    "tests/test_environment.py": '''from environment import TicTacToeEnv


def test_a_full_row_wins_and_ends_the_game() -> None:
    env = TicTacToeEnv()
    env.reset()
    for action in (0, 3, 1, 4, 2):
        state, done = env.step(action)
    assert done and env.winner == 1 and state[:3] == (1, 1, 1)


def test_a_full_board_without_a_line_is_a_draw() -> None:
    env = TicTacToeEnv()
    env.reset()
    for action in (0, 1, 2, 4, 3, 5, 7, 6, 8):
        _, done = env.step(action)
    assert done and env.winner == 0 and env.valid_actions() == []
''',
    "tests/test_baseline.py": '''from baseline import RandomAgent


def test_the_random_player_picks_a_valid_cell_reproducibly() -> None:
    picks = [RandomAgent(5).act((0,) * 9, [2, 4, 8]) for _ in range(3)]
    assert set(picks) <= {2, 4, 8} and len(set(picks)) == 1
''',
    "tests/test_qlearner.py": '''import pytest

from qlearner import QLearningAgent


def test_an_update_moves_the_value_toward_the_reward() -> None:
    agent = QLearningAgent(0.5, 0.9, 0.0, 1)
    state = (0,) * 9
    agent.update(state, 4, 1.0, state, [])
    assert agent.value(state, 4) == pytest.approx(0.5)
    assert agent.greedy(state, [0, 4, 8]) == 4
''',
    "tests/test_trainer.py": '''from trainer import run_training


def test_training_learns_some_values() -> None:
    agent = run_training(50, 1)
    assert agent.value((0,) * 9, agent.greedy((0,) * 9, list(range(9)))) != 0.0
''',
}

# --- chapters --------------------------------------------------------------------------------------------------

CHAPTER_TEXT = {
    1: (
        "Kółko i krzyżyk ma skończoną przestrzeń stanów, co czyni je dobrym poligonem dla tabelarycznych metod uczenia "
        "ze wzmocnieniem {cite}. Celem pracy jest sprawdzenie, czy agent uczony Q-learningiem przeciw graczowi losowemu "
        "nauczy się go pokonywać, oraz porównanie go z graczem losowym na tym samym miejscu."
    ),
    2: (
        "Q-learning aktualizuje wartość pary stanu i akcji w stronę nagrody powiększonej o zdyskontowaną najlepszą "
        "wartość następnego stanu {cite}. Strategia zachłanna z eksploracją pozwala odkrywać nowe ruchy w trakcie uczenia."
    ),
    3: (
        "Grę modeluje \\ref_ast{environment.py:TicTacToeEnv}, agent to \\ref_ast{qlearner.py:QLearningAgent} ze "
        "współczynnikiem uczenia \\ref_ast{params.py:ALPHA} i dyskontem \\ref_ast{params.py:GAMMA}. Uczenie prowadzi "
        "\\ref_ast{trainer.py:run_training} przez \\ref_ast{params.py:N_EPISODES} gier z graczem "
        "\\ref_ast{baseline.py:RandomAgent}, a nagroda przychodzi na końcu gry."
    ),
    4: (
        "Wyuczony agent wygrał \\ref_csv{results.csv:qlearning+win_rate:value} gier i przegrał "
        "\\ref_csv{results.csv:qlearning+loss_rate:value}, podczas gdy gracz losowy na jego miejscu wygrał "
        "\\ref_csv{results.csv:random+win_rate:value}.\n\n![Odsetek wygranych obu metod](figures/win_rate.png)"
    ),
    5: (
        "Teza się potwierdziła: Q-learning wygrywa z graczem losowym wyraźnie częściej "
        "(\\ref_csv{results.csv:qlearning+win_rate:value} wobec \\ref_csv{results.csv:random+win_rate:value}). Dalsze "
        "prace powinny objąć silniejszego przeciwnika."
    ),
}
ABSTRACT = {
    "pl": "Praca bada tabelaryczny Q-learning w grze w kółko i krzyżyk przeciw graczowi losowemu.",
    "en": "The thesis studies tabular Q-learning in tic-tac-toe against a random player.",
    "keywords_pl": ["Q-learning", "kółko i krzyżyk", "uczenie ze wzmocnieniem"],
    "keywords_en": ["Q-learning", "tic-tac-toe", "reinforcement learning"],
}

CRITIC_FINDING = {
    "where": "qlearner.py", "problem": "the interface keeps epsilon fixed although the parameters promise a decay",
    "fix": "declare the decay schedule of epsilon in QLearningAgent",
}
REDTEAM_FINDING = {
    "type": "edit_section", "where": "thesis.md#ch5",
    "problem": "The conclusions say 'clearly more often' without the draws, which the agent also turns into wins.",
    "fix": "Name the draw rate of both methods with their pointers.",
}

FITTED_MARKER = "# what the code returns now"
AUDIT_FINDING = {
    "type": "not_the_planned_method", "file": "baseline.py", "function": "act",
    "problem": "The plan reads as if the player shared one generator; act draws from its own.",
    "fix": "Draw from the generator the plan names.",
}
# The re-plan's answer to it (01 of 9.12: the interface changed, the auditor's finding stood against the old one).
AMENDED_INTERFACE = BASELINE.replace('"""One of `valid_actions`, chosen uniformly."""', '"""One of `valid_actions`, chosen uniformly by its own seeded generator."""')

SEQUENCES: dict[str, list[tuple[str, ...]]] = {
    "plan:experiment.py": [("entry_docstring_wrong_keyword",)],
    "plan:qlearner.py": [("interface_magic_default",)],
    "environment.py": [("coder_sets_attribute_on_one_path",)],
    "qlearner.py": [("coder_symbol_edit_breaks",)],
    "trainer.py": [("trainer_calls_opponent_wrong",)],
    "experiment.py": [("experiment_lacks_planned_constant",), ("experiment_counts_wrong_mark",)],
    # 01 of 9.12: a test fitted to the code, written after its module was verified (read with it, §LXVI.7)
    "tests/test_qlearner.py": [("tester_reads_private_attribute",), ("tester_fits_the_code",)],
    "tests/test_environment.py": [("tester_no_assertions",)],
    "thesis.md#ch1": [("writer_types_project_value",)],
    "thesis.md#ch2": [("writer_broken_json",), ("writer_front_matter",)],
    "thesis.md#ch3": [("writer_bad_pointer",)],
    "thesis.md#ch4": [("writer_invents_result_row", "writer_ambiguous_pointer")],
}
WHOLE_RUN = (
    "planner_unrunnable_plan",
    "outline_promises_with_keywords",
    "critic_blocks_once",
    "critic_never_satisfied",  # 01 of 29.11: the critic on the epsilon decay, accepted over it
    "module_critic_blocks_once",
    "second_module_critic_blocks",
    "redteam_flags_once",
    "reviewer_sends_back",
    "auditor_holds_against_old_plan",  # 01 of 9.12: an open finding against a plan a re-plan then changed (§LXVI.7)
)

MISTAKES = {
    # 01 of 29.11: three signatures of run_training; the plan's docstring called it with a name it does not take.
    "entry_docstring_wrong_keyword": m.docstring_adds("run_experiment", " Each training is `trainer.run_training(episodes=params.N_EPISODES, seed=seed)`."),
    "interface_magic_default": m.signature_replace("__init__", "seed: int", "seed: int = 42"),
    # 01 of 26.11 (`'Env' object has no attribute 'get_state_hash'`): an attribute the interface declares, set only
    # when a game is won; a draw raises where it is read (the experiment), and the class's module is to blame.
    "coder_sets_attribute_on_one_path": m.replace("        self.winner = 0\n", ""),
    # 01 of 29.11: "Symbol edits rejected: run_experiment: SyntaxError in new_code".
    "coder_symbol_edit_breaks": m.symbol_edit("QLearningAgent.update", "def update(self, state, action, reward, next_state, next_actions) -> None\n    pass\n"),
    "trainer_calls_opponent_wrong": m.whole(TRAINER_WRONG_CALL),
    "experiment_lacks_planned_constant": m.whole(EXPERIMENT_WITHOUT_CONSTANT),
    "experiment_counts_wrong_mark": m.whole(EXPERIMENT_WRONG_MARK),
    # 01 of 29.11: `agent._epsilon` read by a test. TEST_OUTSIDE_SPEC.
    "tester_reads_private_attribute": m.append(
        "\n\ndef test_the_table_starts_empty() -> None:\n    assert QLearningAgent(0.5, 0.9, 0.1, 1)._q == {}\n"
    ),
    # 01 of 9.12: a test fitted to the code; the auditor's `test_fits_code` went to the coder (§LXVI.7).
    "tester_fits_the_code": m.replace("    assert agent.greedy(state, [0, 4, 8]) == 4\n", f"    assert agent.greedy(state, [0, 4, 8]) == 4  {FITTED_MARKER}\n"),
    # 01 of 29.11: `test_x_wins_diagonal` called the game and asserted nothing. TEST_NO_ASSERTIONS.
    "tester_no_assertions": m.append(
        "\n\ndef test_x_wins_diagonal() -> None:\n    env = TicTacToeEnv()\n    env.reset()\n    for action in (0, 1, 4, 2, 8):\n        env.step(action)\n"
    ),
    "writer_types_project_value": m.chapter_appends(" W treningu agent rozegrał 3000 partii."),
    # 02 of 28.11: `\\begin{otherlanguage}{english}` pasted into a chapter; babel had no English and the PDF failed.
    "writer_front_matter": m.chapter_appends("\n\n\\begin{otherlanguage}{english}\nQ-learning is model-free.\n\\end{otherlanguage}"),
    "writer_bad_pointer": m.chapter_appends(" Eksplorację zmniejsza \\ref_ast{qlearner.py:QLearningAgent.epsilon_decay}."),
    # 01 of 26.11: the thesis compared with a minimax baseline the experiment did not run.
    "writer_invents_result_row": m.chapter_appends(" Przeciw graczowi minimax agent wygrał \\ref_csv{results.csv:minimax+win_rate:value} gier."),
    # 22.12: JSON with a slip inside; its first section was saved as the whole chapter.
    "writer_broken_json": m.broken_json("OCALAŁA_CZĘŚĆ"),
    # 22.12: a pointer that names a method and no metric took the first row of the method.
    "writer_ambiguous_pointer": m.chapter_appends(" Wynik agenta to \\ref_csv{results.csv:qlearning:value}."),
}

EVIDENCE = {
    "entry_docstring_wrong_keyword": [("module_problem", "experiment.py", "DOCSTRING_UNDECLARED [experiment.py]: the docstring calls `run_training` of trainer.py with episodes")],
    "interface_magic_default": [("module_problem", "qlearner.py", "MAGIC_NUMBER [qlearner.py]")],
    "coder_sets_attribute_on_one_path": [("failed_file", "environment.py", "has no attribute 'winner'")],
    "coder_symbol_edit_breaks": [("answer_rejected", "Symbol edits rejected")],
    "trainer_calls_opponent_wrong": [("failed_file", "trainer.py", "valid_actions")],
    "experiment_lacks_planned_constant": [("rejected", "API_MISSING [experiment.py]")],
    "experiment_counts_wrong_mark": [("verdict", "experiment.py", "is exactly 0 in every run")],
    "tester_reads_private_attribute": [("rejected", "TEST_OUTSIDE_SPEC [tests/test_qlearner.py]")],
    "tester_no_assertions": [("rejected", "TEST_NO_ASSERTIONS [tests/test_environment.py]")],
    # the finding names the test: its tester repairs it, not the coder of the module (fix 1 of §LXVI.2)
    "tester_fits_the_code": [("failed_file", "tests/test_qlearner.py", "test_fits_code"), ("failed_file", "tests/test_qlearner.py", '"failed_agent": "seed_tester"')],
    "writer_types_project_value": [("verdict", "thesis.md#ch1", "TYPED_PROJECT_NUMBER")],
    "writer_front_matter": [("verdict", "thesis.md#ch2", "FRONT_MATTER_IN_CHAPTER")],
    "writer_bad_pointer": [("verdict", "thesis.md#ch3", "epsilon_decay")],
    "writer_invents_result_row": [("verdict", "thesis.md#ch4", "minimax+win_rate")],
    "writer_broken_json": [("answer_rejected", "it is not valid JSON"), ("not_in_thesis", "OCALAŁA_CZĘŚĆ")],
    "writer_ambiguous_pointer": [("verdict", "thesis.md#ch4", "matches 3 rows with different values")],
}
EXPECTED_ROWS = {(method, metric) for method in ("qlearning", "random") for metric in METRICS}
EXPECTED_VALUES = {("qlearning", "win_rate"): 0.8989, ("random", "win_rate"): 0.5656}  # the cleaned project
LEFTOVERS = ("\\ref_", "otherlanguage", "epsilon_decay", "minimax", "3000 partii")

RECORDED_FLAWS = tuple(dict.fromkeys([*WHOLE_RUN, *(f for steps in SEQUENCES.values() for step in steps for f in step)]))
