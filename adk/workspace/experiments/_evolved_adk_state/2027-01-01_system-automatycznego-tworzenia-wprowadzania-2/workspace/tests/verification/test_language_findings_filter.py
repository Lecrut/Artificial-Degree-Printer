"""The final reviewer's language findings checked against the text it read (§LXXI): 02 of 13.12 grew from 21 to 36 a
round, some quoting text that was not there, some 'fixing' a passage into itself."""

from __future__ import annotations

from adk.orchestration.verification.review_filter import FIX_CHANGES_NOTHING, NOT_IN_THESIS, founded, language_finding_problem

THESIS = "Wyniki są coraz to *większe*, a model [...] uczy się szybko. Komitet klasyfikatorów działa stabilnie."


def _lang(problem: str, fix: str = "") -> dict:
    return {"blocking_kind": "language_error", "problem": problem, "fix": fix}


def test_a_finding_quoting_text_that_is_not_there_is_dropped():
    assert language_finding_problem(_lang("'model uczy sie wolno' to błąd"), THESIS) == NOT_IN_THESIS


def test_a_fix_that_repeats_the_quoted_passage_is_dropped():
    assert language_finding_problem(_lang("'coraz to większe' jest błędne", fix="„coraz to większe”."), THESIS) == FIX_CHANGES_NOTHING


def test_a_real_finding_a_cut_quote_and_a_finding_without_quotes_are_kept():
    assert language_finding_problem(_lang("'coraz to większe' — pleonazm", fix="coraz większe"), THESIS) == ""
    assert language_finding_problem(_lang("'Komitet klasyfikatorów […] stabilnie' — szyk", fix="x"), THESIS) == ""
    assert language_finding_problem(_lang("Zbyt długie zdania w rozdziale 2."), THESIS) == ""
    # Only language findings are checked.
    assert language_finding_problem({"blocking_kind": "pointer", "problem": "'nie ma'"}, THESIS) == ""


def test_founded_keeps_the_order_and_names_why_one_was_dropped():
    kept, dropped = founded([_lang("'brak tego tekstu' źle"), _lang("'coraz to większe' źle", "coraz większe")], THESIS)
    assert [f["fix"] for f in kept] == ["coraz większe"] and dropped[0]["dropped"] == NOT_IN_THESIS
