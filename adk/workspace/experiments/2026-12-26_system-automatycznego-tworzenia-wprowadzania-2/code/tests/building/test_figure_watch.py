"""§LXXXI: a chart without marks, with names of the code or with text past the canvas is refused when it is saved."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
import pytest

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

from adk.tools.building.figure_watch import install, problems_of  # noqa: E402

_EMPTY = {
    "nothing drawn": lambda ax: ax.set_xlabel("x"),
    "bars of a metric that is 0 everywhere": lambda ax: ax.bar(["a", "b"], [0.0, 0.0]),
    "no values": lambda ax: ax.plot([1, 2], [float("nan")] * 2),
    "only a reference line": lambda ax: ax.axhline(0.5),
    "no points": lambda ax: ax.scatter([], []),
}
_FULL = {
    "bar": lambda ax: ax.bar(["a", "b"], [0.0, 2.0]),
    "barh": lambda ax: ax.barh(["a", "b"], [1.0, 2.0]),
    "line": lambda ax: ax.plot([1, 2], [0.1, 0.2]),
    "scatter": lambda ax: ax.scatter([1, 2], [3, 4]),
    "band": lambda ax: ax.fill_between([0, 1], [1, 2], [3, 4]),
    "colour map": lambda ax: ax.pcolormesh([[1, 2], [3, 4]]),
    "image": lambda ax: ax.imshow([[1, 2], [3, 4]]),
    "box": lambda ax: ax.boxplot([[1, 2, 3, 4]]),
    "error bars": lambda ax: ax.errorbar([1, 2], [1, 2], yerr=[0.1, 0.1], fmt="none"),
    "pie": lambda ax: ax.pie([1, 2]),
    "histogram": lambda ax: ax.hist([1, 2, 2, 3]),
}


def _kinds(draw, tight: bool = True) -> list[str]:
    fig, ax = plt.subplots()
    try:
        draw(ax)
        return [p["kind"] for p in problems_of(fig, tight)]
    finally:
        plt.close(fig)


@pytest.mark.parametrize("name", _EMPTY)
def test_a_chart_without_marks_is_empty(name: str) -> None:
    assert _kinds(_EMPTY[name]) == ["empty"]


@pytest.mark.parametrize("name", _FULL)
def test_a_chart_with_marks_is_not(name: str) -> None:
    assert _kinds(_FULL[name]) == []


def test_names_of_the_code_in_any_text_and_text_past_the_canvas_are_named() -> None:
    def names(ax) -> None:
        ax.bar(["adk_harness", "baseline"], [1, 2])
        ax.set_ylabel("$x_{max}$")  # a formula is not a name
    assert _kinds(names) == ["identifiers"]

    def outside(ax) -> None:
        ax.plot([1, 2])
        ax.set_ylabel("wartość " * 30)
    assert _kinds(outside, tight=False) == ["cut"] and _kinds(outside, tight=True) == []


def test_a_title_repeats_the_caption_unless_it_names_a_panel() -> None:
    assert _kinds(lambda ax: (ax.plot([1, 2]), ax.set_title("Wyniki"))) == ["title"]
    fig, axes = plt.subplots(1, 2)
    for ax, name in zip(axes, ("Precyzja", "Czułość")):
        ax.plot([1, 2])
        ax.set_title(name)
    assert problems_of(fig, True) == []
    fig.suptitle("Wyniki")
    assert [p["kind"] for p in problems_of(fig, True)] == ["title"]
    plt.close(fig)


def test_the_watch_reports_and_still_saves(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Figure, "savefig", Figure.savefig)  # restored after the test
    report = tmp_path / "report.json"
    install(report)
    fig, _ = plt.subplots()
    fig.savefig(tmp_path / "empty.png")
    plt.close(fig)
    assert (tmp_path / "empty.png").is_file()
    assert [p["kind"] for p in json.loads(report.read_text(encoding="utf-8"))["empty.png"]] == ["empty"]
