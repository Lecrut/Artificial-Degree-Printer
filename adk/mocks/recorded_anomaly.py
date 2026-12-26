"""The project of benchmark 02 (a random subspace ensemble against the Z-score) as the agents built it in the live
runs of 2026-11-28/29, cleaned so that it works, with the mistakes they made on the way (see `recorded_pathfinding.py`
for how a mistake is bound to its place).

This project records the redesign of 02 of 29.11: `data_generation.inject_anomalies` broke every run of the
experiment and no repair helped (`FAILS_UNTIL_REDESIGN`); the redesign dropped it (`generate_dataset` returns the
labels itself, `REDESIGNED_*`), and the experiment already written against the old design imported a name that was
gone, so it is rewritten from itself against the new interface (REDESIGN_REWRITE, §LXXIII.6)."""

from __future__ import annotations

from adk.mocks import mistakes as m
from adk.mocks.level_rows import LEVEL_ROWS

ENTRYPOINT = "experiment_run.py:run_experiment"
PLOTS = "plots_figure.py:generate_plots"
PARAMETERS = "parameters.py"
METRICS = ["precision", "recall", "f1"]
THESIS_STATEMENT = (
    "Komitet detektorów na losowych podprzestrzeniach kanałów wykrywa anomalie w wielokanałowej telemetrii co najmniej "
    "tak skutecznie jak jednowymiarowy Z-score."
)
BASELINE_COMPARISON = "Detektor Z-score na każdym kanale osobno, na tych samych danych i podziałach."
BASELINE_SOURCE = "none: the Z-score is the textbook baseline the prompt names"
CHAPTERS = [
    ("Wprowadzenie", "introduction"),
    ("Przegląd metod detekcji anomalii", "literature"),
    ("Metodyka badawcza", "method"),
    ("Eksperymenty i wyniki", "experiments"),
    ("Wnioski", "conclusions"),
]

PARAMETERS_MODULE = '''"""Research parameters: the data, the anomalies, the detectors and the repetitions."""
N_SAMPLES: int = 400
N_CHANNELS: int = 5
NOISE_STD: float = 1.0
ANOMALY_RATE: float = 0.25
ANOMALY_AMPLITUDE: float = 6.0
ZSCORE_THRESHOLD: float = 3.0
SUBSPACE_DIM: int = 3
N_ESTIMATORS: int = 10
RSD_QUANTILE: float = 0.7
TRAIN_FRACTION: float = 0.5
RANDOM_SEEDS: list[int] = [11, 23, 37, 41, 53]
ZSCORE_THRESHOLD_LEVELS: list[float] = [2.0, 3.0, 4.0]
SMOKE_OVERRIDES: dict = {}
LABELS: dict[str, str] = {"precision": "Precision", "recall": "Recall", "f1": "F1"}
'''

# The first design of 29.11: clean signals from `generate_dataset`, anomalies from `inject_anomalies`.
DATA_GENERATION = '''"""Synthetic multi-channel telemetry and the anomalies injected into it."""
import numpy as np

import parameters


def generate_dataset(n_samples: int, n_channels: int, seed: int) -> np.ndarray:
    """Clean correlated channels: a latent signal shared by all channels plus independent noise of
    `parameters.NOISE_STD`; shape (n_samples, n_channels)."""
    rng = np.random.default_rng(seed)
    latent = rng.normal(size=(n_samples, 1))
    return latent + rng.normal(scale=parameters.NOISE_STD, size=(n_samples, n_channels))


def inject_anomalies(X: np.ndarray, rate: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """A copy of X in which a fraction `rate` of the samples gets `parameters.ANOMALY_AMPLITUDE` added to one random
    channel, and the 0/1 label of every sample."""
    rng = np.random.default_rng(seed)
    X = X.copy()
    picked = rng.choice(len(X), size=round(len(X) * rate), replace=False)
    X[picked, rng.integers(0, X.shape[1], size=picked.size)] += parameters.ANOMALY_AMPLITUDE
    labels = np.zeros(len(X), dtype=int)
    labels[picked] = 1
    return X, labels
'''

# 02 of 29.11: the anomalies were drawn per channel ("a rate per channel"): with the experiment's parameters more
# samples than exist, and every run of the experiment raised in `inject_anomalies`. Its tests, with small inputs, passed.
DATA_GENERATION_FAILING = DATA_GENERATION.replace("size=round(len(X) * rate)", "size=round(len(X) * rate * X.shape[1])")

# The redesign: the labels come with the data, `inject_anomalies` is gone.
DATA_GENERATION_REDESIGNED = '''"""Synthetic multi-channel telemetry with injected anomalies and their labels."""
import numpy as np

import parameters


def generate_dataset(n_samples: int, n_channels: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Correlated channels (a latent signal shared by all channels plus independent noise of `parameters.NOISE_STD`)
    in which a fraction `parameters.ANOMALY_RATE` of the samples gets `parameters.ANOMALY_AMPLITUDE` added to one
    random channel. Returns (X of shape (n_samples, n_channels), the 0/1 label of every sample)."""
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n_samples, 1)) + rng.normal(scale=parameters.NOISE_STD, size=(n_samples, n_channels))
    picked = rng.choice(n_samples, size=round(n_samples * parameters.ANOMALY_RATE), replace=False)
    X[picked, rng.integers(0, n_channels, size=picked.size)] += parameters.ANOMALY_AMPLITUDE
    labels = np.zeros(n_samples, dtype=int)
    labels[picked] = 1
    return X, labels
'''

BASELINE_ZSCORE = '''"""Univariate Z-score detector: a sample is anomalous when any channel is far from its training mean."""
import numpy as np


class ZScoreDetector:
    """Flags a sample whose absolute z-score exceeds `threshold` in any channel."""

    def __init__(self, threshold: float) -> None:
        """Stores the threshold."""
        self.threshold = threshold

    def fit(self, X: np.ndarray) -> None:
        """Learns the mean and the standard deviation of every channel."""
        self._mean = X.mean(axis=0)
        self._std = X.std(axis=0)

    def predict(self, X: np.ndarray) -> np.ndarray:
        """One boolean per sample: True when |X - mean| / std exceeds the threshold in any channel."""
        return (np.abs((X - self._mean) / self._std) > self.threshold).any(axis=1)
'''

ENSEMBLE_RSD = '''"""Random subspace ensemble: every member scores a sample on a random subset of the channels."""
import numpy as np


class RSDetector:
    """`n_estimators` members, each on `subspace_dim` random channels; a sample is anomalous when its mean member
    score exceeds the training score at the quantile `quantile`."""

    def __init__(self, subspace_dim: int, n_estimators: int, quantile: float, seed: int) -> None:
        """Stores the settings; `seed` makes the subspaces reproducible."""
        self.subspace_dim = subspace_dim
        self.n_estimators = n_estimators
        self.quantile = quantile
        self._rng = np.random.default_rng(seed)

    def fit(self, X: np.ndarray) -> None:
        """Draws the subspaces, learns every channel's mean and spread and the decision threshold."""
        self._mean = X.mean(axis=0)
        self._std = X.std(axis=0)
        self._subspaces = [self._rng.choice(X.shape[1], size=self.subspace_dim, replace=False) for _ in range(self.n_estimators)]
        self._threshold = float(np.quantile(self.score(X), self.quantile))

    def score(self, X: np.ndarray) -> np.ndarray:
        """The mean over the members of the largest absolute z-score in the member's subspace, one value per sample."""
        z = np.abs((X - self._mean) / self._std)
        return np.mean([z[:, subspace].max(axis=1) for subspace in self._subspaces], axis=0)

    def predict(self, X: np.ndarray) -> np.ndarray:
        """True for a sample whose score exceeds the threshold learned in fit."""
        return self.score(X) > self._threshold
'''

EVALUATION = '''"""One detector on one split: its precision, recall and F1."""
import statistics

import numpy as np

import parameters
from baseline_zscore import ZScoreDetector
from ensemble_rsd import RSDetector


def _detector(detector_type: str, seed: int) -> ZScoreDetector | RSDetector:
    if detector_type == "zscore":
        return ZScoreDetector(parameters.ZSCORE_THRESHOLD)
    if detector_type == "rsd":
        return RSDetector(parameters.SUBSPACE_DIM, parameters.N_ESTIMATORS, parameters.RSD_QUANTILE, seed)
    raise ValueError(f"unknown detector {detector_type}")


def evaluate(detector_type: str, X_train: np.ndarray, X_test: np.ndarray, y_test: np.ndarray, seed: int) -> dict[str, float]:
    """`detector_type` 'zscore' (`ZScoreDetector(parameters.ZSCORE_THRESHOLD)`) or 'rsd' (`RSDetector(parameters.SUBSPACE_DIM,
    parameters.N_ESTIMATORS, parameters.RSD_QUANTILE, seed)`) is fitted on X_train and judged on X_test against
    y_test: {'precision', 'recall', 'f1'}, each 0.0 when undefined; another type raises ValueError."""
    detector = _detector(detector_type, seed)
    detector.fit(X_train)
    found = detector.predict(X_test)
    actual = y_test == 1
    hits = int(np.sum(found & actual))
    precision = hits / int(np.sum(found)) if np.any(found) else 0.0
    recall = hits / int(np.sum(actual)) if np.any(actual) else 0.0
    return {"precision": precision, "recall": recall, "f1": statistics.harmonic_mean([precision, recall])}
'''

_EXPERIMENT_HEAD = '''"""Runs both detectors on every seed and writes results.csv."""
import csv
import statistics

import parameters
import evaluation
from data_generation import {imports}

METHODS: list[str] = ["zscore", "rsd"]


def run_experiment() -> None:
    """For every seed of `parameters.RANDOM_SEEDS` generates a dataset of `parameters.N_SAMPLES` samples, fits each
    detector of METHODS on the first `parameters.TRAIN_FRACTION` of it and judges it on the rest
    (`evaluation.evaluate`), and writes results.csv: one row per method and metric (`precision`, `recall`, `f1`), the
    seeds aggregated (mean, std_dev, n_runs), and a row per level of `parameters.ZSCORE_THRESHOLD_LEVELS`."""
'''

_EXPERIMENT_LOOP = '''    found: dict[tuple[str, str], list[float]] = {{}}
    for seed in parameters.RANDOM_SEEDS:
{data}
        split = int(len(X) * parameters.TRAIN_FRACTION)
        for method in METHODS:
            for metric, value in evaluation.evaluate(method, X[:split], X[split:], y[split:], seed).items():
                found.setdefault((method, metric), []).append(value)
    with open("results.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["method", "metric", "value", "std_dev", "n_runs"])
        for (method, metric), values in found.items():
            writer.writerow([method, metric, statistics.mean(values), statistics.stdev(values), len(values)])
    _add_level_rows(parameters.ZSCORE_THRESHOLD_LEVELS, "zscore_threshold")
'''

EXPERIMENT = _EXPERIMENT_HEAD.format(imports="generate_dataset, inject_anomalies") + _EXPERIMENT_LOOP.format(data=(
    "        clean = generate_dataset(parameters.N_SAMPLES, parameters.N_CHANNELS, seed)\n"
    "        X, y = inject_anomalies(clean, parameters.ANOMALY_RATE, seed)"
)) + LEVEL_ROWS
EXPERIMENT_REDESIGNED = _EXPERIMENT_HEAD.format(imports="generate_dataset") + _EXPERIMENT_LOOP.format(
    data="        X, y = generate_dataset(parameters.N_SAMPLES, parameters.N_CHANNELS, seed)"
) + LEVEL_ROWS

# 02 of 21.11: a row per seed with an extra `seed` column. Since §LXXII the harness averages it (RESULTS_NORMALIZED).
EXPERIMENT_ROW_PER_SEED = _EXPERIMENT_HEAD.format(imports="generate_dataset") + '''    rows = []
    for seed in parameters.RANDOM_SEEDS:
        X, y = generate_dataset(parameters.N_SAMPLES, parameters.N_CHANNELS, seed)
        split = int(len(X) * parameters.TRAIN_FRACTION)
        for method in METHODS:
            for metric, value in evaluation.evaluate(method, X[:split], X[split:], y[split:], seed).items():
                rows.append([method, metric, value, seed])
    with open("results.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["method", "metric", "value", "seed"])
        writer.writerows(rows)
    _add_level_rows(parameters.ZSCORE_THRESHOLD_LEVELS, "zscore_threshold")
''' + LEVEL_ROWS

PLOTS_FIGURE = '''"""The F1 of both detectors, drawn from results.csv."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

FIGURES_DIR: str = "figures"
FIGURE_FILE: str = "f1_by_method.png"
FIGURE_DPI: int = 150


def generate_plots() -> None:
    """Reads results.csv and saves figures/f1_by_method.png: the mean F1 of every method, the spread as error bars."""
    table = pd.read_csv("results.csv")
    f1 = table[table["metric"] == "f1"]
    figure, axes = plt.subplots()
    axes.bar(f1["method"], f1["value"], yerr=f1["std_dev"])
    axes.set_ylabel("F1")
    os.makedirs(FIGURES_DIR, exist_ok=True)
    figure.savefig(os.path.join(FIGURES_DIR, FIGURE_FILE), dpi=FIGURE_DPI)
    plt.close(figure)
'''

INTERFACES = {
    "parameters.py": PARAMETERS_MODULE, "data_generation.py": DATA_GENERATION, "baseline_zscore.py": BASELINE_ZSCORE,
    "ensemble_rsd.py": ENSEMBLE_RSD, "evaluation.py": EVALUATION, "experiment_run.py": EXPERIMENT,
    "plots_figure.py": PLOTS_FIGURE,
}
CODE = dict(INTERFACES)
FAILS_UNTIL_REDESIGN = {"data_generation.py": DATA_GENERATION_FAILING}
REDESIGNED_INTERFACES = {"data_generation.py": DATA_GENERATION_REDESIGNED, "experiment_run.py": EXPERIMENT_REDESIGNED}
REDESIGNED_CODE = dict(REDESIGNED_INTERFACES)
REDESIGN_WHY = "inject_anomalies broke every run: the labels come with the data, the function goes"

TESTS = {
    "tests/test_data_generation.py": '''import numpy as np

from data_generation import generate_dataset, inject_anomalies


def test_the_data_is_seeded_and_has_its_shape() -> None:
    X = generate_dataset(50, 3, 7)
    assert X.shape == (50, 3) and np.array_equal(X, generate_dataset(50, 3, 7))


def test_the_injected_samples_are_labelled_and_moved() -> None:
    X = generate_dataset(40, 3, 1)
    moved, labels = inject_anomalies(X, 0.1, 1)
    assert labels.sum() > 0 and np.abs(moved - X)[labels == 1].max() > 1.0
''',
    "tests/test_baseline_zscore.py": '''import numpy as np

from baseline_zscore import ZScoreDetector


def test_an_obvious_outlier_is_flagged_and_a_normal_sample_is_not() -> None:
    X = np.random.default_rng(0).normal(size=(200, 3))
    detector = ZScoreDetector(3.0)
    detector.fit(X)
    assert detector.predict(np.array([[0.0, 0.0, 9.0], [0.1, -0.2, 0.0]])).tolist() == [True, False]
''',
    "tests/test_ensemble_rsd.py": '''import numpy as np

from ensemble_rsd import RSDetector


def test_an_obvious_outlier_scores_higher_and_is_flagged() -> None:
    X = np.random.default_rng(0).normal(size=(200, 4))
    detector = RSDetector(2, 8, 0.95, 3)
    detector.fit(X)
    scores = detector.score(np.array([[0.0, 0.0, 0.0, 12.0], [0.0, 0.1, 0.0, 0.0]]))
    assert scores[0] > scores[1]
    assert detector.predict(np.array([[0.0, 0.0, 0.0, 12.0]])).tolist() == [True]
''',
    "tests/test_evaluation.py": '''import numpy as np
import pytest

from evaluation import evaluate


def _split() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(5)
    X_test = rng.normal(size=(100, 5))
    y_test = np.zeros(100, dtype=int)
    X_test[:10, 0] += 15.0
    y_test[:10] = 1
    return rng.normal(size=(200, 5)), X_test, y_test


def test_the_zscore_finds_the_obvious_anomalies() -> None:
    X_train, X_test, y_test = _split()
    assert evaluate("zscore", X_train, X_test, y_test, 1)["recall"] == pytest.approx(1.0)


def test_an_unknown_detector_is_refused() -> None:
    X_train, X_test, y_test = _split()
    with pytest.raises(ValueError):
        evaluate("forest", X_train, X_test, y_test, 1)
''',
}
REDESIGNED_TESTS = {
    "tests/test_data_generation.py": '''import numpy as np

import parameters
from data_generation import generate_dataset


def test_the_data_is_seeded_labelled_and_has_its_shape() -> None:
    X, labels = generate_dataset(80, 3, 7)
    again, _ = generate_dataset(80, 3, 7)
    assert X.shape == (80, 3) and labels.shape == (80,) and np.array_equal(X, again)
    assert labels.sum() == round(80 * parameters.ANOMALY_RATE)
''',
}

# --- chapters --------------------------------------------------------------------------------------------------

CHAPTER_TEXT = {
    1: (
        "Telemetria fizjologiczna płynie wieloma kanałami naraz, a anomalia w jednym z nich bywa jedynym śladem awarii "
        "czujnika albo zdarzenia klinicznego {cite}. Detektor jednowymiarowy patrzy na każdy kanał osobno; komitet "
        "detektorów na losowych podprzestrzeniach patrzy na ich kombinacje. Celem pracy jest porównanie obu podejść na "
        "danych syntetycznych o znanych etykietach."
    ),
    2: (
        "Klasyczny Z-score uznaje próbkę za anomalię, gdy odchylenie od średniej przekracza ustaloną liczbę odchyleń "
        "standardowych {cite}. Metody komitetowe łączą wiele słabych detektorów działających na różnych podzbiorach "
        "cech, co ogranicza wpływ szumu w pojedynczym kanale."
    ),
    3: (
        "Dane tworzy \\ref_ast{data_generation.py:generate_dataset}: kanały dzielą wspólny sygnał ukryty, a część "
        "próbek, \\ref_ast{parameters.py:ANOMALY_RATE}, dostaje w jednym kanale przesunięcie "
        "\\ref_ast{parameters.py:ANOMALY_AMPLITUDE}. Punktem odniesienia jest \\ref_ast{baseline_zscore.py:ZScoreDetector} "
        "z progiem \\ref_ast{parameters.py:ZSCORE_THRESHOLD}, metodą badaną \\ref_ast{ensemble_rsd.py:RSDetector} z "
        "\\ref_ast{parameters.py:N_ESTIMATORS} członkami. Każdy detektor uczy się na części "
        "\\ref_ast{parameters.py:TRAIN_FRACTION} danych i jest oceniany na reszcie przez "
        "\\ref_ast{evaluation.py:evaluate}."
    ),
    4: (
        "Z-score osiągnął miarę F1 równą \\ref_csv{results.csv:zscore+f1:value} przy czułości "
        "\\ref_csv{results.csv:zscore+recall:value}, a komitet podprzestrzeni F1 równą "
        "\\ref_csv{results.csv:rsd+f1:value} przy precyzji \\ref_csv{results.csv:rsd+precision:value}.\n\n"
        "![Miara F1 obu detektorów](figures/f1_by_method.png)"
    ),
    5: (
        "Teza się potwierdziła: komitet podprzestrzeni osiągnął wyższą miarę F1 "
        "(\\ref_csv{results.csv:rsd+f1:value} wobec \\ref_csv{results.csv:zscore+f1:value}), bo znajduje znacznie więcej "
        "anomalii (\\ref_csv{results.csv:rsd+recall:value} wobec \\ref_csv{results.csv:zscore+recall:value}), choć "
        "Z-score myli się rzadziej. Dalsze badania powinny objąć anomalie rozłożone na kilka kanałów."
    ),
}
ABSTRACT = {
    "pl": "Praca porównuje komitet detektorów na losowych podprzestrzeniach z detektorem Z-score na danych syntetycznych.",
    "en": "The thesis compares a random subspace ensemble with the Z-score detector on synthetic telemetry.",
    "keywords_pl": ["detekcja anomalii", "komitet detektorów", "Z-score"],
    "keywords_en": ["anomaly detection", "ensemble", "Z-score"],
}

# --- where each mistake is made, in order -------------------------------------------------------------------------

SEQUENCES: dict[str, list[tuple[str, ...]]] = {
    "plan:experiment_run.py": [("entry_docstring_undeclared",)],
    "plan:evaluation.py": [("interface_uses_undeclared",)],
    "baseline_zscore.py": [("coder_function_never_returns",)],
    "ensemble_rsd.py": [("coder_breaks_planned_signature",)],
    "experiment_run.py@redesigned": [("experiment_imports_removed_name",), ("experiment_measures_zero",), ("experiment_row_per_seed",)],
    "plots_figure.py": [("coder_undefined_names",)],
    "tests/test_ensemble_rsd.py": [("tester_reads_private_attribute",)],
    "tests/test_baseline_zscore.py": [("tester_uses_undeclared_name",)],
    "thesis.md#ch1": [("writer_control_character",), ("writer_unplanned_section",)],
    "thesis.md#ch2": [("writer_literature_number",)],
    "thesis.md#ch3": [("writer_bad_pointer", "writer_hyphen_term")],
    "thesis.md#ch4": [("writer_wrong_results_file", "writer_ordinal_in_table_header"), ("writer_repair_cut_off",)],
    "thesis.md#ch5": [("writer_forgets_abstract",)],
}
WHOLE_RUN = (
    "planner_unrunnable_plan",
    "module_critic_blocks_once",
    "second_module_critic_blocks",
    "module_fails_until_redesign",  # 02 of 29.11: inject_anomalies until the redesign dropped it
    "designer_keeps_with_work",  # 01 of 1.12: a kept module whose reason orders work (`recorded._revision`)
    "reviewer_sends_back",
    "reviewer_keeps_one_open",  # 02 of 9.12: the review read from zero every round; now one finding stays open a round (§LXVI.7)
)

MISTAKES = {
    # 02 of 29.11: `parameters.N_SAMPLES` / `ZSCORE_THRESHOLD`, undeclared, in the entrypoint's docstring.
    "entry_docstring_undeclared": m.docstring_adds("run_experiment", " The test part is `parameters.TEST_FRACTION` of the data."),
    # 02 of 29.11 (`_DEFAULT_DECISION_THRESHOLD`): the interface imports a parameter the parameters module lacks.
    "interface_uses_undeclared": m.imports_add("from parameters import DECISION_THRESHOLD"),
    # 01 of 29.11 (FUNCTION_NEVER_RETURNS [trainer.py]): the answer was cut off before the return.
    "coder_function_never_returns": m.replace("        return (np.abs(", "        (np.abs("),
    # 01 of 29.11 (`run_training(seed)` under `run_training(n_episodes, seed)`): a planned parameter renamed. API_SIGNATURE.
    "coder_breaks_planned_signature": m.replace("def __init__(self, subspace_dim: int,", "def __init__(self, k: int,"),
    # 02 of 29.11 (13x): the experiment kept importing what the redesign removed. IMPORT_OUTSIDE_SPEC.
    "experiment_imports_removed_name": m.replace("from data_generation import generate_dataset\n", "from data_generation import generate_dataset, inject_anomalies  # noqa: F401\n"),
    "experiment_row_per_seed": m.whole(EXPERIMENT_ROW_PER_SEED),
    # 02 of 1.12: F1, sensitivity and FPR 0.0 ± 0 for both methods, no `n_runs`; the zero check skipped the rows and
    # the writer was told the method wins. Caught by: `_degenerate_metrics` at the entrypoint, never at the figures.
    "experiment_measures_zero": m.replace(
        'writer.writerow(["method", "metric", "value", "std_dev", "n_runs"])\n'
        "        for (method, metric), values in found.items():\n"
        "            writer.writerow([method, metric, statistics.mean(values), statistics.stdev(values), len(values)])",
        'writer.writerow(["method", "metric", "value", "std_dev"])\n'
        "        for method, metric in found:\n"
        "            writer.writerow([method, metric, 0.0, 0.0])",
    ),
    # 02 of 1.12 (8x F821: `VOTE_RATIO`, `N_AXIS_TREND`, `np`): a name never defined and an import left out.
    "coder_undefined_names": m.both(
        m.replace("import pandas as pd  # noqa: E402\n", ""), m.replace("dpi=FIGURE_DPI", "dpi=FIGURE_RESOLUTION"),
    ),
    # 01 of 29.11 (`QLearningAgent._epsilon`): a test reads a private attribute. TEST_OUTSIDE_SPEC.
    "tester_reads_private_attribute": m.append(
        "\n\ndef test_the_subspaces_are_drawn() -> None:\n    detector = RSDetector(2, 3, 0.9, 1)\n"
        "    detector.fit(np.random.default_rng(1).normal(size=(30, 4)))\n    assert len(detector._subspaces) == 3\n"
    ),
    "tester_uses_undeclared_name": m.prepend("from baseline_zscore import robust_zscore  # noqa: F401\n"),
    # 01 of 26.11: `\\bar{r}` in a JSON answer became a backspace and the PDF failed with no line to repair.
    "writer_control_character": m.chapter_appends(" Średni błąd $\x08ar{e}$ maleje z liczbą kanałów."),
    # 03 of 29.11: a number from a paper typed into a sentence that cites it. LITERATURE_NUMBER.
    "writer_literature_number": m.chapter_appends(" Komitety poprawiają czułość o 12 procent {cite}."),
    "writer_bad_pointer": m.chapter_appends(" Decyzję podejmuje \\ref_ast{ensemble_rsd.py:RSDetector.fit_predict}."),
    # 03 of 1.12: `### III. Methodology`, `A. Problem Formulation…` became chapters of their own (15 in the end).
    "writer_unplanned_section": m.chapter_titled("A. Szczegóły realizacji"),
    # 03 of 1.12: "8-connected" was `SEEDS = 8`; here `N_CHANNELS = 5`. Right as it is: never reported.
    "writer_hyphen_term": m.chapter_appends(" Detektor przetwarza sygnał 5-kanałowy."),
    # 02 of 20.11 (§XXVII): a results file that does not exist. "no such file. The results are in results.csv".
    "writer_wrong_results_file": m.chapter_appends(" Pełne wyniki: \\ref_csv{results/metrics.csv:rsd+f1:value}."),
    # 02 of 4.12 (§LVI P10): "| Poziom anomalii 3 |" in a table header taken for a typed constant. Here `N_CHANNELS = 5`.
    "writer_ordinal_in_table_header": m.chapter_appends("\n\n| Metryka | Kanał 5 |\n|---|---|\n| F1 | najwyższa |\n"),
    # 02 of 4.12 (§LVI P1): the repair answer cut off at the output limit; the half must never be saved.
    "writer_repair_cut_off": m.cut_off("UCIĘTA_POŁOWA"),
    # §XLI.5 B4: the conclusions without the abstract. ABSTRACT_MISSING.
    "writer_forgets_abstract": m.chapter_without("abstract"),
}

# The evidence that the harness caught each mistake where it belongs (read by tests/e2e/test_story_a_recorded_run.py).
EVIDENCE = {
    "entry_docstring_undeclared": [("module_problem", "experiment_run.py", "DOCSTRING_UNDECLARED [experiment_run.py]: the docstring uses `parameters.TEST_FRACTION`")],
    "interface_uses_undeclared": [("module_problem", "evaluation.py", "DECISION_THRESHOLD")],
    "coder_function_never_returns": [("rejected", "FUNCTION_NEVER_RETURNS [baseline_zscore.py]")],
    "coder_breaks_planned_signature": [("rejected", "API_SIGNATURE [ensemble_rsd.py]")],
    "module_fails_until_redesign": [
        ("data_failed", "Cannot take a larger sample than population"),
        ("event", "REDESIGN_APPLIED", "data_generation.py"),
        ("event", "REDESIGN_REWRITE", "experiment_run.py"),
    ],
    "experiment_imports_removed_name": [("rejected", "IMPORT_OUTSIDE_SPEC [experiment_run.py]: imports inject_anomalies")],
    "experiment_row_per_seed": [("event", "RESULTS_NORMALIZED", "the columns seed are repetitions: averaged")],  # §LXXII: no refusal
    "experiment_measures_zero": [
        ("failed_file", "experiment_run.py", "is exactly 0 in every run"),
        ("no_failed_file", "plots_figure.py", "is exactly 0 in every run"),  # the figures cannot change the results
    ],
    "coder_undefined_names": [
        ("answer_rejected", "`pd` is never defined or imported -- add the import line `import pandas as pd`"),
        ("answer_rejected", "`FIGURE_RESOLUTION` is never defined or imported -- assign it at module level"),
    ],
    "designer_keeps_with_work": [("event", "REDESIGN_GUIDELINES", "status keep, but its reason asks for work")],
    "writer_unplanned_section": [("answer_rejected", "'A. Szczegóły realizacji' is no chapter of the plan")],
    "writer_hyphen_term": [("no_verdict", "thesis.md#ch3", "TYPED_PROJECT_NUMBER")],
    "tester_reads_private_attribute": [("rejected", "TEST_OUTSIDE_SPEC [tests/test_ensemble_rsd.py]")],
    "tester_uses_undeclared_name": [("rejected", "IMPORT_OUTSIDE_SPEC [tests/test_baseline_zscore.py]")],
    "writer_control_character": [("verdict", "thesis.md#ch1", "CONTROL_CHARACTER")],
    "writer_literature_number": [("verdict", "thesis.md#ch2", "LITERATURE_NUMBER")],
    "writer_bad_pointer": [("verdict", "thesis.md#ch3", "RSDetector.fit_predict")],
    "writer_wrong_results_file": [("verdict", "thesis.md#ch4", "no such file")],
    "writer_forgets_abstract": [("verdict", "thesis.md#ch5", "ABSTRACT_MISSING")],
    "writer_ordinal_in_table_header": [("no_verdict", "thesis.md#ch4", "TYPED_PROJECT_NUMBER")],
    "writer_repair_cut_off": [
        ("answer_rejected", "cut off at the answer limit"),
        ("event", "ANSWER_CUT_OFF", "seed_writer"),
        ("not_in_thesis", "UCIĘTA_POŁOWA"),
    ],
}
EXPECTED_ROWS = {(method, metric) for method in ("zscore", "rsd") for metric in METRICS}
EXPECTED_VALUES = {("rsd", "f1"): 0.8291, ("zscore", "f1"): 0.6484}  # the project after the redesign
LEFTOVERS = ("\\ref_", "inject_anomalies", "fit_predict", "results/metrics.csv", "12 procent", "\x08")

RECORDED_FLAWS = tuple(dict.fromkeys([*WHOLE_RUN, *(f for steps in SEQUENCES.values() for step in steps for f in step)]))
