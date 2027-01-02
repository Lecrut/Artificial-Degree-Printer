"""§LXXX: the researcher reads every paper on the topic in full; what it says of one stands on a passage of that paper."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

from adk.orchestration.building.writer_context import papers_view
from adk.orchestration.planning import literature
from adk.tools.building import paper_text
from adk.tools.building.literature_engine import LITERATURE_FILE, REVIEW_FILE
from adk.tools.building.paper_text import located, text_of_html
from tests.support.orchestrator_sandbox import _orch

_TEXT = "We train on one data set of games. Our agent wins 93.5% of all games against the random player. We did not repeat the runs."
_PAPERS = [{"key": k, "title": k, "eprint": e, "methodology": "from the abstract", "claims": [{"id": 1, "number": "90%", "sentence": "wins 90%"}]}
           for k, e in (("smith2020", "2001.1"), ("lee2021", "2101.1"))]
_FOUND = {"statement": "The agent beats the random player.", "quote": "our agent wins 93.5% of all games against the random player"}
_INVENTED = {"statement": "It beats humans.", "quote": "the agent also beats every human champion we invited"}


def _run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, readings: list[Any], texts: dict[str, Any]) -> tuple[Any, list[tuple[str, dict[str, Any]]]]:
    orch = _orch(tmp_path)
    calls: list[tuple[str, dict[str, Any]]] = []
    answers = iter(readings)
    chosen = {"state_of_the_art": [{"key": p["key"], "approach": "a", "reported": [1]} for p in _PAPERS]}

    def agent(md: Any, payload: dict[str, Any], **_kw: Any) -> dict[str, Any]:
        calls.append((Path(md).stem, payload))
        output = {"directions": []} if "discoverer" in Path(md).stem else next(answers) if "text" in payload else chosen
        return {"status": "ok", "output": output}

    orch._call_planning_agent = agent
    monkeypatch.setattr(literature, "searches_arxiv", lambda: True)
    monkeypatch.setattr(literature, "full_texts", lambda _papers: texts)
    return orch._literature_stage("Temat", [dict(p) for p in _PAPERS], {}), calls


def test_a_paper_is_told_by_its_text_and_an_unread_one_leaves_the_pool(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    reading = {"approach": "Q-learning", "evaluated_on": "games", "findings": [_FOUND, _INVENTED],
               "weaknesses": [{"statement": "No spread.", "quote": "We did not repeat the runs", "said_by": "authors"}]}
    out, calls = _run(tmp_path, monkeypatch, [reading], {"smith2020": (_TEXT, [])})
    assert [c[0] for c in calls] == ["background_researcher", "background_researcher", "discoverer_researcher"]  # no agent of its own
    [paper], [entry] = out["papers"], out["state_of_the_art"]
    assert paper["key"] == entry["key"] == "smith2020" and paper["methodology"] == "Q-learning"
    assert [f["statement"] for f in entry["findings"]] == ["The agent beats the random player."]  # the invented quote is dropped
    assert entry["findings"][0]["quote"] == "Our agent wins 93.5% of all games against the random player"
    assert entry["weaknesses"][0]["said_by"] == "authors"
    assert paper["claims"][0]["number"] == "93.5%" and entry["reported"] == [paper["claims"][0]["id"], 1]
    assert len({c["id"] for c in paper["claims"]}) == 2
    assert calls[2][1]["state_of_the_art"] == out["state_of_the_art"]
    (tmp_path / LITERATURE_FILE).write_text(json.dumps(out["papers"]), encoding="utf-8")
    assert papers_view(tmp_path, "experiments", "")["papers"][0]["claims"][0]["number"] == "93.5%"


def test_a_reading_with_only_invented_quotes_is_asked_again_with_them_named(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bad, good = {"findings": [_INVENTED]}, {"findings": [_FOUND]}
    out, calls = _run(tmp_path, monkeypatch, [bad, good], {"smith2020": (_TEXT, [])})
    assert "every human champion" in calls[2][1]["feedback"] and [p["key"] for p in out["papers"]] == ["smith2020"]
    prompt = (Path(__file__).resolve().parents[2] / "adk/agents/planning/background_researcher.md").read_text(encoding="utf-8")
    assert [k for k in {**calls[2][1], "tables": 1} if f"`{k}`" not in prompt] == []


def test_without_any_text_the_papers_stay_as_found(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    out, _calls = _run(tmp_path, monkeypatch, [], {})
    assert [p["key"] for p in out["papers"]] == ["smith2020", "lee2021"]


def test_the_text_of_a_page_leaves_out_its_references_and_a_quote_is_found_word_for_word() -> None:
    page = ('<html><body><h2 class="ltx_title">1 Method</h2><p class="ltx_p">We <em>train</em> the agent on one data set.</p>'
            '<section class="ltx_bibliography"><h2 class="ltx_title">References</h2><p class="ltx_p">Smith</p></section></body></html>')
    text = text_of_html(page)
    assert text == "## 1 Method\nWe train the agent on one data set."
    assert located("we train the agent, on one", text) == "We train the agent on one"
    assert located("we train the agent on two data sets", text) == "" and located("the agent", text) == ""


def test_a_paper_without_html_is_read_from_its_pdf(monkeypatch: pytest.MonkeyPatch) -> None:
    def fetch(url: str) -> bytes:
        if "/html/" in url:
            raise OSError("404")
        return b"pdf"

    monkeypatch.setattr(paper_text, "_fetch", fetch)
    monkeypatch.setattr(paper_text, "_read_apart", paper_text._read)  # in this process, where the fetch is replaced
    monkeypatch.setattr(paper_text, "text_of_pdf", lambda _data: "word " * 2000)
    papers = [{"key": "old", "eprint": "cs/1"}, {"key": "book"}]
    assert list(paper_text.full_texts(papers)) == ["old"]
    monkeypatch.setattr(paper_text, "text_of_pdf", lambda _data: "scan")
    assert paper_text.full_texts(papers) == {}


def test_criticism_reaches_the_writers_and_the_reviewer_and_a_conflict_names_two_papers(tmp_path: Path) -> None:
    orch = _orch(tmp_path)
    state = [{"key": "smith2020", "findings": [_FOUND], "weaknesses": [{"statement": "One data set.", "quote": "We train on one data set", "said_by": "reader"}]}]
    conflicts = literature.disagreements_of({"disagreements": [
        {"papers": ["smith2020", "lee2021"], "statement": "Smith claims the opposite of Lee."},
        {"papers": ["smith2020", "invented"], "statement": "x"}, {"papers": ["smith2020", "smith2020"], "statement": "x"},
    ]}, {"smith2020", "lee2021"})
    assert [c["papers"] for c in conflicts] == [["smith2020", "lee2021"]]
    (orch.workspace_dir / REVIEW_FILE).write_text(json.dumps({"state_of_the_art": state, "disagreements": conflicts, "direction": None}), encoding="utf-8")
    (orch.workspace_dir / "thesis.md").write_text("## Rozdział 1: Wstęp\nTekst.\n", encoding="utf-8")
    read = [papers_view(orch.workspace_dir, role, "") for role in ("literature", "experiments", "conclusions")]
    for payload in (*read, orch._review_payload({1: "Tekst."})):
        assert payload["state_of_the_art"] == state and payload["disagreements"] == conflicts
    agents = Path(__file__).resolve().parents[2] / "adk" / "agents"
    for prompt in ("verification/thesis_reviewer.md", "building/seed_writer.md"):
        assert "`state_of_the_art`" in (agents / prompt).read_text(encoding="utf-8") and "`disagreements`" in (agents / prompt).read_text(encoding="utf-8")


def test_a_paper_that_kills_its_reader_costs_that_paper_and_not_the_run(monkeypatch, capsys):
    """26.12 on the VM: the whole run died, without a word, one second into the reading of its papers (§LXXXIII)."""
    real = subprocess.run
    script = {
        "good": "import json; print(json.dumps(['word ' * 2000, []]))",
        "deadly": "import faulthandler; faulthandler._sigsegv()",
        "chatty": "print('not json')",
    }
    monkeypatch.setattr(paper_text.subprocess, "run", lambda command, **kw: real([command[0], "-X", "faulthandler", "-c", script[command[-1]]], **kw))
    found = paper_text.full_texts([{"key": k, "eprint": k} for k in ("deadly", "good", "chatty")])
    assert list(found) == ["good"]
    said = capsys.readouterr().out
    assert "arXiv deadly nieprzeczytany" in said and "arXiv chatty nieprzeczytany" in said


def test_a_paper_is_read_by_the_module_run_on_its_own(monkeypatch):
    """The command itself: an address nobody answers gives an empty reading, not an error."""
    monkeypatch.setenv("https_proxy", "http://127.0.0.1:9")
    assert paper_text._read_apart("2401.00001") == ("", [])
