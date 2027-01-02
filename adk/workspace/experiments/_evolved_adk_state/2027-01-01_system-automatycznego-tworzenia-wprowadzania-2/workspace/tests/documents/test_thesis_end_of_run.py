"""The end of a run (§XLVII, runs of 30.11): a PDF repair finds its chapter during the run, a paper's chapter headings
are chapters, a rewrite of the whole thesis cannot drop chapters, math outside `$` is caught before LaTeX, and the
writer's results fit its context."""

from __future__ import annotations

import json
from pathlib import Path

from adk.benchmarks import get_benchmark_task
from adk.orchestration.building.document_write import _chapters_lost, _numbered_chapter_title
from adk.orchestration.building.writer_context import results_view
from adk.orchestration.verification.factual_audit import _chapter_number, _error_excerpt, pdf_error_location
from adk.tools.building.doc_editor import _extract_canonical_chapter_num, _extract_subsection_nums
from adk.tools.building.template_manager import render_template_latex
from adk.tools.verification.ref_compiler import compile_symbolic_references, escaped_newlines


def test_a_latex_error_of_the_run_is_located_in_its_chapter_of_a_thesis_template(tmp_path: Path):
    """02 and 04: the run compiles `thesis.tex` (only publishing compiles `thesis.compiled.tex`), so no repair knew its
    chapter; in the thesis template `###` becomes `\\section`, which is no chapter."""
    (tmp_path / "thesis.md").write_text(
        "## Rozdział 1: Wstęp\nA.\n\n### 1.1 Cel\nB.\n\n## Rozdział 2: Metoda\nC.\n", encoding="utf-8"
    )
    tex = ["\\documentclass{x}", "\\begin{document}", "\\chapter{Wstęp}", "A.", "\\section{1.1 Cel}", "B.",
           "\\chapter{Metoda}", "\\node (a) [below=of b] {x};", "\\end{document}"]
    (tmp_path / "thesis.tex").write_text("\n".join(tex), encoding="utf-8")
    located = pdf_error_location("x\nerror: thesis.tex:8: Package PGF Math Error\ny", tmp_path)
    assert "thesis.md#ch2" in located and "below=of" in located


def test_an_undefined_command_is_named_and_an_escaped_line_break_is_explained(tmp_path: Path):
    """02 of 4.12 (G3): the repair saw only the passage of `\\ndla` and moved words around for three generations."""
    (tmp_path / "thesis.md").write_text("## Rozdział 1: Wstęp\nA.\n", encoding="utf-8")
    tex = ["\\documentclass{x}", "\\begin{document}", "\\chapter{Wstęp}", "\\node (z) {Z-score\\ndla};", "\\end{document}"]
    (tmp_path / "thesis.tex").write_text("\n".join(tex), encoding="utf-8")
    log = "error: thesis.tex:4: Undefined control sequence\n! Undefined control sequence.\nl.4 \\node (z) {Z-score\\ndla\n"
    located = pdf_error_location(log, tmp_path)
    assert "The undefined command is \\ndla." in located and "write \\\\" in located


def test_an_escaped_line_break_is_a_text_problem_but_latex_commands_on_n_are_not():
    text = "\\node (a) {Dane\\n$X$}; \\node (b) {Z-score\\ndla}; \\noindent $a \\neq b$, \\newline \\nu"
    assert [hit for _, hit in escaped_newlines(text)] == ["\\n", "\\ndla"]
    assert escaped_newlines("tekst \\\\ndla w tabeli") == []  # a doubled backslash is its own problem


def test_the_pdf_repair_gets_the_error_not_the_tail_of_the_log():
    log = "LaTeX Warning: Citation `a' undefined.\n" * 50 + "! Missing $ inserted.\n<inserted text>\n$\nl.108 ... \\mu = x\n"
    excerpt = _error_excerpt(log)
    assert excerpt.startswith("! Missing $ inserted.") and "l.108" in excerpt and "Citation" not in excerpt
    assert _error_excerpt("no error at all") == "no error at all"


def test_a_papers_chapter_headings_are_chapters_and_its_subsections_are_not():
    """04: `## IV. Eksperymenty i wyniki` with `## IV.1 …` was no chapter; chapter 5 was sorted before it."""
    assert _chapter_number("Section III: Method") == 3 and _chapter_number("IV. Eksperymenty i wyniki") == 4
    assert _chapter_number("IV.1 Protokół") is None
    assert _extract_canonical_chapter_num("IV. Eksperymenty i wyniki") == 4
    assert _extract_canonical_chapter_num("IV.1 Protokół") is None
    assert _extract_subsection_nums("IV.1 Protokół") == (4, "IV.1")

    planned = [{"index": 3, "title": "Metodologia"}, {"index": 4, "title": "Eksperymenty i wyniki"}]
    assert _numbered_chapter_title("IV. Eksperymenty i wyniki", planned) == "Rozdział 4: Eksperymenty i wyniki"
    assert _numbered_chapter_title("Section III: Metodologia", planned) == "Rozdział 3: Metodologia"
    assert _numbered_chapter_title("Section V: Wnioski", planned) == "Rozdział 5: Wnioski"
    assert _numbered_chapter_title("Rozdział 2: Przegląd", planned) == "Rozdział 2: Przegląd"
    assert _numbered_chapter_title("Wstęp", planned) == "Wstęp"
    # 03: `\subsection{2.1 …}` as a title became a chapter `## \subsection{…}` and `\section{\subsection{…}}` in the PDF.
    assert _numbered_chapter_title("\\subsection{2.1 Metryka oktylowa}", planned) == "2.1 Metryka oktylowa"


def test_a_rewrite_of_the_whole_thesis_may_not_drop_chapters():
    """03, `Q2_PDF`: a blind PDF repair replaced 11 chapters with one LaTeX document and the gate wrote it."""
    thesis = "## Rozdział 1: Wstęp\nA.\n\n## Rozdział 2: Metoda\nB.\n"
    assert _chapters_lost(thesis, "\\title{X}\n\\begin{abstract}x\\end{abstract}\n\\section{Wstęp}\nA.") == [1, 2]
    assert _chapters_lost(thesis, thesis.replace("A.", "A, poprawione.")) == []


def test_greek_letters_outside_math_are_caught_before_latex(tmp_path: Path):
    """04: `\\mu = \\ref_ast{params.py:MU_FEDPROX}` in prose passed the chapter and stopped the PDF."""
    bad = tmp_path / "bad.md"
    bad.write_text("Przy parametrze \\mu = 0,5 oraz \\alpha.\n", encoding="utf-8")
    res_bad = compile_symbolic_references(bad, tmp_path, write_compiled=False)
    assert any("Math command outside math mode" in e and "\\mu" in e for e in res_bad["errors"])

    good = tmp_path / "good.md"
    good.write_text("Przy parametrze $\\mu$ oraz $\\alpha \\le 1$; \\label i \\textbf{x} to nie matematyka.\n", encoding="utf-8")
    assert not any("Math command" in e for e in compile_symbolic_references(good, tmp_path, write_compiled=False)["errors"])


def test_many_methods_are_compared_with_their_neighbours_not_pairwise(tmp_path: Path):
    """03: 72 methods gave 2322 comparisons (351k characters), over the model's context."""
    rows = "".join(f"m{i},cost,{10 - i},0.1,5\n" for i in range(8))
    (tmp_path / "results.csv").write_text("method,metric,value,std_dev,n_runs\n" + rows, encoding="utf-8")
    comparisons = results_view(tmp_path, ["results.csv"])["results"]["comparisons"]
    assert len(comparisons) == 7 and all(c["difference"] == "1" for c in comparisons)

    (tmp_path / "results.csv").write_text("method,metric,value\na,cost,1\nb,cost,2\nc,cost,3\n", encoding="utf-8")
    assert len(results_view(tmp_path, ["results.csv"])["results"]["comparisons"]) == 3


def test_the_thesis_template_loads_the_tikz_libraries_the_writer_uses(tmp_path: Path):
    """02: `\\node [below=of input]` stopped the PDF: the class loads TikZ without `positioning`."""
    tex = render_template_latex(spec=get_benchmark_task("02_ml_anomaly_detection"), workspace_dir=tmp_path, template_name="thesis_plodz")
    assert "\\usetikzlibrary{positioning" in tex.read_text(encoding="utf-8")


def test_the_method_chapter_needs_a_diagram_in_a_figure_the_text_refers_to(tmp_path: Path):
    """§L: no thesis of 30.11 kept a diagram; the writers of 01 and 03 drew none, and a bare `tikzpicture` (no caption,
    no label) cannot be referred to."""
    from adk.mocks.agents import METHOD_DIAGRAM
    from adk.orchestration import agent_texts as texts
    from adk.orchestration.verification.thesis_checks import diagram_findings
    from tests.support.orchestrator_sandbox import _orch
    from tests.support.planned_projects import with_plan

    orch = _orch(tmp_path)
    chapters = [{"index": 1, "title": "Wstęp", "role": "introduction"}, {"index": 2, "title": "Metoda", "role": "method"}]
    h = with_plan(orch, {"core.py": "def value() -> int:\n    return 1\n"}, None, [], chapters)
    thesis = orch.workspace_dir / "thesis.md"

    def found(method_text: str) -> list[str]:
        thesis.write_text(f"## Rozdział 1: Wstęp\nA.\n\n## Rozdział 2: Metoda\n{method_text}\n", encoding="utf-8")
        return diagram_findings(orch.workspace_dir, h, "thesis.md#ch2")

    assert "DIAGRAM_MISSING [thesis.md#ch2]" in found("Opis metody bez rysunku.")[0]
    bare = "Opis.\n\\begin{tikzpicture}\\node (a) {A};\\end{tikzpicture}"
    assert found(bare)  # a picture of the writer's own, without a caption and a label
    assert found(METHOD_DIAGRAM.replace("Rysunek~\\ref{fig:method_flow}", "rysunek poniżej"))  # never referred to
    assert found("Opis." + METHOD_DIAGRAM) == []
    assert diagram_findings(orch.workspace_dir, h, "thesis.md#ch1") == []  # only the method chapter
    assert any("diagram of the method" in d for d in texts.done_when_document(True, "method"))


_EXPERIMENT = 'def run_experiment() -> None:\n    """Write results.csv: cost per method."""\n    ...\n'


def _results_chapter(tmp_path: Path, rows: str):
    """03 of 30.11 in small: the results chapter verified against `dijkstra`, then a re-plan renames the methods."""
    from adk.orchestration.common import _RunState
    from tests.support.orchestrator_sandbox import _orch
    from tests.support.planned_projects import with_plan

    orch = _orch(tmp_path)
    chapters = [{"index": 1, "title": "Wyniki", "role": "experiments"}]
    with_plan(orch, {"experiment.py": _EXPERIMENT}, "experiment.py:run_experiment", [], chapters, ["cost"])
    (orch.workspace_dir / "experiment.py").write_text(_EXPERIMENT, encoding="utf-8")
    (orch.workspace_dir / "results.csv").write_text("method,metric,value\n" + rows, encoding="utf-8")
    (orch.workspace_dir / "thesis.md").write_text(
        "## Rozdział 1: Wyniki\nKoszt Dijkstry: \\ref_csv{results.csv:dijkstra+cost:value}.\n", encoding="utf-8"
    )
    orch._record_citations()
    orch._set_vertex_state("thesis.md#ch1", "verified", by="test")
    tasks = [{"task_id": "T2", "target_node": "thesis.md#ch1", "assigned_agent": "seed_writer", "status": "DONE", "description": "Chapter 1"}]
    return orch, _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=tasks)


def test_new_results_send_back_a_verified_chapter_whose_pointers_broke_with_the_rows_there_are_now(tmp_path: Path):
    """§LI: the hypergraph knew the chapter cites results.csv (its N bag) and never checked its pointers on new results."""
    orch, state = _results_chapter(tmp_path, "dijkstra,cost,10\nastar,cost,7\n")
    (orch.workspace_dir / "results.csv").write_text("method,metric,value\ndijkstra_size16,cost,10\nastar_size16,cost,7\n", encoding="utf-8")
    orch._record_data_produced()
    assert orch._project_h().vertices["thesis.md#ch1"].state == "stale"
    assert orch._requeue_stale_chapters(state) == ["T2"]
    description = state.tasks[0]["description"]
    assert "dijkstra+cost" in description and "Closest rows now: dijkstra_size16+cost" in description


def test_a_results_chapter_verified_before_any_results_is_checked_when_they_come(tmp_path: Path):
    """§LI: verified with no conclusions, its fingerprint was None — read as "cites no results" — and never compared.
    Now it holds its pointer with no value yet (D, 7.12), and the first value is a change."""
    orch, _state = _results_chapter(tmp_path, "")
    assert json.loads(orch._project_h().edges["N:thesis.md#ch1"].fingerprint or "null") == {"\\ref_csv{results.csv:dijkstra+cost:value}": None}
    (orch.workspace_dir / "results.csv").write_text("method,metric,value\ndijkstra,cost,10\nastar,cost,7\n", encoding="utf-8")
    orch._record_data_produced()
    assert orch._project_h().vertices["thesis.md#ch1"].state == "stale"
