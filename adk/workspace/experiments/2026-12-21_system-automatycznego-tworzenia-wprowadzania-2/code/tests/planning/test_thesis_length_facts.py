"""The length of the thesis as facts counted by code for the critics, never a limit (§LV.5, 8.12: a master's thesis
planned with 16 sections; sections of ~540 words where ~800-1100 were asked). The outline critic sees the sections
planned against the range for the document type; the thesis reviewer sees the words of each section."""

from __future__ import annotations

from adk.orchestration.planning.outline import section_facts
from adk.orchestration.verification.thesis_checks import section_words


def _outline(*counts: int) -> dict:
    chapters = [{"index": i, "sections": [{"title": f"s{k}", "focus": "f"} for k in range(n)]} for i, n in enumerate(counts, 1)]
    return {"academic_blueprint": {"planned_chapters": chapters}}


def test_the_outline_critic_sees_the_sections_counted_against_the_document_type() -> None:
    facts = section_facts(_outline(3, 4, 3, 4, 2), "magisterska")
    assert facts == {"sections_per_chapter": {"1": 3, "2": 4, "3": 3, "4": 4, "5": 2}, "sections_in_all": 16, "sections_guidance": [22, 28]}
    assert section_facts(_outline(2, 2), "paper")["sections_guidance"] == [8, 10]


def test_an_outline_without_chapters_has_no_section_facts() -> None:
    assert section_facts({"academic_blueprint": {}}, "inzynierska") == {}


def test_the_reviewer_sees_the_words_of_each_section_without_its_title() -> None:
    chapters = {1: "\nWstęp rozdziału.\n\n### 1.1 Cel pracy długi tytuł\njeden dwa trzy\n\n### 1.2 Zakres\ncztery pięć\n", 2: "\n### 2.1 Metoda\n"}
    assert section_words(chapters) == {"1.1": 3, "1.2": 2, "2.1": 0}
