r"""§LXXXI.5: the writer says what is connected, the code places it: no line crosses another or runs through a box."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from adk.tools.building.diagram import FENCE, drawn, edges_of, problems_of, tikz
from adk.tools.building.text_autofix import autofix_text
from adk.tools.building.thesis_layout import _escape_latex_prose

_LOOPS = (
    "Temat -> Planowanie\nPlanowanie -> Hipergraf: moduły\nHipergraf -> Budowanie\nBudowanie -> Weryfikacja: kod\nWeryfikacja -> Budowanie: błędy\n"
    "Weryfikacja -> Ewolucja\nEwolucja -> Planowanie: nowe reguły\nHipergraf -> Weryfikacja\nWeryfikacja -> Praca"
)
_TREE = "LLM -> Role\nLLM -> Testy\nLLM -> Dowody\nRole -> B\nTesty -> C\nDowody -> D\nRole -> E\nTesty -> F"
_SKIP = "Dane -> Norma\nNorma -> M1\nNorma -> M2\nM1 -> Ocena\nM2 -> Ocena\nDane -> Ocena: etykiety"


def _drawing(source: str) -> tuple[list[tuple[float, float]], list[list[tuple[float, float]]]]:
    tex = tikz(source, str)
    boxes = [(float(x), float(y)) for x, y in re.findall(r"\\node\[box\] \(b\d+\) at \(([-\d.]+),([-\d.]+)\)", tex)]
    lines = [[(float(x), float(y)) for x, y in re.findall(r"\(([-\d.]+),([-\d.]+)\)", row)] for row in tex.split("\n") if row.startswith("\\draw")]
    return boxes, lines


def _cross(p, q, r, s) -> bool:
    def side(a, b, c) -> float:
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return side(p, q, r) * side(p, q, s) < -1e-6 and side(r, s, p) * side(r, s, q) < -1e-6


@pytest.mark.parametrize("source", [_LOOPS, _TREE, _SKIP])
def test_no_line_crosses_another_or_runs_through_a_box(source: str) -> None:
    assert problems_of(source) == []
    boxes, lines = _drawing(source)
    pieces = [(k, a, b) for k, line in enumerate(lines) for a, b in zip(line, line[1:])]
    assert not [1 for i, (k, a, b) in enumerate(pieces) for m, c, d in pieces[i + 1:] if k != m and _cross(a, b, c, d)]
    for _, (x1, y1), (x2, y2) in pieces:
        for at in range(1, 20):
            x, y = x1 + at / 20 * (x2 - x1), y1 + at / 20 * (y2 - y1)
            assert not [1 for bx, by in boxes if abs(x - bx) < 1.45 and abs(y - by) < 0.49]


def test_a_loop_goes_up_and_two_ways_share_a_line() -> None:
    tex = tikz("A -> B: tam\nB -> A: wstecz\nB -> C -> A", str)
    assert tex.count("\\draw[{Stealth}-{Stealth}") == 1 and "tam / wstecz" in tex and tex.count("\\draw[{Stealth}-,") == 1


def test_what_cannot_be_drawn_clearly_is_said() -> None:
    assert "cross" in problems_of("\n".join(f"{a} -> {b}" for a in "ABC" for b in "DEF"))[0]
    assert "boxes, more than" in problems_of("\n".join(f"S -> K{i}" for i in range(20)))[0]
    assert "longest path" in problems_of(" -> ".join("ABCDEFGHIJ"))[0]
    assert "are not `<box> -> <box>" in problems_of("graph TD\nA -> B")[0]
    assert problems_of("A -> B") == ["it has fewer than two connections"]
    assert edges_of("A -> A")[1] == ["A -> A"]


def test_the_block_becomes_a_figure_with_its_caption_and_label() -> None:
    text = "Opis.\n\nSchemat: Przebieg metody {#fig:przebieg}\n\n```diagram\nDane_A -> Model\nModel -> Ocena: 5%\n```\nDalej.\n"
    tex = drawn(text, _escape_latex_prose)
    assert "\\caption{Przebieg metody}" in tex and "\\label{fig:przebieg}" in tex and "```" not in tex and "Schemat:" not in tex
    assert "{Dane\\_A}" in tex and "{5\\%}" in tex and tex.startswith("Opis.") and tex.rstrip().endswith("Dalej.")
    assert FENCE.search("```python\nA -> B\n```") is None


def test_an_escaped_label_is_the_same_label() -> None:
    r"""27.12: `{#fig:a\_b}` was not recognised as a diagram and `\ref{fig:a\_b}` stopped the PDF."""
    text = "Na Rysunku~\\ref{fig:a\\_b} widać a\\_b.\n\nSchemat: Metoda {#fig:a\\_b}\n```diagram\nA -> B: x\n```\n"
    tex = _escape_latex_prose(drawn(text, _escape_latex_prose))
    assert "\\ref{fig:a_b}" in tex and "\\label{fig:a_b}" in tex and "widać a\\_b" in tex
    fixed, fixes = autofix_text(text, Path("."))
    assert "{#fig:a_b}" in fixed and "\\ref{fig:a_b}" in fixed and "widać a\\_b" in fixed and fixes == ["escaped label"]
