"""The tools that change files: the AST editor with its syntax guard, the document editor (sections, chapters, dangling pointers) and the repair of code a model escaped twice or indented wrongly."""

from __future__ import annotations

from pathlib import Path

from adk.tools.building import edit_ast_node, edit_document_section

_HOST = "class Agent:\n    def update(self, x: int) -> int:\n        return 0\n"


def _edit(tmp_path: Path, code: str) -> tuple[dict, str]:
    target = tmp_path / "agent.py"
    target.write_text(_HOST, encoding="utf-8")
    res = edit_ast_node(target, "Agent.update", code)
    return res, target.read_text(encoding="utf-8")


def test_ast_editor_and_syntax_guard(tmp_path: Path):
    target_py = tmp_path / "config.py"
    res1 = edit_ast_node(target_py, "LEARNING_RATE", "LEARNING_RATE: float = 0.01\n")
    assert res1["status"] == "ok"
    assert res1["guard"] == "SYNTAX_GUARD_PASSED"

    res1_replace = edit_ast_node(target_py, "LEARNING_RATE", "LEARNING_RATE: float = 0.02\n")
    assert res1_replace["status"] == "ok"
    assert res1_replace["action"] == "replaced"
    assert "0.02" in target_py.read_text(encoding="utf-8")

    res2 = edit_ast_node(target_py, "compute", "def compute(x: int) -> int:\n    return x * 2\n")
    assert res2["status"] == "ok"
    assert "def compute" in target_py.read_text(encoding="utf-8")

    bad_res = edit_ast_node(target_py, "compute", "def compute(x:\n    return x\n")
    assert bad_res["status"] == "error"
    assert bad_res["guard"] == "SYNTAX_GUARD_REJECTED"
    assert "return x * 2" in target_py.read_text(encoding="utf-8")


def test_doc_editor_preserves_other_sections(tmp_path: Path):
    doc_md = tmp_path / "thesis.md"
    edit_document_section(doc_md, "Introduction", "Initial intro text.")
    edit_document_section(doc_md, "Methodology", "Using \\ref_ast{config.py:LEARNING_RATE}.")
    edit_document_section(doc_md, "Introduction", "Updated intro text.")

    content = doc_md.read_text(encoding="utf-8")
    assert "Updated intro text." in content
    assert "Initial intro text." not in content
    assert "\\ref_ast{config.py:LEARNING_RATE}" in content


def test_doc_editor_canonical_chapters_and_subsections(tmp_path: Path):
    doc_md = tmp_path / "thesis_sub.md"
    # 1. Two-stage literature review (2.1 then 2.2 under slightly different Chapter 2 titles)
    edit_document_section(
        doc_md,
        "Rozdział 2: Analiza Stanu Wiedzy i Podstawy",
        "### 2.1 Fundamenty Teoretyczne\nTekst 2.1 z cytowaniem \\cite{bellman1957}.",
    )
    edit_document_section(
        doc_md,
        "Rozdział 2: Analiza Stanu Wiedzy",
        "### 2.2 Najnowsze Osiągnięcia SOTA\nTekst 2.2 z cytowaniem \\cite{wang2024}.",
    )
    text = doc_md.read_text(encoding="utf-8")
    assert text.count("## Rozdział 2") == 1
    assert "### 2.1 Fundamenty Teoretyczne" in text
    assert "### 2.2 Najnowsze Osiągnięcia SOTA" in text

    # 2. Granular subsection tasks (3.1 and 3.2) grouped under Rozdział 3
    edit_document_section(doc_md, "3.1 Architektura Systemu", "Opis modułów architektury.")
    edit_document_section(doc_md, "3.2 Formalizm Matematyczny", "Równania modelu.")
    text = doc_md.read_text(encoding="utf-8")
    assert "## Rozdział 3" in text
    assert "### 3.1 Architektura Systemu" in text
    assert "### 3.2 Formalizm Matematyczny" in text

    # 3. Replacing a subsection on retry (3.2_FIX) without wiping 3.1
    edit_document_section(doc_md, "3.2 Formalizm Matematyczny", "Poprawione równania modelu.")
    text = doc_md.read_text(encoding="utf-8")
    assert "### 3.1 Architektura Systemu" in text
    assert "Poprawione równania modelu." in text
    assert "Równania modelu." not in text.replace("Poprawione równania modelu.", "")

    edit_document_section(
        doc_md,
        "Rozdział 5: Wyniki Eksperymentów",
        "## Rozdział 5: Wyniki Eksperymentów\nPierwsza wersja.\n\n## Rozdział 5: Wyniki Eksperymentów\nDruga wersja.",
    )
    text = doc_md.read_text(encoding="utf-8")
    assert sum(1 for line in text.splitlines() if line.startswith("## Rozdział 5")) == 1
    assert "Druga wersja." in text


def test_doc_editor_keeps_dangling_refs_for_the_symbolic_audit(tmp_path: Path):
    """A pointer that does not resolve must stay visible and fail the audit, not vanish and leave a hole."""
    from adk.tools.verification import compile_symbolic_references

    (tmp_path / "config.py").write_text("ALPHA = 0.2\n", encoding="utf-8")
    (tmp_path / "results.csv").write_text("method,win_rate\nbaseline_random,0.4\n", encoding="utf-8")
    doc = tmp_path / "thesis.md"
    edit_document_section(
        doc,
        "Wyniki",
        "Stare \\ref_csv{results.csv:baseline:win_rate} i dobre \\ref_csv{results.csv:baseline_random:win_rate} oraz \\ref_ast{config.py:ALPHA}.",
    )
    text = doc.read_text(encoding="utf-8")
    assert "baseline:win_rate" in text
    assert "baseline_random:win_rate" in text
    assert "config.py:ALPHA" in text

    compiled = compile_symbolic_references(doc, tmp_path, write_compiled=False)
    assert compiled["status"] == "FAIL"
    assert any("baseline" in err for err in compiled["errors"])


def test_a_method_whose_body_is_deeper_than_its_docstring_is_aligned(tmp_path: Path):
    """2026-11-18: 37 of 53 repair answers had the body indented as inside the class, the docstring not."""
    code = 'def update(self, x: int) -> int:\n    """Doubles x."""\n        y = x * 2\n        return y\n'
    res, text = _edit(tmp_path, code)
    assert res["status"] == "ok" and "return y" in text
    ns: dict = {}
    exec(text, ns)
    assert ns["Agent"]().update(3) == 6


def test_an_indented_def_with_doctest_lines_at_column_zero_is_dedented(tmp_path: Path):
    code = '    def update(self, x: int) -> int:\n        """Doubles x.\n\n>>> Agent().update(1)\n2\n    """\n        return x * 2\n'
    res, text = _edit(tmp_path, code)
    assert res["status"] == "ok" and ">>> Agent().update(1)" in text


def test_code_escaped_twice_is_unescaped(tmp_path: Path):
    code = 'def update(self, x: int) -> int:\\n    \\"\\"\\"Doubles x.\\"\\"\\"\\n    return x * 2\\n'
    assert "\n" not in code
    res, text = _edit(tmp_path, code)
    assert res["status"] == "ok" and "return x * 2" in text


def test_a_real_syntax_error_names_the_line_and_its_indentation(tmp_path: Path):
    res, text = _edit(tmp_path, "def update(self, x: int) -> int:\n    y = (x\n    return y\n")
    assert res["status"] == "error" and "at line" in res["error"] and text == _HOST


def test_document_context_uses_target_anchor_and_editor_protects_existing_subsections(tmp_path: Path):
    """§XLVI H3: `V5_4` on `thesis.md#ch5` got only outline+tail (or Chapter 1 when a finding mentioned Rozdział 1),
    and a short chapter lead-in without `###` wiped `### 3.1..3.2`."""
    from adk.orchestration.building.builder import _document_context

    doc = tmp_path / "thesis.md"
    edit_document_section(doc, "Rozdział 1: Wstęp", "Treść wstępu " * 40)
    edit_document_section(doc, "3.1 Architektura", "Szczegółowy opis architektury systemu " * 30)
    edit_document_section(doc, "3.2 Algorytm", "Szczegółowy opis algorytmu detekcji " * 30)
    edit_document_section(doc, "Rozdział 5: Wnioski", "Kluczowe wnioski końcowe " * 40)

    ctx = _document_context(
        doc.read_text(encoding="utf-8"),
        "Revise thesis.md#ch5 after review: align conclusions with Rozdział 1.",
        target_node="thesis.md#ch5",
    )
    assert "[CURRENT CONTENT OF CHAPTER 5]:" in ctx and "Kluczowe wnioski końcowe" in ctx

    edit_document_section(doc, "Rozdział 3: Metodologia", "Krótki akapit wprowadzający do rozdziału trzeciego.")
    after = doc.read_text(encoding="utf-8")
    assert "Krótki akapit wprowadzający" in after
    assert "### 3.1 Architektura" in after and "### 3.2 Algorytm" in after


def test_an_unnumbered_heading_inside_a_section_does_not_end_it(tmp_path: Path):
    """01 of 12.12: an unnumbered `### Przestrzeń akcji` in 3.1 ended the section there, so each rewrite of 3.1 left
    the old tail below the new text; chapter 3 grew to 51 headings."""
    target = tmp_path / "thesis.md"
    target.write_text("## Rozdział 3: Metoda\n\n### 3.1 Środowisko\nstary\n\n### 3.2 Agent\nb\n", encoding="utf-8")
    edit_document_section(target, "3.1 Środowisko", "wersja A\n\n### Przestrzeń akcji\nA-akcje")
    edit_document_section(target, "3.1 Środowisko", "wersja B\n\n### Przestrzeń akcji\nB-akcje")
    text = target.read_text(encoding="utf-8")
    assert "A-akcje" not in text and "stary" not in text and text.count("Przestrzeń akcji") == 1
    assert "#### Przestrzeń akcji\nB-akcje" in text and "### 3.2 Agent\nb" in text


def test_a_rewrite_of_a_section_drops_the_tails_an_older_editor_left(tmp_path: Path):
    target = tmp_path / "thesis.md"
    broken = "## Rozdział 3: Metoda\n\n### 3.1 Środowisko\nnowy\n\n### Przestrzeń akcji\nstary ogon\n\n### 3.2 Agent\nb\n"
    target.write_text(broken, encoding="utf-8")
    edit_document_section(target, "3.1 Środowisko", "całość od nowa")
    assert target.read_text(encoding="utf-8") == "## Rozdział 3: Metoda\n\n### 3.1 Środowisko\ncałość od nowa\n\n### 3.2 Agent\nb\n"
