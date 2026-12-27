"""The PDF of a thesis with a chapter that does not compile (§LXXI). 01 of 12.12 and 13.12 had none: a bare
`\\varepsilon` in a heading and an unclosed `\\(` stopped the thesis template, and the harness switched to the IEEE
paper template without a word, which failed too. Now math in a heading is set in math mode, the chapter holding an
error loses its text to a note, and the template stays."""

from __future__ import annotations

import os
from pathlib import Path

from adk.benchmarks import get_benchmark_task
from adk.mocks import code_fixtures as fx
from adk.tools.building.output_bundle import publish_workspace_thesis_bundle
from adk.tools.building.pdf_rescue import compile_without_broken_chapters, first_error, without_chapter_at
from adk.tools.building.thesis_layout import math_in_heading

TEX = (
    "\\documentclass{report}\n\\begin{document}\n"   # 1-2
    "%% adk:1\n\\chapter{Wstęp}\nTekst.\n"            # 3-5
    "%% adk:2\n\\chapter{Metoda $x_1$}\nZły \\(\n"    # 6-8
    "%% adk:2.1\n\\section{Detal}\nDalej.\n"          # 9-11
    "\\bibliography{references}\n\\end{document}\n"   # 12-13
)


def test_bare_math_in_a_heading_is_set_in_math_mode():
    assert math_in_heading("Strategia eksploracji — \\varepsilon-greedy") == "Strategia eksploracji — $\\varepsilon$-greedy"
    assert math_in_heading("Koszt \\alpha_t i \\gamma^{2}") == "Koszt $\\alpha_t$ i $\\gamma^{2}$"
    assert math_in_heading("Już $x$ i \\alpha") == "Już $x$ i \\alpha"  # a title holding math is left as written
    assert math_in_heading("\\textbf{Pogrubione} \\input") == "\\textbf{Pogrubione} \\input"


def test_the_first_error_of_the_thesis_is_read_from_the_log():
    log = "other.tex:3: nope\n./thesis.compiled.tex:8: Missing $ inserted.\nthesis.compiled.tex:20: later"
    assert first_error(log, "thesis.compiled.tex") == (8, "Missing $ inserted.")
    assert first_error("all good", "thesis.compiled.tex") is None


def test_the_chapter_holding_the_error_keeps_its_heading_and_loses_its_text():
    number, tex = without_chapter_at(TEX, 10)
    assert number == 2
    assert "Zły" not in tex and "Detal" not in tex and "Tekst." in tex
    assert "%% adk:2\n\\chapter{Metoda x1}\n\\textit{Tekst tego rozdziału nie został złożony" in tex and "wiersz 10" in tex
    assert tex.endswith("\\bibliography{references}\n\\end{document}\n")
    # The preamble and the back matter belong to no chapter.
    assert without_chapter_at(TEX, 1) is None and without_chapter_at(TEX, 13) is None


def test_chapters_are_left_out_one_at_a_time_until_the_thesis_compiles(tmp_path: Path):
    tex_path, pdf_path = tmp_path / "thesis.compiled.tex", tmp_path / "thesis.pdf"
    tex_path.write_text(TEX, encoding="utf-8")
    logs = iter(["thesis.compiled.tex:4: Undefined control sequence.", "thesis.compiled.tex:8: Missing $ inserted."])
    log = {"text": next(logs)}

    def compile_pdf(path: Path, output_pdf: Path) -> bool:
        if "Zły" not in path.read_text(encoding="utf-8"):
            output_pdf.write_bytes(b"%PDF-1.5 ok")
            return True
        log["text"] = next(logs)
        return False

    ok, excluded = compile_without_broken_chapters(tex_path, pdf_path, compile_pdf, lambda: log["text"])
    assert ok and [(e["chapter"], e["line"]) for e in excluded] == [(1, 4), (2, 8)]
    # The same chapter twice means the note did not help: stop, no endless loop.
    tex_path.write_text(TEX, encoding="utf-8")
    ok, excluded = compile_without_broken_chapters(tex_path, pdf_path, lambda *_a, **_k: False, lambda: "thesis.compiled.tex:4: x")
    assert not ok and [e["chapter"] for e in excluded] == [1]


def test_a_thesis_with_a_broken_chapter_still_gets_its_pdf_in_its_own_template(tmp_path: Path):
    ws = tmp_path / "ws"
    ws.mkdir()
    (ws / "config.py").write_text("".join(c for _, c in fx.TICTACTOE_CONFIG_AST_NODES), encoding="utf-8")
    (ws / "core.py").write_text(fx.TICTACTOE_CORE_CODE, encoding="utf-8")
    (ws / "references.bib").write_text(fx.TICTACTOE_BIBTEX, encoding="utf-8")
    (ws / "thesis.md").write_text(
        "## Rozdział 1: Wprowadzenie\n\n### 1.1 Strategia \\varepsilon-greedy\n\nAgent wybiera akcję losowo.\n\n"
        "## Rozdział 2: Metoda\n\n### 2.1 Nagrody\n\nNagroda należy do \\(\\{-1, 0, 1\\}\\.\n",
        encoding="utf-8",
    )
    pub = publish_workspace_thesis_bundle(spec=get_benchmark_task("01_rl_tictactoe"), workspace_dir=ws, template_name="thesis_plodz")
    assert pub["pdf"]["status"] == "partial", pub["pdf"]
    assert [e["chapter"] for e in pub["pdf"]["excluded_chapters"]] == [2]
    compiled = (ws / "thesis" / "thesis.compiled.tex").read_text(encoding="utf-8")
    assert "ThesisPLodz" in compiled and "IEEEtran" not in compiled
    assert "$\\varepsilon$-greedy" in compiled and "nie został złożony" in compiled
    assert (ws / "thesis" / "thesis.pdf").read_bytes()[:5] == b"%PDF-"


def test_a_broken_figure_is_reported_and_never_redrawn(tmp_path: Path, monkeypatch):
    """22.12: a figure that was no PDF was replaced by a chart with invented bars (Baseline 0.45, Proposed 0.88)."""
    from adk.tools.building import thesis_publisher

    failed = thesis_publisher.subprocess.CompletedProcess([], 1, b"", b"")
    monkeypatch.setattr(thesis_publisher.subprocess, "run", lambda *_a, **_k: failed)  # the engine itself is not the point
    (tmp_path / "figures").mkdir()
    figure = tmp_path / "figures" / "wyniki.pdf"
    figure.write_bytes(b"broken")
    tex = tmp_path / "thesis.tex"
    tex.write_text("\\includegraphics{figures/wyniki.pdf}\n", encoding="utf-8")
    assert thesis_publisher.compile_latex_to_pdf(tex) is False
    assert figure.read_bytes() == b"broken"
    assert "error: figure wyniki.pdf is not a valid PDF" in (tmp_path / "logs" / "tectonic.log").read_text(encoding="utf-8")


def test_only_the_figures_the_run_has_drawn_are_held_to_their_format(tmp_path: Path) -> None:
    """22.12: a broken figure is the figures module's to repair, unless it is an old one the author brought."""
    from adk.core.workspace_files import broken_figures

    (tmp_path / "figures").mkdir()
    for name, content in (("old.png", b"no image"), ("new.pdf", b"no image"), ("good.png", b"\x89PNG\r\n")):
        (tmp_path / "figures" / name).write_bytes(content)
    os.utime(tmp_path / "figures" / "old.png", (1000, 1000))
    assert broken_figures(tmp_path, since=2000) == ["figures/new.pdf"]


def test_a_warning_of_the_engine_is_no_error():
    """27.12: `Overfull \\hbox` stood before the real error and took a sound chapter out of the PDF."""
    log = (
        "warning: thesis.compiled.tex:303: Overfull \\hbox (0.30135pt too wide) in paragraph at lines 302--303\n"
        "error: thesis.compiled.tex:434: Missing \\endcsname inserted\n"
    )
    assert first_error(log, "thesis.compiled.tex") == (434, "Missing \\endcsname inserted")
    assert first_error(log.splitlines()[0], "thesis.compiled.tex") is None
