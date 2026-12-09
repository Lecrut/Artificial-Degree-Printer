"""Stage 0 of planning (§LIX.2 pt 2): the state of the art and the direction of the work, before the outline.

The harness searches arXiv by keywords (`research_recon`), so not everything it finds is on the topic, and the outline
author used to judge the papers by the way while designing modules, chapters and metrics. Two researchers do it now:
- `background_researcher` reads the paper cards and says which are on the topic and what each one does, how it was
  evaluated, what it reports (the ids of its claims, never a number) and where it falls short; it may ask for a few
  more searches, which code runs;
- `discoverer_researcher` reads that state of the art and proposes where this work goes: a gap, the paper it builds on,
  the proposal, the hypothesis and the metric that decides it.
The author chooses the direction when someone answers (`ask_author`), otherwise the first one stands. Code checks every
key and claim id; the outline then builds its baseline on the paper the direction names (`outline_violations`)."""

from __future__ import annotations

from typing import Any

from adk.orchestration import agent_texts as texts
from adk.orchestration.run.gate_summary import directions_summary
from adk.tools.planning import more_papers

EXTRA_QUERIES = 2  # more searches the background researcher may ask for, once
DIRECTIONS = 3
FIELD_CHARS = 300  # of each text field of an entry or a direction
_CARD_FIELDS = ("key", "title", "year", "methodology", "dataset", "reported_metrics", "limitation", "claims")
_DIRECTION_FIELDS = ("gap", "proposal", "hypothesis", "metric")


def _clip(value: Any) -> str:
    return str(value or "").strip()[:FIELD_CHARS]


def reviewed(output: Any, papers: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], set[str], list[str]]:
    """(state of the art, keys off the topic, extra queries) of the background researcher's answer, as far as code
    stands behind it: an entry names a paper of `papers`, and its `reported` are ids of that paper's claims."""
    out = output if isinstance(output, dict) else {}
    cards = {str(p.get("key")): p for p in papers if p.get("key")}
    entries: list[dict[str, Any]] = []
    for raw in out.get("state_of_the_art") or []:
        key = str(raw.get("key") or "") if isinstance(raw, dict) else ""
        if key not in cards or any(e["key"] == key for e in entries):
            continue
        claims = {int(c["id"]) for c in cards[key].get("claims") or [] if str(c.get("id", "")).isdigit()}
        reported = [int(i) for i in raw.get("reported") or [] if str(i).isdigit() and int(i) in claims]
        entries.append({
            "key": key, "approach": _clip(raw.get("approach")), "evaluated_on": _clip(raw.get("evaluated_on")),
            "reported": reported, "limits": _clip(raw.get("limits")),
        })
    off = {str(k) for k in out.get("off_topic") or []} & set(cards) - {e["key"] for e in entries}
    queries = [q for q in (str(x).strip() for x in out.get("more_queries") or []) if q][:EXTRA_QUERIES]
    return entries, off, queries


def directions_of(output: Any, reviewed_keys: set[str]) -> list[dict[str, str]]:
    """The discoverer's directions code stands behind: a title, and the paper it builds on is one of the state of the
    art (or `none: <why>`)."""
    out = output if isinstance(output, dict) else {}
    found: list[dict[str, str]] = []
    for raw in out.get("directions") or []:
        if not isinstance(raw, dict):
            continue
        title, builds_on = _clip(raw.get("title")), str(raw.get("builds_on") or "").strip()
        if not title or not (builds_on in reviewed_keys or builds_on.lower().startswith("none:")) or any(d["title"] == title for d in found):
            continue
        found.append({"title": title, "builds_on": builds_on, **{k: _clip(raw.get(k)) for k in _DIRECTION_FIELDS}})
    return found[:DIRECTIONS]


def direction_paper(direction: dict[str, Any] | None) -> str | None:
    """The key of the paper a direction builds on, or None (no direction, or `none: <why>`)."""
    key = str((direction or {}).get("builds_on") or "").strip()
    return key if key and not key.lower().startswith("none:") else None


class LiteratureStageMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _literature_stage(self, user_prompt: str, papers: list[dict[str, Any]], bounds: dict[str, Any]) -> dict[str, Any]:
        """`{papers, state_of_the_art, directions, direction}`: the papers on the topic and what the researchers made of
        them; only `{papers}` when there is nothing to review or the review gave nothing code stands behind.
        `bounds`: what a direction must fit (`available_packages`, `experiment_time_limit_s`)."""
        if not papers:
            return {"papers": papers}
        agents = self.agents_dir / "planning"
        entries, off, queries = reviewed(self._literature_answer(agents / "background_researcher.md", {"user_prompt": user_prompt, "papers": _cards(papers)}), papers)
        added = more_papers(queries, papers) if queries else []
        if added:
            papers = papers + added
            payload = {"user_prompt": user_prompt, "papers": _cards(papers), "previous_review": entries}
            entries, off, _ = reviewed(self._literature_answer(agents / "background_researcher.md", payload), papers)
        if not entries:
            self.logger.log_event("LITERATURE_REVIEW_EMPTY", papers=len(papers), queries=queries)
            return {"papers": papers}
        kept = [p for p in papers if p.get("key") not in off]
        titles = {str(p["key"]): {"title": p.get("title"), "year": p.get("year")} for p in kept}
        state = [{**titles.get(e["key"], {}), **e} for e in entries]
        directions = directions_of(
            self._literature_answer(agents / "discoverer_researcher.md", {"user_prompt": user_prompt, "state_of_the_art": state, **bounds}),
            {e["key"] for e in entries},
        )
        direction, by_author = None, False
        if directions:
            labels = [d["title"] for d in directions]
            choice = self._ask_author(
                texts.research_direction_question(len(labels)), labels, "discoverer_researcher", {"directions": directions},
                free_text=True, details=directions_summary(directions, state, kept),
            )
            by_author = choice is not None
            # The author's own direction in their words: no paper of the pool is its basis unless the outline finds one.
            own = {"title": choice, "proposal": choice, "builds_on": "none: kierunek wskazany przez autora"}
            direction = own if choice and choice not in labels else directions[labels.index(choice) if choice else 0]
        self.logger.log_event(
            "LITERATURE_REVIEWED", papers=len(kept), added=len(added), off_topic=sorted(off), reviewed=len(entries),
            directions=[d["title"] for d in directions], direction=(direction or {}).get("title"), by_author=by_author,
        )
        print(f"  [PLAN 0/4: STAN WIEDZY] {len(entries)} prac w stanie wiedzy, {len(off)} poza tematem; kierunek: {(direction or {}).get('title') or 'brak'}", flush=True)
        return {"papers": kept, "state_of_the_art": state, "directions": directions, "direction": direction}

    def _literature_answer(self, prompt: Any, payload: dict[str, Any]) -> Any:
        answer = self._call_planning_agent(prompt, payload)
        return answer.get("output") if answer.get("status") == "ok" else None


def _cards(papers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """What a researcher reads of each paper: what it does, on what, what it reports (claims with their ids)."""
    return [{k: p[k] for k in _CARD_FIELDS if p.get(k)} for p in papers]
