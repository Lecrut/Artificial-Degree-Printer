"""What the writer is given by the chapter's role, what code checks in the text it writes, and how its figures,
tables and abstract are typeset (§XLI.5 B1–B4; the thesis of 02 of 27.11 had no table, invented its results and
described file names)."""

from __future__ import annotations

import json
from pathlib import Path

from adk.hypergraph import build_from_plan
from adk.orchestration.building.writer_context import results_view, writer_material
from adk.orchestration.planning.outline import outline_violations
from adk.orchestration.verification.thesis_checks import abstract_findings, typed_number_findings
from adk.tools.building.thesis_layout import _abstract_parts, _inline_figures, _markdown_tables
from adk.tools.verification.literal_numbers import project_values, typed_project_numbers
from tests.support.planned_projects import with_plan

_RESULTS = (
    "method,metric,value,std_dev,n_runs\n"
    "random_subspace,auc_roc,0.8367806122448979,0.10112031652828664,10\n"
    "zscore,auc_roc,0.8161479591836734,0.08235822406351646,10\n"
    "random_subspace,f1_score,0.7163241671985305,0.09428285030475331,10\n"
    "zscore,f1_score,0.021957671957671957,0.0496974412912161,10\n"
)
_DETECTOR = (
    '"""Detector."""\n\nWINDOW_SIZE = 50\nN_REPETITIONS = 10\n\n\n'
    "def detect(signal: list[float]) -> list[bool]:\n"
    '    """Flags the samples whose z-score in a sliding window exceeds the threshold."""\n    ...\n'
)
_CHAPTERS = [
    {"index": 1, "title": "Wstęp", "focus": "cel", "role": "introduction"},
    {"index": 2, "title": "Metoda", "focus": "detektor", "role": "method"},
    {"index": 3, "title": "Wyniki", "focus": "porównanie", "role": "experiments"},
    {"index": 4, "title": "Wnioski", "focus": "teza", "role": "conclusions"},
]


def _project(tmp_path: Path):
    from tests.support.orchestrator_sandbox import _orch

    orch = _orch(tmp_path)
    h = with_plan(orch, {"detector.py": _DETECTOR}, "detector.py:detect", [], _CHAPTERS, ["auc_roc", "f1_score"])
    (orch.workspace_dir / "detector.py").write_text(_DETECTOR, encoding="utf-8")
    (orch.workspace_dir / "results.csv").write_text(_RESULTS, encoding="utf-8")
    return orch, h


def test_the_writer_sees_the_results_compared_by_code():
    """02 claimed "istotnie wyższe AUC i mniejszy rozrzut": the AUC difference is within the spread, the F1 one is not."""
    import tempfile

    ws = Path(tempfile.mkdtemp())
    (ws / "results.csv").write_text(_RESULTS, encoding="utf-8")
    comparisons = {c["metric"]: c for c in results_view(ws, ["results.csv"])["results"]["comparisons"]}
    assert comparisons["auc_roc"]["within_spread"] is True and comparisons["auc_roc"]["difference"] == "0.021"
    assert comparisons["f1_score"]["within_spread"] is False and comparisons["f1_score"]["higher"] == "random_subspace"


def test_each_role_gets_its_own_material(tmp_path: Path):
    orch, h = _project(tmp_path)
    blueprint = json.loads(orch.blueprint_path.read_text(encoding="utf-8"))
    material = {role: writer_material(orch.workspace_dir, h, blueprint, role, ["results.csv"], []) for role in ("introduction", "method", "experiments", "conclusions")}
    assert material["introduction"] == {}
    assert "sliding window" in material["method"]["method_concepts"]["detector.py"] and "results" not in material["method"]
    assert {"pointer": "\\ref_ast{detector.py:WINDOW_SIZE}", "value": "50"} in material["method"]["constants"]
    assert "results" in material["experiments"] and "constants" in material["experiments"]
    assert "results" in material["conclusions"] and "method_concepts" not in material["conclusions"]
    assert h.edges["N:thesis.md#ch3"].spec["role"] == "experiments" and h.edges["N:thesis.md#ch3"].spec["uses_results"]


def test_an_outline_chapter_without_a_role_goes_back_to_its_author():
    outline = {"modules": [{"file": "run.py", "purpose": "p", "depends_on": [], "provides": ["run() -> None"]}],
               "entrypoint": "run.py:run", "plots": "",
               "academic_blueprint": {"metrics": ["m"], "planned_chapters": [{"index": 1, "title": "Wstęp"}]}}
    assert any("chapter 1 has role None" in f for f in outline_violations(outline, {}, True))


def test_a_value_of_the_project_typed_into_the_text_is_reported_with_its_pointer(tmp_path: Path):
    orch, _h = _project(tmp_path)
    values = project_values(orch.workspace_dir)
    text = (
        "Okno miało 50 próbek, a AUC wyniosło 0,84 (83.7%). W rozdziale 3 i na rysunku 2 pokazano wyniki z 2024 roku.\n"
        "1. Pierwszy punkt listy.\n"
        "Według \\cite{smith2020} metoda osiąga 50 punktów.\n"
        "\\begin{tikzpicture}\\node at (0,50) {x};\\end{tikzpicture}\n"
        "Porównano dwie metody na 10 powtórzeniach.\n"
    )
    found = typed_project_numbers(text, values)
    assert any(f.startswith("50 (= \\ref_ast{detector.py:WINDOW_SIZE})") for f in found)
    assert any(f.startswith("0,84 (= \\ref_csv{results.csv:random_subspace+auc_roc:value}") for f in found)
    assert any(f.startswith("83.7%") for f in found)
    assert any(f.startswith("10 (=") and "N_REPETITIONS" in f for f in found)
    assert len(found) == 4  # chapter and figure numbers, the year, the list mark, the cited and the drawn 50 stay


def test_the_header_row_of_a_table_names_columns_and_is_not_a_typed_value():
    """§LVI P10, 02 of 4.12: "| Poziom anomalii 3 |" in a header was taken for a typed `SUBSPACE_DIMS`."""
    values = {50.0: ["\\ref_ast{detector.py:WINDOW_SIZE}"]}
    table = "| Metryka | Okno 50 |\n|---|---|\n| F1 | 50 |\n"

    assert typed_project_numbers(table, values) == ["50 (= \\ref_ast{detector.py:WINDOW_SIZE})"]  # the cell, not the header


def test_the_chapter_of_the_task_is_checked_and_the_conclusions_need_the_abstract(tmp_path: Path):
    orch, h = _project(tmp_path)
    (orch.workspace_dir / "thesis.md").write_text(
        "## Rozdział 3: Wyniki\nOkno miało 50 próbek.\n\n## Rozdział 4: Wnioski\nTeza się potwierdza.\n", encoding="utf-8"
    )
    [finding], _ = typed_number_findings(orch.workspace_dir, "thesis.md#ch3")
    assert "TYPED_PROJECT_NUMBER [thesis.md, Chapter 3]" in finding and typed_number_findings(orch.workspace_dir, "thesis.md#ch4") == ([], [])
    assert "ABSTRACT_MISSING" in abstract_findings(orch.workspace_dir, h, "thesis.md#ch4")[0]
    assert abstract_findings(orch.workspace_dir, h, "thesis.md#ch3") == []
    abstract = {"pl": "Streszczenie.", "en": "Abstract.", "keywords_pl": ["detekcja"], "keywords_en": ["detection"]}
    orch._materialize_workspace_artifact(
        "thesis.md#ch4",
        {"section_title": "Rozdział 4: Wnioski", "section_content": "Teza się potwierdza.", "abstract": abstract},
        writer={"agent": "seed_writer", "task_id": "T4"},
    )
    assert abstract_findings(orch.workspace_dir, h, "thesis.md#ch4") == []
    parts = _abstract_parts(orch.workspace_dir, "teza")
    assert parts["en"] == "Abstract." and parts["keywords_pl"] == "detekcja"


def test_the_english_abstract_must_be_english_and_an_english_document_has_only_that_one(tmp_path: Path):
    """19.12: the abstract that must be English came back in Polish; and a document in English needs no Polish one."""
    orch, h = _project(tmp_path)
    abstract_file = orch.workspace_dir / "abstract.json"
    polish_as_english = {"pl": "Streszczenie.", "en": "Celem pracy jest zbudowanie systemu, który działa już dziś.", "keywords_pl": ["a"], "keywords_en": ["b"]}
    abstract_file.write_text(json.dumps(polish_as_english, ensure_ascii=False), encoding="utf-8")
    assert "ABSTRACT_LANGUAGE" in abstract_findings(orch.workspace_dir, h, "thesis.md#ch4")[0]
    abstract_file.write_text(json.dumps({**polish_as_english, "en": "The aim is a system that works today, built and tested in Poland. " * 12 + "One city is Łódź."}), encoding="utf-8")
    assert abstract_findings(orch.workspace_dir, h, "thesis.md#ch4") == []  # a name with a Polish letter is not Polish text
    abstract_file.write_text(json.dumps({"en": "One abstract.", "keywords_en": ["detection"]}), encoding="utf-8")
    assert abstract_findings(orch.workspace_dir, h, "thesis.md#ch4", "en") == []
    assert "ABSTRACT_MISSING" in abstract_findings(orch.workspace_dir, h, "thesis.md#ch4")[0]  # a Polish document needs both
    assert _abstract_parts(orch.workspace_dir, "teza", "en")["pl"] == ""
    assert _abstract_parts(orch.workspace_dir, "teza")["en"] == "One abstract."
    abstract_file.write_text(json.dumps({"pl": "Tylko polskie."}), encoding="utf-8")
    assert _abstract_parts(orch.workspace_dir, "teza")["en"] == ""  # never the Polish text under "Abstract"


def test_a_placed_figure_and_a_markdown_table_are_typeset_where_the_text_puts_them():
    body = _inline_figures("Tekst.\n![AUC obu metod w kolejnych powtórzeniach](figures/auc.png)\nDalej.", ["figures/auc.pdf"], "\\textwidth")
    assert "\\includegraphics[width=\\textwidth,keepaspectratio]{figures/auc.pdf}" in body
    assert "\\caption{AUC obu metod w kolejnych powtórzeniach}" in body and "\\label{fig:auc}" in body
    assert _inline_figures("![x](figures/missing.png)", ["figures/auc.pdf"], "\\textwidth").strip() == ""
    table = _markdown_tables(
        "Tabela: Porównanie podejść {#tab:podejscia}\n| Podejście | Wada |\n|---|---|\n| z_score | ignoruje korelacje |\n", "\\textwidth"
    )
    assert "\\caption{Porównanie podejść}" in table and "\\label{tab:podejscia}" in table
    assert "z\\_score & \\raggedright ignoruje korelacje \\tabularnewline" in table and "|---|" not in table


_PAPERS = [
    {"key": "smith2015compression", "title": "Fast compression", "methodology": "A dictionary coder.",
     "claims": [{"id": 1, "number": "30%", "sentence": "It reduces the size to 30% of the input."}]},
    {"key": "lee2020survey", "title": "A survey", "claims": []},
]


def test_a_paper_card_keeps_the_numbers_its_abstract_reports_and_invents_nothing():
    from adk.tools.building.literature_engine import extract_paper_card_from_abstract, paper_claims

    claims = paper_claims("In 2015 we proposed a coder. It reduces the size to 30% and runs 2.5x faster. Accuracy reaches 0.91.")
    assert [c["number"] for c in claims] == ["30%", "2.5x", "0.91"] and claims[0]["sentence"].startswith("It reduces")
    card = extract_paper_card_from_abstract("A title", "We study graphs.", ["Ann Smith"])
    assert card["reported_metrics"] == "" and card["dataset"] == "" and card["abstract"] == "We study graphs."


def test_a_result_pointer_prints_a_percentage_on_request(tmp_path: Path):
    from adk.tools.verification.ref_compiler import compile_symbolic_references

    (tmp_path / "results.csv").write_text(_RESULTS, encoding="utf-8")
    for suffix, expected in ((".tex", "AUC 83.7\\% oraz 0.837."), (".md", "AUC 83.7% oraz 0.837.")):
        doc = tmp_path / f"thesis{suffix}"
        doc.write_text("AUC \\ref_csv{results.csv:random_subspace+auc_roc:value:pct} oraz \\ref_csv{results.csv:random_subspace+auc_roc:value}.", encoding="utf-8")
        comp = compile_symbolic_references(doc, tmp_path, write_compiled=False)
        assert comp["status"] == "PASS" and expected in comp["compiled_text"]


def test_a_percentage_without_its_column_is_named_as_written_with_a_fix_that_keeps_it(tmp_path: Path):
    """04 of 12.12: `…+mean_gradient_norm:pct` was reported as `…+mean_gradient_norm}`, which is not in the text; the
    writer searched for it in six answers and the run stopped."""
    from adk.tools.verification.ref_compiler import compile_symbolic_references

    (tmp_path / "results.csv").write_text(_RESULTS, encoding="utf-8")
    doc = tmp_path / "thesis.md"
    doc.write_text("AUC \\ref_csv{results.csv:random_subspace+auc_roc:pct}.", encoding="utf-8")
    [error] = compile_symbolic_references(doc, tmp_path, write_compiled=False)["errors"]
    assert error.startswith("\\ref_csv{results.csv:random_subspace+auc_roc:pct}:")
    assert "write 'results.csv:random_subspace+auc_roc:value:pct'" in error


def test_only_the_research_parameters_are_values_of_the_project(tmp_path: Path):
    """§XLI.11: "150 punktów na cal" was reported because of `FIGURE_DPI = 150` in the figures module."""
    (tmp_path / "config.py").write_text("N_EPISODES = 500\n", encoding="utf-8")
    (tmp_path / "figures.py").write_text("FIGURE_DPI = 150\n", encoding="utf-8")
    values = project_values(tmp_path, "config.py")
    assert typed_project_numbers("Rysunki mają 150 punktów na cal.", values) == []
    assert typed_project_numbers("Agent uczył się przez 500 epizodów.", values) == ["500 (= \\ref_ast{config.py:N_EPISODES})"]


def test_template_latex_in_a_chapter_is_reported_and_never_reaches_the_pdf(tmp_path: Path):
    """02 of 28.11: an abstract with `otherlanguage` pasted into a chapter stopped the PDF three times (§XLII.3.4)."""
    from adk.orchestration.verification.thesis_checks import front_matter_findings
    from adk.tools.building.thesis_layout import _strip_front_matter

    body = (
        "Wnioski są takie.\n\n\\begin{abstract}\nStreszczenie.\n\\end{abstract}\n\n"
        "\\begin{otherlanguage}{english}\n\\begin{abstract}\nAbstract.\n\\end{abstract}\n\\end{otherlanguage}\n"
        "\\maketitle\nKoniec $x^2$.\n"
    )
    (tmp_path / "thesis.md").write_text("## Rozdział 5: Wnioski\n" + body, encoding="utf-8")
    [finding] = front_matter_findings(tmp_path, "thesis.md#ch5")
    assert "FRONT_MATTER_IN_CHAPTER [thesis.md, Chapter 5]" in finding and "\\begin{otherlanguage}" in finding
    stripped = _strip_front_matter(body)
    assert "abstract" not in stripped and "otherlanguage" not in stripped and "maketitle" not in stripped
    assert "Wnioski są takie." in stripped and "Koniec $x^2$." in stripped


def test_a_latex_error_is_located_in_its_chapter(tmp_path: Path):
    """02 of 28.11: three rebuilds got the tail of the tectonic log and changed nothing (§XLII.3.3)."""
    from adk.orchestration.verification.factual_audit import pdf_error_location

    (tmp_path / "thesis.md").write_text("## Rozdział 1: Wstęp\nA.\n\n## Rozdział 5: Wnioski\nB.\n", encoding="utf-8")
    tex = ["\\documentclass{x}", "\\begin{document}", "\\chapter{Wstęp}", "A.", "\\chapter{Wnioski}", "B.",
           "\\begin{otherlanguage}{english}", "\\end{document}"]
    (tmp_path / "thesis.compiled.tex").write_text("\n".join(tex), encoding="utf-8")
    located = pdf_error_location("x\nerror: thesis.compiled.tex:7: Not loaded\ny", tmp_path)
    assert "thesis.md#ch5" in located and "Not loaded" in located and "otherlanguage" in located
    assert "outside the chapters" in pdf_error_location("error: thesis.compiled.tex:1: Undefined", tmp_path)
    assert pdf_error_location("no error line here", tmp_path) == ""
    # 03 of 1.12: the warnings before the error stopped nothing; the error is the one reported (§LIII).
    log = "warning: thesis.compiled.tex:1: Underfull \\hbox (badness 3849)\nerror: thesis.compiled.tex:7: Not loaded"
    assert "thesis.md#ch5" in pdf_error_location(log, tmp_path) and "Underfull" not in pdf_error_location(log, tmp_path)


def test_a_number_joined_to_a_word_is_a_term_and_the_same_number_alone_is_a_value():
    """03 of 1.12: "an 8-connected grid" was `SEEDS = 8` and failed chapter 3 nineteen times (§LIII)."""
    values = {8.0: ["\\ref_ast{params.py:SEEDS}"]}
    assert typed_project_numbers("The grid is 8-connected, with 8-directional moves.", values) == []
    assert typed_project_numbers("The experiment used 8 seeds.", values) == ["8 (= \\ref_ast{params.py:SEEDS})"]


def test_numbering_is_a_place_and_a_small_whole_number_is_only_a_warning():
    """03 of 10.12: `WEIGHT_VALUES = 2` failed chapter 2 on "Theorem 2" / "Case 2" to the end of the run; 01 failed
    on "(2)" of a list and on the card game "Big 2" next to a citation (§LXVII.3)."""
    from adk.tools.verification.literal_numbers import literature_numbers_without_pointer

    values = {2.0: ["\\ref_ast{config.py:WEIGHT_VALUES}"], 500.0: ["\\ref_ast{config.py:N_EPISODES}"]}
    assert typed_project_numbers("**Theorem 2 (Consistency).** \\emph{Case~2: Diagonal step.} Twierdzenie 2 i krok 2.", values) == []
    small: list[str] = []
    assert typed_project_numbers("Warunki: (1) każda para, (2) współczynnik. Agent grał 500 epizodów.", values, small=small) == [
        "500 (= \\ref_ast{config.py:N_EPISODES})"]
    assert small == ["2 (= \\ref_ast{config.py:WEIGHT_VALUES})"]
    cited: list[str] = []
    assert literature_numbers_without_pointer("Praca \\cite{patwa2026selfplay} bada grę Big 2.", small=cited) == [] and len(cited) == 1
    assert literature_numbers_without_pointer("W \\cite{ozbek2026robustness} szum od 1\\% do 10\\%.", small=[]) != []  # a percent fails


def test_a_writer_section_must_be_a_planned_chapter_or_a_numbered_subsection():
    """03 of 1.12: `### III. Methodology` and `A. Problem Formulation…` were appended as chapters of their own; the
    thesis grew to 15 chapters and `\\section{\\subsection{…}}` stopped the PDF (§LIII)."""
    from adk.orchestration.building.document_write import _misplaced_section, _numbered_chapter_title

    plan = [{"index": i, "title": t} for i, t in enumerate(["Introduction", "Related Work", "Methodology"], 1)]
    assert _numbered_chapter_title("### III. Methodology", plan) == "Rozdział 3: Methodology"
    for placed in ("Rozdział 3: Methodology", "3.2 Experimental Setup", "Related Work"):
        assert _misplaced_section(_numbered_chapter_title(placed, plan), plan) == ""
    for misplaced in ("A. Problem Formulation", "Rozdział 12: Methodology"):
        finding = _misplaced_section(_numbered_chapter_title(misplaced, plan), plan)
        assert "nothing was saved" in finding and "Rozdział 3: Methodology" in finding


def test_a_claim_is_a_result_not_a_name_or_a_place_of_the_paper():
    from adk.tools.building.literature_engine import paper_claims

    claims = paper_claims("We fine-tune ResNet-50 and GPT-4 on COVID-19 scans. Accuracy improves by 12.5% over 3 baselines in Section 4.")
    assert [c["number"] for c in claims] == ["12.5%", "3"]


def test_a_sentence_with_only_a_literature_pointer_types_no_other_number():
    from adk.tools.verification.literal_numbers import literature_numbers_without_pointer

    found = literature_numbers_without_pointer("Metoda osiąga \\ref_lit{smith2015compression:1} przy 0.42 s na plik.")
    assert len(found) == 1 and found[0].startswith("0.42")


def test_a_number_of_the_literature_is_the_papers_own_claim(tmp_path: Path):
    from adk.tools.building.literature_engine import LITERATURE_FILE
    from adk.tools.verification.literal_numbers import literature_numbers_without_pointer
    from adk.tools.verification.ref_compiler import compile_symbolic_references

    (tmp_path / LITERATURE_FILE).write_text(json.dumps(_PAPERS), encoding="utf-8")
    (tmp_path / "thesis.tex").write_text("Rozmiar zmniejszono do \\ref_lit{smith2015compression:1}. Zob. \\ref_lit{smith2015compression:9}.", encoding="utf-8")
    comp = compile_symbolic_references(tmp_path / "thesis.tex", tmp_path, write_compiled=False)
    assert "Rozmiar zmniejszono do 30\\%~\\cite{smith2015compression}." in comp["compiled_text"]
    assert any("no such claim" in e and "1=30%" in e for e in comp["errors"])
    typed = literature_numbers_without_pointer("Smith \\cite{smith2015compression} uzyskał 30% w 2015 roku. Inni \\cite{lee2020survey} \\ref_lit{smith2015compression:1}.")
    assert len(typed) == 1 and typed[0].startswith("30%")


def test_the_baseline_names_a_paper_the_planner_read():
    outline = {"modules": [{"file": "run.py", "purpose": "p", "depends_on": [], "provides": ["run() -> None"]}],
               "entrypoint": "run.py:run", "plots": "",
               "academic_blueprint": {"metrics": ["m"], "planned_chapters": [{"index": 1, "title": "Wstęp", "role": "introduction"}]}}
    keys = {"smith2015compression"}
    assert any("baseline_source" in f for f in outline_violations(outline, {}, True, keys))
    for source in ("smith2015compression", "none: no paper reproduces on tabular data"):
        outline["academic_blueprint"]["baseline_source"] = source
        assert not any("baseline_source" in f for f in outline_violations(outline, {}, True, keys))


def test_the_outline_names_the_home_of_the_research_parameters():
    outline = {"modules": [{"file": "run.py", "purpose": "p", "depends_on": [], "provides": ["run() -> None"]}],
               "entrypoint": "run.py:run", "plots": "",
               "academic_blueprint": {"metrics": ["m"], "planned_chapters": [{"index": 1, "title": "Wstęp", "role": "introduction"}]}}
    assert any("academic_blueprint.parameters" in f for f in outline_violations(outline, {}, True))
    outline["academic_blueprint"]["parameters"] = "run.py"
    assert not any("academic_blueprint.parameters" in f for f in outline_violations(outline, {}, True))
    assert not any("parameters" in f for f in outline_violations({**outline, "academic_blueprint": {}}, {}, False))  # no thesis


def test_each_role_reads_the_papers_it_needs(tmp_path: Path):
    from adk.orchestration.building.writer_context import papers_view
    from adk.tools.building.literature_engine import LITERATURE_FILE

    (tmp_path / LITERATURE_FILE).write_text(json.dumps(_PAPERS), encoding="utf-8")
    literature = papers_view(tmp_path, "literature", "")["papers"]
    assert {p["key"] for p in literature} == {"smith2015compression", "lee2020survey"} and literature[0]["methodology"]
    assert papers_view(tmp_path, "method", "smith2015compression")["papers"][0]["key"] == "smith2015compression"
    assert papers_view(tmp_path, "experiments", "")["papers"] == [{"key": "smith2015compression", "title": "Fast compression", "claims": _PAPERS[0]["claims"]}]


def test_the_hypergraph_keeps_the_old_guess_only_for_a_plan_without_roles():
    h, _ = build_from_plan({}, None, [], [{"index": 1, "title": "Wyniki", "focus": "x"}, {"index": 2, "title": "Wyniki", "focus": "x", "role": "introduction"}], [])
    assert h.edges["N:thesis.md#ch1"].spec["uses_results"] is True and "role" not in h.edges["N:thesis.md#ch1"].spec
    assert h.edges["N:thesis.md#ch2"].spec["uses_results"] is False


def test_math_formulas_never_trigger_typed_project_numbers_and_findings_quote_the_sentence(tmp_path: Path):
    """§XLVI H1: `Z_THRESHOLD = 2.0` caused 15 failures on `$F_1 = 2 ...$`, `$\\|x\\|_2$` and `$\\sigma^2$`."""
    (tmp_path / "params.py").write_text("Z_THRESHOLD = 2.0\n", encoding="utf-8")
    (tmp_path / "thesis.md").write_text(
        "## Rozdział 3: Metodologia\n"
        "Normę definiuje wzór $$\\|\\boldsymbol{x}_t\\|_2 = \\sqrt{\\sum_{j=1}^{D} x_{t,j}^2}$$ oraz $\\frac{K}{2}$.\n"
        "Miara $F_1 = 2 \\cdot \\frac{P \\cdot R}{P + R}$ i niepewność $\\sqrt{\\sigma_1^2 + \\sigma_2^2}$ są bezwymiarowe.\n"
        "\\begin{equation}z_t = (x_t - \\mu)^2 / \\sigma^2\\end{equation}\n",
        encoding="utf-8",
    )
    assert typed_number_findings(tmp_path, "thesis.md#ch3", parameters="params.py") == ([], [])
    (tmp_path / "thesis.md").write_text(
        "## Rozdział 3: Metodologia\nPróg detekcji ustawiono na 2.0 odchylenia standardowego.\n", encoding="utf-8"
    )
    [finding], _ = typed_number_findings(tmp_path, "thesis.md#ch3", parameters="params.py")
    assert "2.0 (= \\ref_ast{params.py:Z_THRESHOLD})" in finding and "Próg detekcji ustawiono na 2.0" in finding


def test_recent_literature_search_and_benchmark_prompt_use_dynamic_year(monkeypatch):
    from adk.benchmarks.inputs import federated_benchmark_prompt
    from adk.tools.building import literature_engine

    seen_urls: list[str] = []

    class _Resp:
        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return False

        def read(self) -> bytes:
            return (
                b'<?xml version="1.0" encoding="UTF-8"?><feed xmlns="http://www.w3.org/2005/Atom">'
                b"<entry><id>http://arxiv.org/abs/2701.00001v1</id><published>2027-02-01T00:00:00Z</published>"
                b"<title>Federated Optimization</title><summary>We propose adaptive FedProx.</summary>"
                b"<author><name>Jan Kowalski</name></author></entry></feed>"
            )

    monkeypatch.setattr(literature_engine, "_ARXIV_CACHE", {})
    monkeypatch.setattr(literature_engine.urllib.request, "urlopen", lambda req, timeout=10.0: (seen_urls.append(req.full_url), _Resp())[1])  # noqa: ARG005
    cards = literature_engine.search_arxiv_only("Federated Learning Optimization", stage="discoverer", year=2027)
    assert cards and cards[0]["year"] == "2027"
    assert "submittedDate:[202401010000+TO+202712312359]" in seen_urls[0]
    assert "(2024–2027)" in federated_benchmark_prompt(2027)
