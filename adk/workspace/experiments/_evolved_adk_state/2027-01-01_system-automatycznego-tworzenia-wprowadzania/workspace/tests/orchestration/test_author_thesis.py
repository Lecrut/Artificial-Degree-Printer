"""The author's unfinished LaTeX thesis becomes thesis.md (§LXXVIII)."""

from pathlib import Path

from adk.tools.building.author_thesis import chapters_of, find_thesis, language_of, thesis_markdown, thesis_report, written_sections

MAIN = r"""\documentclass{report}
% a comment
\begin{document}
\maketitle
\tableofcontents
\begin{abstract}Streszczenie.\end{abstract}
\chapter{Wprowadzenie}
Pierwszy akapit wstępu z $x^2$ i \cite{kowalski}.
\section{Cel pracy}
Celem jest zbadanie zagadnienia w sposób rzetelny.
\subsection{Hipoteza}
Hipoteza jest taka.
\section{Zakres}
\input{zakres}
\chapter{Metody}
\section{Opis}
\bibliography{refs}
\end{document}
"""


def project_files_of(tmp_path: Path) -> Path:
    tmp_path.mkdir(parents=True, exist_ok=True)
    (tmp_path / "main.tex").write_text(MAIN, encoding="utf-8")
    (tmp_path / "zakres.tex").write_text("Zakres obejmuje trzy rzeczy i nic więcej.", encoding="utf-8")
    (tmp_path / "notes.tex").write_text("\\section{x}", encoding="utf-8")  # no document: not the thesis
    return tmp_path


def test_the_thesis_is_the_tex_with_a_document_and_its_inputs_are_joined(tmp_path):
    tex, files = find_thesis(project_files_of(tmp_path), ["notes.tex", "main.tex", "zakres.tex"])
    assert "Zakres obejmuje" in tex
    assert files == ["main.tex", "zakres.tex"]
    assert find_thesis(tmp_path, ["notes.tex"]) is None


def test_chapters_sections_and_text_are_kept_and_the_template_commands_dropped(tmp_path):
    tex, _ = find_thesis(project_files_of(tmp_path), ["main.tex"])
    chapters = chapters_of(tex)
    assert [c["title"] for c in chapters] == ["Wprowadzenie", "Metody"]
    assert [s["title"] for s in chapters[0]["sections"]] == ["Cel pracy", "Zakres"]
    assert "$x^2$" in chapters[0]["intro"] and "\\cite{kowalski}" in chapters[0]["intro"]
    assert "\\subsection{Hipoteza}" in chapters[0]["sections"][0]["body"] and "Hipoteza jest taka" in chapters[0]["sections"][0]["body"]
    assert "Zakres obejmuje" in chapters[0]["sections"][1]["body"]
    text = thesis_markdown(chapters, language_of(chapters))
    assert "a comment" not in text and "maketitle" not in text and "bibliography" not in text and "Streszczenie" not in text
    assert text.startswith("## Chapter 1: Wprowadzenie")  # too few Polish letters to say Polish
    assert "### 1.2 Zakres" in text


def test_a_section_with_a_heading_and_no_text_is_not_written(tmp_path):
    tex, _ = find_thesis(project_files_of(tmp_path), ["main.tex"])
    chapters = chapters_of(tex)
    found = written_sections(thesis_markdown(chapters, "pl"))
    assert set(found) == {(1, 1), (1, 2)}  # 2.1 has no text
    report = thesis_report(chapters)
    assert report["chapters"][1]["sections"] == [{"title": "Opis", "words": 0}]


def test_an_article_without_chapters_takes_sections_as_chapters():
    chapters = chapters_of("\\begin{document}\\section{Intro}\nText one.\n\\subsection{Aim}\nAim text.\n\\section{End}\nBye now friend.")
    assert [c["title"] for c in chapters] == ["Intro", "End"]
    assert chapters[0]["sections"][0]["title"] == "Aim"


def test_an_unfinished_thesis_is_the_workspaces_thesis_and_its_written_sections_are_the_authors_in_h(tmp_path):
    from adk.benchmarks.intake import audit, workspace_files
    from adk.core.workspace_files import AUTHOR_BIB_FILE, AUTHOR_THESIS_FILE, THESIS_FILE
    from adk.hypergraph.build import build_from_plan
    from adk.hypergraph.existing import add_author_thesis

    project = project_files_of(tmp_path / "p")
    (project / "refs.bib").write_text("@book{kowalski, title={X}}", encoding="utf-8")
    (project / "results.csv").write_text("method,metric,value\na,f1,0.5\n", encoding="utf-8")
    report = audit(project, thesis="main.tex")
    assert [c["title"] for c in report["thesis"]["chapters"]] == ["Wprowadzenie", "Metody"] and "markdown" not in report["thesis"]
    files = workspace_files(project, thesis="main.tex")
    assert files[THESIS_FILE] == files[AUTHOR_THESIS_FILE] and "main.tex" not in files and "zakres.tex" not in files
    assert AUTHOR_BIB_FILE in files and "results.csv" in files
    chapters = [
        {"index": 1, "title": "Wprowadzenie", "focus": "f", "sections": [{"title": "Cel pracy", "focus": "f"}, {"title": "Zakres", "focus": "f"}, {"title": "Struktura", "focus": "f"}]},
        {"index": 2, "title": "Metody", "focus": "f", "sections": [{"title": "Opis", "focus": "f"}]},
        {"index": 3, "title": "Wnioski", "focus": "f"},
    ]
    h, _ = build_from_plan({}, None, [], chapters, [])
    marked = add_author_thesis(h, files[AUTHOR_THESIS_FILE])
    assert marked == ["thesis.md#ch1.1", "thesis.md#ch1.2"]  # not 1.3 (the author has none), not 2.1 (no text yet), no chapter is complete
    assert h.vertices["thesis.md#ch1.1"].state == "drafted" and h.vertices["thesis.md#ch1.1"].last_writer["author_edited"]
    assert h.vertices["thesis.md#ch1"].state == "spec" and h.vertices["thesis.md#ch3"].state == "spec"


def test_a_thesis_is_continued_only_when_the_author_chose_it(tmp_path):
    """21.12: the `.tex` with the most headings was a thesis an earlier run had written (a benchmark's), and the plan of
    the author's own thesis continued it. Every thesis found is offered; none is taken unless the author chooses it."""
    from adk.benchmarks.intake import audit, workspace_files
    from adk.core.workspace_files import AUTHOR_THESIS_FILE

    project = project_files_of(tmp_path / "p")
    (project / "runs" / "01").mkdir(parents=True)
    (project / "runs" / "01" / "thesis.tex").write_text(MAIN.replace("Wprowadzenie", "Q-learning"), encoding="utf-8")

    report = audit(project)

    assert [t["path"] for t in report["theses"]] == ["main.tex", "runs/01/thesis.tex"]  # from the root down
    assert report["thesis"] is None and AUTHOR_THESIS_FILE not in workspace_files(project)
    chosen = workspace_files(project, thesis="runs/01/thesis.tex")[AUTHOR_THESIS_FILE]
    assert "Q-learning" in chosen
