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


def _metric_source(raw: Any, author_measures: list[str]) -> str:
    """Where the metric comes from, as far as code stands behind it: `author_file:<item>` of an item of
    `author_measures`, `computed` (the run measures it) or `ask_author` (no data, too costly to measure here); else ''."""
    source = str(raw or "").strip()
    if source in ("computed", "ask_author"):
        return source
    item = source.removeprefix("author_file:").strip()
    return source if source.startswith("author_file:") and any(line.startswith(f"{item}: ") for line in author_measures) else ""


def directions_of(output: Any, reviewed_keys: set[str], author_measures: list[str] | None = None) -> list[dict[str, str]]:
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
        source = _metric_source(raw.get("metric_source"), author_measures or [])
        found.append({"title": title, "builds_on": builds_on, **{k: _clip(raw.get(k)) for k in _DIRECTION_FIELDS}, **({"metric_source": source} if source else {})})
    return found[:DIRECTIONS]


def direction_paper(direction: dict[str, Any] | None) -> str | None:
    """The key of the paper a direction builds on, or None (no direction, or `none: <why>`)."""
    key = str((direction or {}).get("builds_on") or "").strip()
    return key if key and not key.lower().startswith("none:") else None


class LiteratureStageMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _literature_stage(
        self, user_prompt: str, papers: list[dict[str, Any]], bounds: dict[str, Any], author_measures: list[str] | None = None,
        author_project: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """`{papers, state_of_the_art, directions, direction}`: the papers on the topic and what the researchers made of
        them; only `{papers}` when there is nothing to review or the review gave nothing code stands behind.
        `bounds`: what a direction must fit (`available_packages`, `experiment_time_limit_s`). `author_measures`: what
        the author's files let the work measure (`author_files.measures_view`), for the discoverer only. `author_project`: what their code does,
        for both researchers. A topic arXiv knows nothing by its words (a Polish title, 22.12: no experiment ever had a
        paper) is searched by the researcher's own English queries."""
        agents = self.agents_dir / "planning"
        project = {"author_project": author_project} if author_project else {}
        if not papers and self.include_docs:
            asked = reviewed(self._literature_answer(agents / "background_researcher.md", {"user_prompt": user_prompt, "papers": [], **project}), [])[2]
            papers = more_papers(asked, [])
            self.logger.log_event("LITERATURE_SEARCHED_AGAIN", queries=asked, papers=len(papers))
        if not papers:
            return {"papers": papers}
        entries, off, queries = reviewed(self._literature_answer(agents / "background_researcher.md", {"user_prompt": user_prompt, "papers": _cards(papers), **project}), papers)
        added = more_papers(queries, papers) if queries else []
        if added:
            papers = papers + added
            payload = {"user_prompt": user_prompt, "papers": _cards(papers), "previous_review": entries, **project}
            entries, off, _ = reviewed(self._literature_answer(agents / "background_researcher.md", payload), papers)
        if not entries:
            self.logger.log_event("LITERATURE_REVIEW_EMPTY", papers=len(papers), queries=queries)
            return {"papers": papers}
        kept = [p for p in papers if p.get("key") not in off]
        titles = {str(p["key"]): {"title": p.get("title"), "year": p.get("year")} for p in kept}
        state = [{**titles.get(e["key"], {}), **e} for e in entries]
        payload = {"user_prompt": user_prompt, "state_of_the_art": state, **bounds, **project, **({"author_measures": author_measures} if author_measures else {})}
        directions = directions_of(
            self._literature_answer(agents / "discoverer_researcher.md", payload), {e["key"] for e in entries}, author_measures,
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
            if direction.get("metric_source") == "ask_author":
                direction = self._author_results(direction)
        self.logger.log_event(
            "LITERATURE_REVIEWED", papers=len(kept), added=len(added), off_topic=sorted(off), reviewed=len(entries),
            directions=[d["title"] for d in directions], direction=(direction or {}).get("title"), by_author=by_author,
        )
        print(f"  [PLAN 0/4: STAN WIEDZY] {len(entries)} prac w stanie wiedzy, {len(off)} poza tematem; kierunek: {(direction or {}).get('title') or 'brak'}", flush=True)
        return {"papers": kept, "state_of_the_art": state, "directions": directions, "direction": direction}

    def _author_results(self, direction: dict[str, Any]) -> dict[str, Any]:
        """The results a chosen direction needs and nothing here holds or measures, asked of the author in a question of
        its own: an answer in the direction question itself would be taken for the author's own direction (2026-12-21).
        A path of the workspace becomes the metric's file; other words stay for the planner as `author_results`."""
        answer = self._ask_author(
            texts.author_results_question(str(direction.get("metric") or "")), [texts.NO_AUTHOR_RESULTS], "discoverer_researcher",
            {"direction": direction.get("title")}, free_text=True,
        )
        if not answer:
            return direction
        if (self.workspace_dir / answer.strip()).is_file():
            return {**direction, "metric_source": f"author_file:{answer.strip()}"}
        return {**direction, "author_results": answer.strip()[:FIELD_CHARS * 4]}

    def _literature_answer(self, prompt: Any, payload: dict[str, Any]) -> Any:
        answer = self._call_planning_agent(prompt, payload)
        return answer.get("output") if answer.get("status") == "ok" else None


def _cards(papers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """What a researcher reads of each paper: what it does, on what, what it reports (claims with their ids)."""
    return [{k: p[k] for k in _CARD_FIELDS if p.get(k)} for p in papers]
