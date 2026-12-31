"""§LXXIX: the result tables of the cited papers reach the thesis as pointers, and the literature chapter compares them."""

from __future__ import annotations

import json
from pathlib import Path

from adk.hypergraph import build_from_plan
from adk.orchestration.building.writer_context import papers_view
from adk.orchestration.verification.thesis_checks import literature_table_findings
from adk.tools.building.literature_engine import LITERATURE_FILE, paper_claims
from adk.tools.building.paper_tables import tables_of
from adk.tools.verification.ref_compiler import compile_symbolic_references


def _row(*cells: str, tag: str = "td") -> str:
    return '<tr class="ltx_tr">' + "".join(c if c.startswith("<") else f'<{tag} class="ltx_{tag}">{c}</{tag}>' for c in cells) + "</tr>"


_PAGE = (
    '<html><body><figure class="ltx_table"><table class="ltx_tabular"><thead>' + _row("Model", "Acc (%)", "Time", tag="th") + "</thead><tbody>"
    + _row('<td class="ltx_td" rowspan="2">Ours</td>', "91.2 ± 0.3", "1.5×")
    + _row("90.1", "1.7×")
    + _row("Base", "85.0")  # one cell short: nobody knows which column 85.0 belongs to
    + '</tbody></table><figcaption class="ltx_caption">Table 1: Accuracy.</figcaption></figure></body></html>'
)


def _workspace(tmp_path: Path) -> Path:
    cards = [{"key": "smith2025", "title": "Fast agents", "claims": [], "tables": tables_of(_PAGE)}]
    (tmp_path / LITERATURE_FILE).write_text(json.dumps(cards), encoding="utf-8")
    return tmp_path


def test_a_table_keeps_the_meaning_of_every_number_and_drops_a_row_it_cannot_place():
    [table] = tables_of(_PAGE)
    assert table["caption"] == "Table 1: Accuracy."
    assert table["cells"] == {"T1.1.1": "91.2 ± 0.3", "T1.1.2": "1.5×", "T1.2.1": "90.1", "T1.2.2": "1.7×"}
    assert table["rows"][0] == "Ours: Acc (%) = 91.2 ± 0.3 [T1.1.1]; Time = 1.5× [T1.1.2]"
    assert table["rows"][1].startswith("Ours: Acc (%) = 90.1")  # the name spans two rows


def test_a_cell_is_cited_by_its_id_in_markdown_and_latex(tmp_path: Path):
    _workspace(tmp_path)
    text = "Wynik \\ref_lit{smith2025:T1.1.1}."
    for name, expected in (("a.md", "91.2 ± 0.3 [smith2025]"), ("a.tex", "91.2 $\\pm$ 0.3~\\cite{smith2025}")):
        (tmp_path / name).write_text(text, encoding="utf-8")
        assert expected in compile_symbolic_references(tmp_path / name, tmp_path, write_compiled=False)["compiled_text"]


def test_the_writer_of_results_and_literature_sees_the_tables(tmp_path: Path):
    _workspace(tmp_path)
    for role in ("literature", "experiments", "conclusions"):
        [paper] = papers_view(tmp_path, role, "")["papers"]
        assert paper["tables"][0]["id"] == "T1" and "cells" not in paper["tables"][0]
    assert "tables" not in papers_view(tmp_path, "introduction", "")["papers"][0]


def test_a_literature_chapter_without_a_table_of_results_is_sent_back(tmp_path: Path):
    _workspace(tmp_path)
    h, _ = build_from_plan({}, None, [], [{"index": 1, "title": "Przegląd", "role": "literature"}, {"index": 2, "title": "Metoda", "role": "method"}], [])
    thesis = tmp_path / "thesis.md"
    thesis.write_text("## Rozdział 1: Przegląd\nWynik \\ref_lit{smith2025:T1.1.1}.\n\n## Rozdział 2: Metoda\nOpis.\n", encoding="utf-8")
    assert "LITERATURE_TABLE_MISSING" in literature_table_findings(tmp_path, h, "thesis.md#ch1")[0]
    assert literature_table_findings(tmp_path, h, "thesis.md#ch2") == []
    thesis.write_text("## Rozdział 1: Przegląd\n| Metoda | Acc |\n|---|---|\n| Ours | \\ref_lit{smith2025:T1.1.1} |\n", encoding="utf-8")
    assert literature_table_findings(tmp_path, h, "thesis.md#ch1") == []


def test_a_number_with_a_thousands_separator_is_one_number():
    claims = paper_claims("We analyse 1,968 runs and 4,640 tasks (1) with pass@1 of 0.91.")
    assert [c["number"] for c in claims] == ["1,968", "4,640", "0.91"]
