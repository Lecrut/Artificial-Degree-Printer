"""The project of benchmark 03 (Weighted A* against Dijkstra) as the agents built it in the live run of 2026-11-29,
cleaned so that it works, and the mistakes they made on the way (27.-29.11, all four benchmarks), each as the
answer that made it. The simulated agents of `recorded.py` answer from here; the harness never sees this module.

A mistake is bound to a place (a module, a test file, a chapter, the interface of a module) and made by the next
answers for that place in order (`SEQUENCES`); every later answer there is the clean one. Each comment says where
the mistake was seen and which check of the harness has to catch it."""

from __future__ import annotations

from adk.mocks import mistakes as m
from adk.mocks.level_rows import LEVEL_ROWS

# --- the plan -----------------------------------------------------------------------------------------------------

ENTRYPOINT = "experiment.py:run_experiment"
PLOTS = "figures.py:plot_results"
PARAMETERS = "metrics.py"
METRICS = ["expansions", "path_cost", "optimality_gap"]
THESIS_STATEMENT = (
    "Zwiększenie wagi heurystyki oktylowej w algorytmie A* zmniejsza liczbę rozwiniętych węzłów względem algorytmu "
    "Dijkstry kosztem umiarkowanego wzrostu kosztu ścieżki."
)
BASELINE_COMPARISON = "Algorytm Dijkstry na tych samych siatkach i parach start-cel jako punkt odniesienia."
BASELINE_SOURCE = "none: the starting core.py already implements Dijkstra, the baseline is that code"  # as on 29.11
CHAPTERS = [  # (title, role) of the planned chapters, as the planner of 29.11 declared them
    ("Wprowadzenie", "introduction"),
    ("Tło teoretyczne", "literature"),
    ("Metodologia", "method"),
    ("Wyniki eksperymentu", "experiments"),
    ("Wnioski", "conclusions"),
]

CONFIG = "SEED = 42\nGRID_SIZE = 32\nOBSTACLE_DENSITY = 0.22\n"  # the starting file of the benchmark, kept as it is

CORE = '''"""Grid generation and the baseline Dijkstra search on 8-connected grids."""
import heapq
import math
import random

import config

STRAIGHT_COST: float = 1.0
DIAGONAL_COST: float = math.sqrt(2.0)


def generate_obstacle_grid(size: int = config.GRID_SIZE, density: float = config.OBSTACLE_DENSITY, seed: int = config.SEED) -> list[list[int]]:
    """A seeded size x size grid in which 1 is an obstacle and 0 a free cell; the top row and the right column are
    kept free, so a path from the top-left to the bottom-right corner always exists."""
    rng = random.Random(seed)
    grid = [[1 if rng.random() < density else 0 for _ in range(size)] for _ in range(size)]
    for i in range(size):
        grid[0][i] = 0
        grid[i][size - 1] = 0
    return grid


def search_grid(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int]) -> tuple[float, int]:
    """Dijkstra search: (path cost, expanded nodes). A straight step costs STRAIGHT_COST, a diagonal one
    DIAGONAL_COST; an unreachable goal gives (inf, expanded nodes)."""
    n = len(grid)
    queue: list[tuple[float, tuple[int, int]]] = [(0.0, start)]
    dist: dict[tuple[int, int], float] = {start: 0.0}
    visited: set[tuple[int, int]] = set()
    expanded = 0
    steps = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]
    while queue:
        d, current = heapq.heappop(queue)
        if current in visited:
            continue
        visited.add(current)
        expanded += 1
        if current == goal:
            return d, expanded
        for dr, dc in steps:
            nr, nc = current[0] + dr, current[1] + dc
            if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0:
                cost = d + (DIAGONAL_COST if dr and dc else STRAIGHT_COST)
                if cost < dist.get((nr, nc), math.inf):
                    dist[(nr, nc)] = cost
                    heapq.heappush(queue, (cost, (nr, nc)))
    return math.inf, expanded
'''

WEIGHTED_A_STAR = '''"""Weighted A* with the octile heuristic on 8-connected grids."""
import heapq
import math

COST_STRAIGHT: float = 1.0
COST_DIAGONAL: float = math.sqrt(2.0)


def _octile(a: tuple[int, int], b: tuple[int, int]) -> float:
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
    return max(dx, dy) + (COST_DIAGONAL - COST_STRAIGHT) * min(dx, dy)


def search_weighted_astar(grid: list[list[int]], start: tuple[int, int], goal: tuple[int, int], weight: float) -> tuple[float, int]:
    """Weighted A*: nodes are taken in the order of f(n) = g(n) + weight * h(n), h the octile distance to the goal.
    Returns (path cost, expanded nodes); start equal to goal gives (0.0, 1), an unreachable goal (inf, expanded)."""
    if start == goal:
        return 0.0, 1
    rows, cols = len(grid), len(grid[0]) if grid else 0
    queue: list[tuple[float, int, tuple[int, int]]] = [(weight * _octile(start, goal), 0, start)]
    g_score: dict[tuple[int, int], float] = {start: 0.0}
    closed: set[tuple[int, int]] = set()
    expanded, counter = 0, 0
    steps = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]
    while queue:
        _f, _tie, current = heapq.heappop(queue)
        if current in closed:
            continue
        closed.add(current)
        expanded += 1
        if current == goal:
            return g_score[current], expanded
        for dr, dc in steps:
            nr, nc = current[0] + dr, current[1] + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                cost = g_score[current] + (COST_DIAGONAL if dr and dc else COST_STRAIGHT)
                if cost < g_score.get((nr, nc), math.inf):
                    g_score[(nr, nc)] = cost
                    counter += 1
                    heapq.heappush(queue, (cost + weight * _octile((nr, nc), goal), counter, (nr, nc)))
    return math.inf, expanded
'''

METRICS_MODULE = '''"""Research parameters of the comparison (the weights, the repetitions) and the optimality gap."""
TEST_WEIGHTS: list[float] = [1.5, 2.0, 3.0, 5.0]
REPETITIONS_PER_WEIGHT: int = 20
PERCENT: float = 100.0
OBSTACLE_DENSITY_LEVELS: list[float] = [0.0, 0.2, 0.4]
SMOKE_OVERRIDES: dict = {}
LABELS: dict[str, str] = {"expansions": "Expanded nodes", "path_cost": "Path cost", "optimality_gap": "Optimality gap"}


def compute_optimality_gap(path_cost: float, baseline_cost: float) -> float:
    """How much more a path costs than the optimal baseline, in percent: (path_cost - baseline_cost) / baseline_cost
    * PERCENT; 0.0 when baseline_cost is 0."""
    if baseline_cost == 0:
        return 0.0
    return (path_cost - baseline_cost) / baseline_cost * PERCENT
'''

_EXPERIMENT_HEAD = '''"""Runs Dijkstra and Weighted A* on the same seeded grids and writes results.csv."""
import csv
import statistics

import config
import core
import metrics
import weighted_a_star

RESULTS_FILE: str = "results.csv"
BASELINE: str = "dijkstra"


def _row(method: str, metric: str, values: list[float]) -> dict[str, object]:
    spread = statistics.stdev(values) if len(values) > 1 else 0.0
    return {"method": method, "metric": metric, "value": statistics.mean(values), "std_dev": spread, "n_runs": len(values)}


def _write(rows: list[dict[str, object]]) -> None:
    with open(RESULTS_FILE, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["method", "metric", "value", "std_dev", "n_runs"])
        writer.writeheader()
        writer.writerows(rows)
    _add_level_rows(metrics.OBSTACLE_DENSITY_LEVELS, "obstacle_density")
''' + LEVEL_ROWS.rstrip('\n') + '''


def run_experiment() -> None:
    """For `metrics.REPETITIONS_PER_WEIGHT` seeded grids (seed `config.SEED` plus the repetition) runs the Dijkstra
    baseline once and Weighted A* for every weight of `metrics.TEST_WEIGHTS`, and writes `results.csv` with one row
    per method and metric, the repetitions aggregated (mean, std_dev, n_runs). Method `dijkstra` has the rows
    `expansions` and `path_cost`; every weight, method `astar_w<weight>`, has `expansions`, `path_cost` and
    `optimality_gap` (`metrics.compute_optimality_gap` against Dijkstra's cost on the same grid), and a row per level of
    `metrics.OBSTACLE_DENSITY_LEVELS`."""
'''

EXPERIMENT = _EXPERIMENT_HEAD + '''    start, goal = (0, 0), (config.GRID_SIZE - 1, config.GRID_SIZE - 1)
    base: dict[str, list[float]] = {"expansions": [], "path_cost": []}
    runs: dict[float, dict[str, list[float]]] = {w: {"expansions": [], "path_cost": [], "optimality_gap": []} for w in metrics.TEST_WEIGHTS}
    for rep in range(metrics.REPETITIONS_PER_WEIGHT):
        grid = core.generate_obstacle_grid(seed=config.SEED + rep)
        base_cost, base_expanded = core.search_grid(grid, start, goal)
        base["expansions"].append(base_expanded)
        base["path_cost"].append(base_cost)
        for weight in metrics.TEST_WEIGHTS:
            cost, expanded = weighted_a_star.search_weighted_astar(grid, start, goal, weight)
            runs[weight]["expansions"].append(expanded)
            runs[weight]["path_cost"].append(cost)
            runs[weight]["optimality_gap"].append(metrics.compute_optimality_gap(cost, base_cost))
    rows = [_row(BASELINE, metric, values) for metric, values in base.items()]
    rows += [_row(f"astar_w{weight:g}", metric, values) for weight, by_metric in runs.items() for metric, values in by_metric.items()]
    _write(rows)
'''

# 01 of 29.11: `run_experiment` called `run_training(n_episodes=...)`, which the redesign had removed, caught the
# TypeError, printed it and wrote the header alone; results.csv and the results chapter were `verified`.
# Caught by: DATA_FAILED (results.csv without a row of a declared metric), the task of the entrypoint fails.
EXPERIMENT_SWALLOWS_ERRORS = _EXPERIMENT_HEAD + '''    start, goal = (0, 0), (config.GRID_SIZE - 1, config.GRID_SIZE - 1)
    rows: list[dict[str, object]] = []
    for weight in metrics.TEST_WEIGHTS:
        try:
            values = []
            for rep in range(metrics.REPETITIONS_PER_WEIGHT):
                grid = core.generate_obstacle_grid(seed=config.SEED + rep)
                cost, expanded = weighted_a_star.search_weighted_astar(grid, start, goal, weight=weight, heuristic="octile")
                values.append(expanded)
            rows.append(_row(f"astar_w{weight:g}", "expansions", values))
        except Exception as error:
            print(f"Error during the runs for weight {weight}: {error}")
    _write(rows)
'''

# 03 of 29.11: the plan said to run Dijkstra for every weight; the entrypoint wrote its row once per weight and the
# results contract refused the file nine times. Since §LXXII the harness averages the repeated rows itself
# (RESULTS_NORMALIZED); the run is not refused.
EXPERIMENT_DUPLICATE_ROWS = _EXPERIMENT_HEAD + '''    start, goal = (0, 0), (config.GRID_SIZE - 1, config.GRID_SIZE - 1)
    rows: list[dict[str, object]] = []
    for weight in metrics.TEST_WEIGHTS:
        found: dict[str, list[float]] = {"expansions": [], "path_cost": [], "optimality_gap": []}
        base: dict[str, list[float]] = {"expansions": [], "path_cost": []}
        for rep in range(metrics.REPETITIONS_PER_WEIGHT):
            grid = core.generate_obstacle_grid(seed=config.SEED + rep)
            base_cost, base_expanded = core.search_grid(grid, start, goal)
            cost, expanded = weighted_a_star.search_weighted_astar(grid, start, goal, weight)
            base["expansions"].append(base_expanded)
            base["path_cost"].append(base_cost)
            found["expansions"].append(expanded)
            found["path_cost"].append(cost)
            found["optimality_gap"].append(metrics.compute_optimality_gap(cost, base_cost))
        rows += [_row(f"astar_w{weight:g}", metric, values) for metric, values in found.items()]
        rows += [_row(BASELINE, metric, values) for metric, values in base.items()]
    _write(rows)
'''

FIGURES = '''"""Figures of the comparison, drawn from results.csv."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

FIGURES_DIR: str = "figures"
FIGURE_FILE: str = "expansions_vs_cost.png"
FIGURE_DPI: int = 150


def plot_results() -> None:
    """Reads results.csv and saves figures/expansions_vs_cost.png: the mean expansions (x) against the mean path
    cost (y) of every method, the spread as error bars."""
    table = pd.read_csv("results.csv")
    table = table[table["setting"].isna()]  # the aggregate rows, not those of each level
    wide = table.pivot(index="method", columns="metric", values="value")
    spread = table.pivot(index="method", columns="metric", values="std_dev")
    figure, axes = plt.subplots()
    axes.errorbar(wide["expansions"], wide["path_cost"], xerr=spread["expansions"], yerr=spread["path_cost"], fmt="o")
    for method, row in wide.iterrows():
        axes.annotate(str(method).replace("_", " "), (row["expansions"], row["path_cost"]))
    axes.set_xlabel("expanded nodes")
    axes.set_ylabel("path cost")
    os.makedirs(FIGURES_DIR, exist_ok=True)
    figure.savefig(os.path.join(FIGURES_DIR, FIGURE_FILE), dpi=FIGURE_DPI)
    plt.close(figure)
'''

# 01 of 29.11: the figures read a column results.csv does not have and raised when the harness ran them after the
# experiment. Caught by: DATA_FAILED and a failed verdict on figures.py, repaired by its author.
FIGURES_RAISING = FIGURES.replace('wide["expansions"], wide["path_cost"]', 'wide["grid_size"], wide["path_cost"]')

INTERFACES = {
    "config.py": CONFIG, "core.py": CORE, "weighted_a_star.py": WEIGHTED_A_STAR, "metrics.py": METRICS_MODULE,
    "experiment.py": EXPERIMENT, "figures.py": FIGURES,
}
CODE = dict(INTERFACES)

# --- tests (the testers of 29.11, the asserts on values kept) -----------------------------------------------------

TESTS = {
    "tests/test_core.py": '''from core import DIAGONAL_COST, STRAIGHT_COST, generate_obstacle_grid, search_grid


def test_the_grid_is_seeded_and_keeps_its_free_border() -> None:
    grid = generate_obstacle_grid(size=10, density=0.5, seed=123)
    assert grid == generate_obstacle_grid(size=10, density=0.5, seed=123)
    assert all(cell == 0 for cell in grid[0]) and all(row[9] == 0 for row in grid)


def test_dijkstra_finds_the_straight_and_the_diagonal_cost() -> None:
    free = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    assert search_grid(free, (0, 0), (0, 2))[0] == 2 * STRAIGHT_COST
    assert search_grid(free, (0, 0), (2, 2))[0] == 2 * DIAGONAL_COST


def test_an_unreachable_goal_costs_infinity() -> None:
    walled = [[0, 1, 0], [0, 1, 0], [0, 1, 0]]
    cost, expanded = search_grid(walled, (0, 0), (0, 2))
    assert cost == float("inf") and expanded == 3
''',
    "tests/test_weighted_a_star.py": '''import math

from weighted_a_star import search_weighted_astar


def test_start_equal_to_goal_costs_nothing() -> None:
    assert search_weighted_astar([[0, 0], [0, 0]], (0, 0), (0, 0), 1.5) == (0.0, 1)


def test_the_cost_around_an_obstacle() -> None:
    grid = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
    cost, expanded = search_weighted_astar(grid, (0, 0), (2, 2), 1.5)
    assert math.isclose(cost, 2 + math.sqrt(2)) and expanded > 1


def test_no_path_gives_infinity() -> None:
    cost, _expanded = search_weighted_astar([[0, 1, 0], [0, 1, 0]], (0, 0), (0, 2), 1.0)
    assert math.isinf(cost)
''',
    "tests/test_metrics.py": '''import pytest

from metrics import PERCENT, compute_optimality_gap


def test_the_gap_is_the_relative_cost_increase_in_percent() -> None:
    assert compute_optimality_gap(20.0, 10.0) == pytest.approx(PERCENT)
    assert compute_optimality_gap(8.0, 10.0) == pytest.approx(-0.2 * PERCENT)


def test_a_zero_baseline_gives_no_gap() -> None:
    assert compute_optimality_gap(10.0, 0.0) == 0.0
''',
}

# 01 of 29.11 (4x TEST_NO_ASSERTIONS): a test that only calls the function. Caught by: the write gate.
TEST_WITHOUT_ASSERT = "\n\ndef test_the_gap_runs() -> None:\n    compute_optimality_gap(12.0, 10.0)\n"

# 02 of 29.11 (TEST_VACUOUS): tests of types and lengths only; an implementation returning zeros passes them.
# Caught by: the write gate (the tests run against a neutralized copy of the module).
TESTS_VACUOUS = '''from weighted_a_star import search_weighted_astar


def test_the_result_is_a_pair() -> None:
    result = search_weighted_astar([[0, 0], [0, 0]], (0, 0), (0, 1), 1.0)
    assert isinstance(result, tuple) and len(result) == 2


def test_the_expansions_are_an_int() -> None:
    assert isinstance(search_weighted_astar([[0, 0], [0, 0]], (0, 0), (1, 1), 2.0)[1], int)
'''

# --- chapters --------------------------------------------------------------------------------------------------
# `{cite}` is replaced by the first citation keys the writer may use; the text types no project value.

CHAPTER_TEXT = {
    1: (
        "Wyszukiwanie najkrótszej ścieżki na siatce z przeszkodami jest podstawowym problemem planowania ruchu "
        "{cite}. Algorytm Dijkstry gwarantuje ścieżkę optymalną, lecz rozwija bardzo wiele węzłów; algorytm A* z "
        "heurystyką oktylową kieruje przeszukiwanie ku celowi, a waga heurystyki pozwala wymienić optymalność na "
        "szybkość. Celem pracy jest zmierzenie tej wymiany na losowych siatkach. Teza: zwiększenie wagi heurystyki "
        "zmniejsza liczbę rozwiniętych węzłów kosztem umiarkowanego wzrostu kosztu ścieżki."
    ),
    2: (
        "Algorytm Dijkstry rozwija węzły w kolejności rosnącego kosztu dojścia {cite}. A* dodaje do kosztu dojścia "
        "oszacowanie odległości do celu; heurystyka dopuszczalna zachowuje optymalność, a pomnożenie jej przez wagę "
        "większą od jedności daje rozwiązanie co najwyżej tyle razy droższe od optymalnego. Na siatce, w której "
        "dozwolone są ruchy po przekątnej, dokładną odległością bez przeszkód jest metryka oktylowa."
    ),
    3: (
        "Siatki o boku \\ref_ast{config.py:GRID_SIZE} i gęstości przeszkód \\ref_ast{config.py:OBSTACLE_DENSITY} "
        "tworzy funkcja \\ref_ast{core.py:generate_obstacle_grid}, która zostawia wolny górny wiersz i prawą kolumnę, "
        "więc cel jest zawsze osiągalny. Punkt odniesienia to \\ref_ast{core.py:search_grid}, a metoda badana to "
        "\\ref_ast{weighted_a_star.py:search_weighted_astar}. Dla każdej z wag \\ref_ast{metrics.py:TEST_WEIGHTS} "
        "wykonano \\ref_ast{metrics.py:REPETITIONS_PER_WEIGHT} powtórzeń na tych samych siatkach, a lukę optymalności "
        "liczy \\ref_ast{metrics.py:compute_optimality_gap}."
    ),
    4: (
        "Algorytm Dijkstry rozwinął średnio \\ref_csv{results.csv:dijkstra+expansions:value} węzłów przy koszcie "
        "ścieżki \\ref_csv{results.csv:dijkstra+path_cost:value}. Ważony A* z najmniejszą wagą rozwinął "
        "\\ref_csv{results.csv:astar_w1.5+expansions:value} węzłów z luką optymalności "
        "\\ref_csv{results.csv:astar_w1.5+optimality_gap:value} procent, a z największą "
        "\\ref_csv{results.csv:astar_w5+expansions:value} węzłów z luką "
        "\\ref_csv{results.csv:astar_w5+optimality_gap:value} procent.\n\n"
        "![Rozwinięte węzły a koszt ścieżki dla każdej metody](figures/expansions_vs_cost.png)"
    ),
    5: (
        "Teza się potwierdziła: ważony A* rozwija wielokrotnie mniej węzłów niż algorytm Dijkstry "
        "(\\ref_csv{results.csv:astar_w5+expansions:value} wobec \\ref_csv{results.csv:dijkstra+expansions:value}), "
        "a luka optymalności rośnie z wagą do \\ref_csv{results.csv:astar_w5+optimality_gap:value} procent. "
        "Ograniczeniem badania są losowe siatki jednego rozmiaru; dalsze prace powinny objąć mapy rzeczywiste."
    ),
}
ABSTRACT = {
    "pl": "Praca porównuje ważony algorytm A* z heurystyką oktylową z algorytmem Dijkstry na losowych siatkach.",
    "en": "The thesis compares weighted A* with the octile heuristic against Dijkstra's algorithm on random grids.",
    "keywords_pl": ["A*", "algorytm Dijkstry", "heurystyka oktylowa"],
    "keywords_en": ["A*", "Dijkstra's algorithm", "octile heuristic"],
}

# 03 of 29.11: the plan's docstring named a method `weighted_astar` the experiment never wrote; a writer citing it
# points at no row. Caught by: the pointer check (no such row in results.csv), repaired by the writer.
INVENTED_ROW = r" Ważony A* rozwija przy tym \ref_csv{results.csv:weighted_astar+expansions:value} węzłów."
# 02 and 03 of 29.11 (UNKNOWN_CITATIONS_DROPPED): a key that is in no bibliography. Caught by: the write of the chapter.
UNKNOWN_CITATION = " Podobne wnioski przedstawiono w \\cite{nowak2031imagined}."
# 01 of 26.11 and the old fixture: a symbol the code does not have. Caught by: the pointer check, fast repair.
MISSING_SYMBOL = " Heurystykę liczy \\ref_ast{weighted_a_star.py:octile_heuristic}."
# 02 of 28.11 ("próg 3.0" instead of the constant): a project value typed into the text. Caught by: TYPED_PROJECT_NUMBER.
TYPED_VALUE = " Badano wagi 1.5, 2.0, 3.0 oraz 5.0."
# 02 of 28.11: the writer pasted template LaTeX into the conclusions; the PDF failed three times.
# Caught by: FRONT_MATTER_IN_CHAPTER.
FRONT_MATTER = "\\begin{abstract}\nPraca porównuje ważony A* z algorytmem Dijkstry.\n\\end{abstract}\n\n"
# 04 of 30.11 (`\mu = \ref_ast{…}`): a math command in prose stopped the PDF after the chapter passed.
# Caught by: the harness sets it in math mode when the text is saved (`text_autofix`, §LXXIII.2); no repair call.
MATH_OUTSIDE_DOLLAR = " Dla wagi \\omega równej jeden heurystyka oktylowa pozostaje dopuszczalna."
# 04 of 30.11: a paper's chapter as `IV. …`; it was no chapter and chapter 5 was sorted before it.
# Caught by: the write gate numbers it as the planned chapter 4.
ROMAN_HEADING = "IV. Wyniki eksperymentu"
# 03 of 30.11 (`Q2_PDF`): a blind repair returned the whole document as LaTeX and 11 chapters were lost.
# Caught by: the write gate refuses a rewrite of the thesis that drops chapters.
WHOLE_DOCUMENT = (
    "\\title{Ważony A* na siatkach}\n\\IEEEpeerreviewmaketitle\n\\begin{abstract}\nPorównanie.\n\\end{abstract}\n"
    "\\section{Wprowadzenie}\nTekst.\n"
)

# --- where each mistake is made, in order -------------------------------------------------------------------------

SEQUENCES: dict[str, list[tuple[str, ...]]] = {
    # planning: the interface of the entrypoint's module (one answer can carry two mistakes)
    "plan:experiment.py": [("module_misses_promise", "entry_docstring_undeclared")],
    "plan:weighted_a_star.py": [("interface_magic_default",)],
    # building
    "core.py": [("coder_syntax_error",)],
    "weighted_a_star.py": [("coder_imports_outside_spec",)],
    "experiment.py": [("experiment_swallows_errors", "coder_writes_test_file"), ("experiment_duplicate_rows", "experiment_conditions_as_columns")],
    "figures.py": [("plot_run_fails",)],
    "metrics.py": [("coder_bug_only_results_show",)],
    "tests/test_metrics.py": [("tester_no_assertions",)],
    "tests/test_weighted_a_star.py": [("tester_vacuous",)],
    "tests/test_core.py": [("tester_uses_undeclared_name",)],
    "thesis.md#ch1": [("writer_invents_result_row",), ("writer_heading_marks",)],
    "thesis.md#ch2": [("writer_unknown_citation",)],
    "thesis.md#ch3": [("writer_bad_pointer",), ("writer_math_outside_dollar",)],
    "thesis.md#ch4": [("writer_types_project_value",), ("writer_roman_heading",)],
    "thesis.md#ch5": [("writer_front_matter",), ("writer_rewrites_whole_thesis",)],
}

# Mistakes made by an agent as a whole, not at one place (handled in `recorded.py`, as in `agents.py`).
WHOLE_RUN = (
    "planner_unrunnable_plan",  # the first outline has a module the experiment never reaches
    "outline_promises_with_keywords",  # `class X: <Class>` promises (02 of 22.11)
    "critic_blocks_once",  # the main critic blocks the outline once
    "critic_never_satisfied",  # 29.11 (3x per run): the main critic keeps blocking a module; accepted over it
    "module_critic_blocks_once",  # the critic of the first module designed blocks
    "second_module_critic_blocks",  # and of a second one: a pattern, the planner learns a rule
    "redteam_flags_once",  # 28.11: the red team finds a chapter that claims too much; heard in the review
    "reviewer_sends_back",  # the final reviewer sends the conclusions back once
    "reviewer_finds_code_bug",  # 02 of 9.12: the code changed after the run; results stale, not the writer's fault (§LXVI.7)
)
REVIEW_CODE_BUG = {
    "type": "code_bug", "where": "metrics.py", "problem": "The gaps of the heavier weights cannot be that small.",
    "fix": "Compute the gap from the costs the run measured.", "severity": "blocking", "blocking_kind": "method_error",
}

# The main critic's objection it keeps in every round of the first planning (29.11: three plans accepted over it).
CRITIC_FINDING = {
    "where": "weighted_a_star.py", "problem": "the interface does not say whether the weight may be below 1",
    "fix": "state the allowed range of the weight in the docstring of search_weighted_astar",
}
# 02 of 28.11: the red team found the thesis claiming more than the results; heard in the next review.
REDTEAM_FINDING = {
    "type": "edit_section", "where": "thesis.md#ch5",
    "problem": "The conclusions call the reduction of expansions 'many times' without naming the ratio.",
    "fix": "State the ratio of the expansions with the pointers of both methods.",
}

MISTAKES = {
    # 02 of 22.11: the promised function came private. Caught by: the module's own check (the outline's promise).
    "module_misses_promise": m.private_function("run_experiment"),
    # 02 of 29.11: the docstring spelled out a parameter the parameters module does not declare. DOCSTRING_UNDECLARED.
    "entry_docstring_undeclared": m.docstring_adds("run_experiment", " Every weight is run `metrics.N_RUNS` times."),
    # 03 of 29.11: a default that is a number of the research. MAGIC_NUMBER in the plan.
    "interface_magic_default": m.signature_replace("search_weighted_astar", "weight: float", "weight: float = 1.5"),
    # 02 of 29.11: "Code does not parse". Caught by: the write gate.
    "coder_syntax_error": m.replace("-> tuple[float, int]:", "-> tuple[float, int]"),
    # 02 of 29.11 (13x): a constant the producer does not declare. IMPORT_OUTSIDE_SPEC.
    "coder_imports_outside_spec": m.replace("import heapq\n", "import heapq\n\nfrom metrics import HEURISTIC_EPSILON  # noqa: F401\n"),
    "experiment_swallows_errors": m.whole(EXPERIMENT_SWALLOWS_ERRORS),
    "experiment_duplicate_rows": m.whole(EXPERIMENT_DUPLICATE_ROWS),
    # 03 of 30.11 (T8): the varied condition as a column of its own. Since §LXXII the harness moves it into `setting`
    # (RESULTS_NORMALIZED).
    "experiment_conditions_as_columns": m.replace(
        'fieldnames=["method", "metric", "value", "std_dev", "n_runs"]', 'fieldnames=["method", "metric", "value", "std_dev", "n_runs", "grid_size"]'
    ),
    # 01 and 02 of 29.11: the coder brought its own test of the module. CODER_TEST_WRITE_SKIPPED.
    "coder_writes_test_file": m.with_extra_file(
        "tests/test_experiment.py", "from experiment import run_experiment\n\n\ndef test_it_runs() -> None:\n    assert run_experiment() is None\n"
    ),
    "plot_run_fails": m.whole(FIGURES_RAISING),
    "tester_no_assertions": m.append(TEST_WITHOUT_ASSERT),
    "tester_vacuous": m.whole(TESTS_VACUOUS),
    "tester_uses_undeclared_name": m.prepend("from core import octile_heuristic  # noqa: F401\n"),
    "writer_invents_result_row": m.chapter_appends(INVENTED_ROW),
    # 03 of 1.12: `### III. Methodology` was appended as `## ### III. Methodology`; the PDF failed on
    # `\section{\subsection{...}}`. Caught by: the write gate places it as its planned chapter.
    "writer_heading_marks": m.chapter_title_prefixed("### "),
    "writer_unknown_citation": m.chapter_appends(UNKNOWN_CITATION),
    "writer_bad_pointer": m.chapter_appends(MISSING_SYMBOL),
    "writer_types_project_value": m.chapter_appends(TYPED_VALUE),
    "writer_front_matter": m.chapter_prepends(FRONT_MATTER),
    "writer_math_outside_dollar": m.chapter_appends(MATH_OUTSIDE_DOLLAR),
    "writer_roman_heading": m.chapter_titled(ROMAN_HEADING),
    "writer_rewrites_whole_thesis": m.whole_document(WHOLE_DOCUMENT),
    # A stand-in for a defect only the results show (the tests pass): the version the reviewer sends back, so that its
    # repair changes the code the experiment ran (§LXVI.7).
    "coder_bug_only_results_show": m.replace("    if baseline_cost == 0:\n", "    if baseline_cost == 0:  # the run's own costs are not checked here\n"),
}

# The evidence that the harness caught each mistake where it belongs (read by tests/e2e/test_story_a_recorded_run.py).
EVIDENCE = {
    "entry_docstring_undeclared": [("module_problem", "experiment.py", "DOCSTRING_UNDECLARED [experiment.py]: the docstring uses `metrics.N_RUNS`")],
    "interface_magic_default": [("module_problem", "weighted_a_star.py", "MAGIC_NUMBER [weighted_a_star.py]")],
    "coder_syntax_error": [("answer_rejected", "does not parse")],
    "coder_imports_outside_spec": [("rejected", "IMPORT_OUTSIDE_SPEC [weighted_a_star.py]: imports HEURISTIC_EPSILON")],
    "tester_no_assertions": [("rejected", "TEST_NO_ASSERTIONS [tests/test_metrics.py]")],
    "tester_vacuous": [("rejected", "TEST_VACUOUS [tests/test_weighted_a_star.py]")],
    "tester_uses_undeclared_name": [("rejected", "IMPORT_OUTSIDE_SPEC [tests/test_core.py]")],
    # an agent created by evolution writes the module: its test of it is skipped, never absorbed into H
    "coder_writes_test_file": [("event", "CODER_TEST_WRITE_SKIPPED", "tests/test_experiment.py"), ("absent", "tests/test_experiment.py")],
    "experiment_swallows_errors": [("verdict", "experiment.py", "has no row for the declared metric(s) expansions, path_cost, optimality_gap")],
    "experiment_duplicate_rows": [("event", "RESULTS_NORMALIZED", "several rows: averaged")],
    "experiment_conditions_as_columns": [("event", "RESULTS_NORMALIZED", "the columns grid_size are conditions")],
    "plot_run_fails": [("data_failed", "grid_size"), ("failed_file", "figures.py", "KeyError")],
    # each at the task of its own chapter, not first at the defense
    "writer_invents_result_row": [("verdict", "thesis.md#ch1", "weighted_astar+expansions")],
    "writer_heading_marks": [("not_in_thesis", "## #")],
    "writer_unknown_citation": [("event", "UNKNOWN_CITATIONS_DROPPED", "nowak2031imagined")],
    "writer_bad_pointer": [("verdict", "thesis.md#ch3", "octile_heuristic")],
    "writer_types_project_value": [("verdict", "thesis.md#ch4", "TYPED_PROJECT_NUMBER")],
    "writer_front_matter": [("verdict", "thesis.md#ch5", "FRONT_MATTER_IN_CHAPTER")],
    "writer_math_outside_dollar": [("event", "TEXT_AUTOFIXED", "math \\\\omega"), ("no_verdict", "thesis.md#ch3", "Math command outside math mode")],
    "writer_roman_heading": [("not_in_thesis", "## IV.")],
    "writer_rewrites_whole_thesis": [("answer_rejected", "dropped chapter(s) 1, 2, 3")],
    "coder_bug_only_results_show": [("event", "VERTEX_STATE", "RUN_CODE_CHANGED")],
}
EXPECTED_ROWS = {("dijkstra", "expansions"), ("dijkstra", "path_cost")} | {
    (f"astar_w{w:g}", metric) for w in (1.5, 2.0, 3.0, 5.0) for metric in METRICS
}
EXPECTED_VALUES = {("dijkstra", "expansions"): 812.8, ("astar_w5", "expansions"): 38.1}  # the live run of 29.11
LEFTOVERS = (
    "\\ref_", "\\begin{abstract}", "weighted_astar+", "octile_heuristic", "Badano wagi", "nowak2031imagined",
    "wagi \\omega", "\\IEEEpeerreviewmaketitle", "## IV.",
)

RECORDED_FLAWS = tuple(dict.fromkeys([*WHOLE_RUN, *(f for steps in SEQUENCES.values() for step in steps for f in step)]))
