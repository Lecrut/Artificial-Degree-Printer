"""§LXXIX: a section stands once in its chapter, and the sections follow their numbers."""

from __future__ import annotations

from adk.tools.building.doc_editor import repeated_sections, sort_sections


def test_sections_written_out_of_order_are_put_in_order_with_their_text():
    text = "## Rozdział 4: Wyniki\nWstęp.\n\n### 4.3 C\nc\n\n### 4.1 A\na\n\n#### 4.1.1 A1\na1\n\n### 4.2 B\nb\n\n## Rozdział 5: Wnioski\n\n### 5.1 X\nx\n"
    fixed = sort_sections(text)
    assert [line for line in fixed.splitlines() if line.startswith("#")] == [
        "## Rozdział 4: Wyniki", "### 4.1 A", "#### 4.1.1 A1", "### 4.2 B", "### 4.3 C", "## Rozdział 5: Wnioski", "### 5.1 X"]
    assert sorted(fixed.split()) == sorted(text.split())
    assert sort_sections(fixed) == fixed


def test_a_section_written_twice_is_named():
    assert repeated_sections("## Rozdział 1: W\n### 1.1 A\na\n### 1.2 B\nb\n### 1.1 A\nc\n## Rozdział 2: M\n### 2.1 A\n") == ["1.1"]
