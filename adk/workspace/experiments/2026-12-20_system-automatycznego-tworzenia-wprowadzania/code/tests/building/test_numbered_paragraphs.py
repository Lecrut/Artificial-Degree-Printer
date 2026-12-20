"""Repairs by paragraph number (§LXXI): 128 of 164 failed `find`s of 01 (13.12) were paraphrases of the passage. The
writer sees its section as `[¶n] …` and names a paragraph; nothing has to be copied exactly."""

from __future__ import annotations

from adk.orchestration.building.document_write import apply_text_edits
from adk.tools.building.paragraphs import apply_paragraph_edits, numbered, paragraph_spans, unmarked

SECTION = (
    "### 3.1 Metoda\n\n"
    "Pierwszy akapit.\nDruga linia.\n\n"
    "\\begin{equation}\na = b\n\n+ c\n\\end{equation}\n\n"
    "#### Szczegóły\n"
    "Trzeci akapit.\n\n"
    "$$\nx\n\ny\n$$\n"
)
THESIS = "## Rozdział 3: Metoda\n\n" + SECTION + "\n### 3.2 Wyniki\n\nWynik.\n"


def _paragraphs(text: str) -> list[str]:
    return [text[s:e] for s, e in paragraph_spans(text, text.index("\n") + 1)]


def test_an_environment_a_display_and_a_heading_are_paragraphs_of_their_own():
    assert _paragraphs(SECTION) == [
        "Pierwszy akapit.\nDruga linia.",
        "\\begin{equation}\na = b\n\n+ c\n\\end{equation}",
        "#### Szczegóły",
        "Trzeci akapit.",
        "$$\nx\n\ny\n$$",
    ]


def test_the_writer_sees_numbers_and_its_copied_marks_are_dropped():
    shown = numbered(SECTION)
    assert shown.startswith("### 3.1 Metoda\n\n[¶1] Pierwszy akapit.")
    assert "[¶3] #### Szczegóły" in shown and "[¶5] $$" in shown
    assert unmarked(shown) == SECTION


def test_replace_delete_and_insert_by_number():
    edits = [(1, {"paragraph": 1, "text": "Nowy pierwszy."}), (2, {"paragraph": 4, "text": ""}), (3, {"after": 0, "text": "Wstęp."}),
             (4, {"after": 5, "text": "[¶6] Koniec."})]
    out, problems = apply_paragraph_edits(SECTION, edits)
    assert problems == []
    assert out.startswith("### 3.1 Metoda\n\nWstęp.\n\nNowy pierwszy.\n\n\\begin{equation}")
    assert "Trzeci akapit." not in out and "#### Szczegóły\n$$" in out
    assert out.endswith("$$\nx\n\ny\n$$\n\nKoniec.\n")


def test_a_lost_heading_a_missing_paragraph_and_a_double_edit_reject_the_answer():
    out, problems = apply_paragraph_edits(SECTION, [(1, {"paragraph": 3, "text": "Bez nagłówka."}), (2, {"paragraph": 9, "text": "x"}),
                                                    (3, {"paragraph": 1, "text": "a"}), (4, {"paragraph": 1, "text": "b"})])
    assert out == SECTION
    assert [p.split(":")[0] for p in problems] == ["edit 1", "edit 2", "edit 4"]
    assert "drops the heading" in problems[0] and "does not exist" in problems[1] and "twice" in problems[2]


def test_paragraph_edits_apply_in_the_section_of_the_call_only():
    out, problems = apply_text_edits(THESIS, [{"paragraph": 1, "text": "Wynik poprawiony."}], part="3.2")
    assert problems == [] and out.endswith("### 3.2 Wyniki\n\nWynik poprawiony.\n") and "Pierwszy akapit." in out
    # Without a section the numbers mean nothing: rejected, nothing written.
    out, problems = apply_text_edits(THESIS, [{"paragraph": 1, "text": "x"}])
    assert out == THESIS and len(problems) == 1


def test_find_and_replace_still_work_beside_paragraph_edits():
    out, problems = apply_text_edits(THESIS, [{"after": 1, "text": "Dodany."}, {"find": "[¶4] Trzeci", "replace": "Czwarty"}], part="3.1")
    assert problems == []
    assert "Druga linia.\n\nDodany.\n\n\\begin{equation}" in out and "Czwarty akapit." in out
