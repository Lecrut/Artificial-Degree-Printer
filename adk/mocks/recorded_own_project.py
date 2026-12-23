"""A project the author uploaded, continued by a run (22.12): the project of benchmark 01 (`recorded_tictactoe.py`)
planned beside the author's old files, which share its names. The live run was rejected at planning because the import
of the planned `parameters.py` was read as the one of an old benchmark. Here the plan also keeps a module under
`benchmarks/`, the folder verification passed over, and the author brings an old table full of zeros."""

from __future__ import annotations

import re

from adk.mocks import mistakes as m
from adk.mocks import recorded_tictactoe as base


def _renamed(text: str) -> str:
    """The project of 01 with its parameters in `parameters.py` and its baseline in `benchmarks/baseline.py`."""
    text = re.sub(r"\bparams\b", "parameters", text)
    text = re.sub(r"(?<![\w/])baseline\.py", "benchmarks/baseline.py", text)
    return text.replace("from baseline import", "from benchmarks.baseline import")


def _renamed_files(files: dict[str, str]) -> dict[str, str]:
    return {_renamed(rel): _renamed(source) for rel, source in files.items()}


ENTRYPOINT, PLOTS, PARAMETERS = base.ENTRYPOINT, base.PLOTS, "parameters.py"
METRICS, CHAPTERS, ABSTRACT = base.METRICS, base.CHAPTERS, base.ABSTRACT
THESIS_STATEMENT, BASELINE_COMPARISON, BASELINE_SOURCE = base.THESIS_STATEMENT, base.BASELINE_COMPARISON, base.BASELINE_SOURCE
# The experiment counts with the author's code: a name their package re-exports, and a module of it.
AUTHOR_MODULES = ["gry/__init__.py", "gry/liczby.py"]
INTERFACES = _renamed_files(base.INTERFACES)
INTERFACES["experiment.py"] = INTERFACES["experiment.py"].replace(
    "import statistics\n\nimport parameters\nimport trainer\n", "\nimport parameters\nimport trainer\n",
).replace(
    "from environment import TicTacToeEnv\n", "from environment import TicTacToeEnv\nfrom gry import odchylenie\nfrom gry.liczby import srednia\n",
).replace("statistics.mean(", "srednia(").replace("statistics.stdev(", "odchylenie(")
CODE = dict(INTERFACES)
TESTS = _renamed_files(base.TESTS)
CHAPTER_TEXT = {number: _renamed(text) for number, text in base.CHAPTER_TEXT.items()}

# --- what the author uploads (`input/` of the experiment) ----------------------------------------------------------

OLD_PARAMETERS = "benchmarks/2025/code/parameters.py"
OLD_SIMULATION = "benchmarks/2025/code/simulation.py"
OLD_TABLE = "data/results_2025.csv"
EARLIER_RUN = "wyniki/stary_przebieg"
# Measured before the run, in the folder the harness keeps its own logs in; the author marks it as results.
MEASURED = "logs/2025/turniej.jsonl"
AUTHOR_MARKS = {"logs/2025": "results", "symulacje": "earlier_run"}
AUTHOR_FILES = {
    # A package as people write them: names re-exported, `Any`, two modules of one name, numbers in the code, imports of
    # its own. Judged like a plan it brought violations no planner could repair, and all it imports came along (22.12).
    "gry/__init__.py": '"""Gry."""\nfrom gry.liczby import odchylenie, srednia\n',
    "gry/liczby.py": '"""Statystyki."""\nimport statistics\nfrom typing import Any\n\nfrom gry.dane.pomoc import lista\nfrom gry.pomoc import skala\n\n\n'
    "def srednia(wartosci: Any) -> Any:\n    return statistics.mean(lista(wartosci)) * skala()\n\n\n"
    "def odchylenie(wartosci: Any) -> Any:\n    return statistics.stdev(lista(wartosci))\n",
    "gry/pomoc.py": "def skala(x: float = 1.0) -> float:\n    return x * 1.0\n",
    "gry/dane/pomoc.py": "from typing import Any\n\n\ndef lista(x: Any) -> Any:\n    return list(x)\n",
    "README.md": "# Gry planszowe\nStare symulacje z 2025 roku.\n",
    OLD_PARAMETERS: '"""Settings of the old simulation."""\nROUNDS: int = 10\n',
    # Runs only from its own folder: beside the planned `parameters.py` its import fails, and no gate may mind.
    OLD_SIMULATION: '"""The old simulation."""\nfrom parameters import ROUNDS\n\nTOTAL: int = ROUNDS * 2\n',
    # The same outside `benchmarks/`, and a script that needs an argument: the final gate judged both (22.12).
    "symulacje/parameters.py": '"""Settings."""\nROUNDS: int = 10\n',
    "symulacje/gra.py": '"""A game."""\nfrom parameters import ROUNDS\n\nHALF: int = ROUNDS // 2\n',
    "symulacje/make_gif.py": '"""Draws a film."""\nimport sys\n\nOUT = sys.argv[1]\n',
    # A run of this harness left in the project: its code is no code of the project.
    f"{EARLIER_RUN}/academic_blueprint.json": '{"thesis_title": "Stara praca"}',
    f"{EARLIER_RUN}/code/parameters.py": '"""Old settings."""\nALPHA: float = 0.5\n',
    MEASURED: '{"gracz": "stary", "wygrane": 7}\n',
    OLD_TABLE: "method,metric,value,std_dev,n_runs\nold,errors,0.0,0.0,5\n",
}

# --- where each mistake is made, in order -------------------------------------------------------------------------

SEQUENCES: dict[str, list[tuple[str, ...]]] = {
    "benchmarks/baseline.py": [("coder_fails_on_import",)],
    "plots.py": [("plots_save_no_image",)],
    "thesis.md#ch4": [("writer_ambiguous_pointer",)],
}
WHOLE_RUN = ("planner_ignores_project", "planner_ignores_results", "reviewer_sends_back")

MISTAKES = {
    # Its tests come after it, so only the import check can see it, and that passed over `benchmarks/`: `verified`.
    "coder_fails_on_import": m.append('\n\nDEFAULT_SEED: int = int("seed")\n'),
    # Until 22.12 a chart with invented bars was drawn over a broken figure when the PDF was compiled.
    "plots_save_no_image": m.replace(
        "    figure.savefig(os.path.join(FIGURES_DIR, FIGURE_FILE), dpi=FIGURE_DPI)\n",
        '    with open(os.path.join(FIGURES_DIR, FIGURE_FILE), "w", encoding="utf-8") as handle:\n'
        '        handle.write(f"win rate, {FIGURE_DPI} dpi")\n',
    ),
    "writer_ambiguous_pointer": base.MISTAKES["writer_ambiguous_pointer"],
}

EVIDENCE = {
    "coder_fails_on_import": [("verdict", "benchmarks/baseline.py", "DEFAULT_SEED")],
    "plots_save_no_image": [("failed_file", "plots.py", "it drew no valid image: figures/win_rate.png")],
    "writer_ambiguous_pointer": base.EVIDENCE["writer_ambiguous_pointer"],
}
EXPECTED_ROWS, EXPECTED_VALUES = base.EXPECTED_ROWS, base.EXPECTED_VALUES
LEFTOVERS = ("\\ref_", "qlearning:value")

RECORDED_FLAWS = tuple(dict.fromkeys([*WHOLE_RUN, *(f for steps in SEQUENCES.values() for step in steps for f in step)]))
