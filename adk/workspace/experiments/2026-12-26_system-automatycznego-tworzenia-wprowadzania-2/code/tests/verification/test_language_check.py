"""Polish or English by code (19.12: English clauses in a Polish thesis, a Polish "English" abstract); no Java, no server."""

from __future__ import annotations

from pathlib import Path

from adk.orchestration.verification.thesis_checks import language_findings, spelling_warnings
from adk.tools.verification.language_check import is_in_language, misspelled_words, passages_in_other_language, prose_of, words_of_other_language

_POLISH = "Wyniki pokazują, że system poprawnie przetwarza zadania w kolejności zależności."
_ENGLISH = "The results show that the system processes tasks in dependency order."


def test_a_clause_of_the_other_language_is_found_in_either_direction():
    assert passages_in_other_language(f"{_POLISH} {_POLISH}", "pl") == []
    [found] = passages_in_other_language("System działa poprawnie, ale the results are not stable across runs.", "pl")
    assert found.startswith("the results")
    assert passages_in_other_language(_ENGLISH, "pl") == [_ENGLISH]
    assert passages_in_other_language(_POLISH, "en") == [_POLISH]


def test_code_math_pointers_and_quoted_titles_are_no_prose():
    text = (
        "Moduł `parameters.py` definiuje stałą $\\mu = \\ref_ast{detector.py:WINDOW_SIZE}$ dla całego eksperymentu.\n"
        "\\begin{tikzpicture}\\node {the results are not stable across runs};\\end{tikzpicture}\n"
        'Zob. „The results are not stable across all the runs of the system” \\cite{kowalski2020}.\n'
    )
    assert passages_in_other_language(text, "pl") == []
    assert all("\\" not in sentence and "$" not in sentence for sentence in prose_of(text))


def test_the_language_of_a_whole_abstract():
    assert is_in_language("Celem pracy jest zbudowanie systemu, który działa poprawnie.", "pl")
    assert not is_in_language("Celem pracy jest zbudowanie systemu, który działa poprawnie.", "en")
    assert is_in_language("The aim of this work is a system that works correctly.", "en")


def test_unknown_words_are_listed_but_a_term_the_thesis_keeps_using_is_not():
    typos = "Rysunek pokazuje illustracji oraz Szczegółydoboru dla zadania, a hipergraf jest jedynym źródłem prawdy."
    assert misspelled_words(typos, "pl") == ["illustracji", "Szczegółydoboru", "hipergraf"]
    corpus = typos + " Hipergraf łączy zadania. Każdy hipergraf ma krawędzie. Nowy hipergraf powstaje z planu."
    assert misspelled_words(typos, "pl", corpus) == ["illustracji", "Szczegółydoboru"]  # the term is used again and again
    assert misspelled_words("The sytem processes tasks in dependency order, ADK_PLAN and Q8 stay.", "en") == ["sytem"]


def test_a_spelling_warning_names_the_chapter_and_is_no_finding(tmp_path: Path):
    (tmp_path / "thesis.md").write_text("## Rozdział 1: Wstęp\nTo jest illustracji systemu.\n", encoding="utf-8")
    [warning] = spelling_warnings(tmp_path, "thesis.md#ch1", "pl")
    assert "SPELLING [thesis.md, Chapter 1]" in warning and "illustracji" in warning
    assert language_findings(tmp_path, "thesis.md#ch1", "pl") == []  # a warning, not a block


def test_the_own_chapter_is_told_the_passages_and_the_final_gate_checks_every_chapter(tmp_path: Path):
    (tmp_path / "thesis.md").write_text(f"## Rozdział 1: Wstęp\n{_POLISH}\n\n## Rozdział 2: Metoda\n{_POLISH} {_ENGLISH}\n", encoding="utf-8")
    assert language_findings(tmp_path, "thesis.md#ch1", "pl") == []
    [finding] = language_findings(tmp_path, "thesis.md#ch2", "pl")
    assert "LANGUAGE [thesis.md, Chapter 2]" in finding and _ENGLISH in finding
    assert len(language_findings(tmp_path, "thesis.md#ch1", "pl", whole_thesis=True)) == 1


def test_a_single_word_of_the_other_language_is_found_and_a_given_term_is_not(tmp_path: Path):
    text = (
        "System działa however wolniej. Bramka (ang. gate) i *pipeline* oraz Z-score to terminy.\n"
        "\\begin{figure}[ht]\n\\begin{tikzpicture}\\node[draw, below] {A};\\end{tikzpicture}\n\\end{figure}\n"
    )
    assert words_of_other_language(text, "pl", text) == ["however"]
    (tmp_path / "thesis.md").write_text(f"## Rozdział 1: Wstęp\n{text}", encoding="utf-8")
    [finding] = language_findings(tmp_path, "thesis.md#ch1", "pl")
    assert "LANGUAGE_WORDS [thesis.md, Chapter 1]" in finding and "however" in finding
