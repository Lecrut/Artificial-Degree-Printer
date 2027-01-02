"""Stage 0 of planning (§LIX.2 pt 2): the state of the art and the direction of the work, before the outline.

The harness searches arXiv by keywords (`research_recon`), so not everything it finds is on the topic, and the outline
author used to judge the papers by the way while designing modules, chapters and metrics. Two researchers do it now:
- `background_researcher` reads the paper cards and says which are on the topic and what each one does, how it was
  evaluated, what it reports (the ids of its claims, never a number) and where it falls short; it may ask for a few
  more searches, which code runs;
- the same researcher then reads every paper on the topic in full, one call each (§LXXX): its method, its findings and its
  weaknesses, each with a quote code finds in the text. A paper nobody could read leaves the pool: a thesis does not cite
  an abstract;
- `discoverer_researcher` reads that state of the art and proposes where this work goes: a gap, the paper it builds on,
  the proposal, the hypothesis and the metric that decides it.
The author chooses the direction when someone answers (`ask_author`), otherwise the first one stands. Code checks every
key and claim id; the outline then builds its baseline on the paper the direction names (`outline_violations`)."""

from __future__ import annotations

from typing import Any

from adk.orchestration import agent_texts as texts
from adk.orchestration.run.gate_summary import directions_summary
from adk.tools.building.literature_engine import paper_claims, searches_arxiv
from adk.tools.building.paper_text import full_texts, located
from adk.tools.planning import more_papers

EXTRA_QUERIES = 2  # more searches the background researcher may ask for, once
DIRECTIONS = 3
DISAGREEMENTS = 5
FIELD_CHARS = 300  # of each text field of an entry or a direction
PAPERS_READ = 20  # in full, the most relevant first; one call each
READING_CHARS = 1500  # of the method of a read paper: the baseline is reimplemented from it
NOTES = {"findings": 5, "weaknesses": 4}  # of one paper, at most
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


def reading_of(output: Any, text: str) -> tuple[dict[str, Any], list[str]]:
    """(notes, quotes that are not in the paper) of the researcher's reading: a finding or a weakness stands only on a passage
    of `text`, and the notes carry that passage as the paper has it."""
    out = output if isinstance(output, dict) else {}
    notes: dict[str, Any] = {"approach": str(out.get("approach") or "").strip()[:READING_CHARS], "evaluated_on": str(out.get("evaluated_on") or "").strip()[:READING_CHARS]}
    invented: list[str] = []
    for kind, most in NOTES.items():
        notes[kind] = []
        for item in (i for i in out.get(kind) or [] if isinstance(i, dict)):
            passage, statement = located(item.get("quote"), text), _clip(item.get("statement"))
            if not passage:
                invented.append(_clip(item.get("quote")))
            elif statement and len(notes[kind]) < most:
                said_by = {"said_by": "authors" if item.get("said_by") == "authors" else "reader"} if kind == "weaknesses" else {}
                notes[kind].append({"statement": statement, "quote": passage, **said_by})
    return notes, invented


def _read_card(card: dict[str, Any], notes: dict[str, Any]) -> tuple[dict[str, Any], list[int]]:
    """(the card as the paper itself says it, instead of sentences picked from the abstract; the ids of the claims its
    findings report). A number of a quoted passage is a claim, so the thesis can cite it as `\\ref_lit`."""
    old = card.get("claims") or []
    first = max((int(c["id"]) for c in old), default=0)
    new = [{**c, "id": first + i} for i, c in enumerate((c for f in notes["findings"] for c in paper_claims(f["quote"])), 1)]
    told = {
        "methodology": notes["approach"], "dataset": notes["evaluated_on"],
        "reported_metrics": " ".join(f["statement"] for f in notes["findings"]), "limitation": " ".join(w["statement"] for w in notes["weaknesses"]),
    }
    return {**card, **told, "claims": new + old, "read_in_full": True}, [c["id"] for c in new]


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


def disagreements_of(output: Any, reviewed_keys: set[str]) -> list[dict[str, Any]]:
    """Where the papers contradict each other, as the discoverer sees it: each names at least two papers of the state of the art."""
    out = output if isinstance(output, dict) else {}
    found = []
    for raw in (d for d in out.get("disagreements") or [] if isinstance(d, dict)):
        keys = [k for k in dict.fromkeys(str(k) for k in raw.get("papers") or []) if k in reviewed_keys]
        if len(keys) > 1 and _clip(raw.get("statement")):
            found.append({"papers": keys, "statement": _clip(raw.get("statement")), "why": _clip(raw.get("why"))})
    return found[:DISAGREEMENTS]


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
        kept, entries = self._read_papers(user_prompt, kept, entries)
        titles = {str(p["key"]): {"title": p.get("title"), "year": p.get("year")} for p in kept}
        state = [{**titles.get(e["key"], {}), **e} for e in entries]
        payload = {"user_prompt": user_prompt, "state_of_the_art": state, **bounds, **project, **({"author_measures": author_measures} if author_measures else {})}
        answer = self._literature_answer(agents / "discoverer_researcher.md", payload)
        directions = directions_of(answer, {e["key"] for e in entries}, author_measures)
        disagreements = disagreements_of(answer, {e["key"] for e in entries})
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
            "LITERATURE_REVIEWED", papers=len(kept), with_tables=sum(1 for p in kept if p.get("tables")), added=len(added), off_topic=sorted(off), reviewed=len(entries),
            directions=[d["title"] for d in directions], direction=(direction or {}).get("title"), by_author=by_author, disagreements=len(disagreements),
        )
        print(f"  [PLAN 0/4: STAN WIEDZY] {len(entries)} prac w stanie wiedzy, {len(off)} poza tematem; kierunek: {(direction or {}).get('title') or 'brak'}", flush=True)
        return {"papers": kept, "state_of_the_art": state, "directions": directions, "direction": direction, "disagreements": disagreements}

    def _read_papers(
        self, user_prompt: str, papers: list[dict[str, Any]], entries: list[dict[str, Any]],
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        """(papers, state of the art) after every paper of `entries` was read in full; only what was read stays. Both as
        they came when no text could be had at all (offline): a run without arXiv is not a run without literature."""
        cards = {str(p["key"]): p for p in papers}
        found = full_texts([cards[e["key"]] for e in entries[:PAPERS_READ]]) if searches_arxiv() else {}
        read: list[dict[str, Any]] = []
        state: list[dict[str, Any]] = []
        dropped = 0

        def read_one(entry: dict[str, Any]) -> tuple[dict[str, Any], int]:
            text, tables = found[entry["key"]]
            card = cards[entry["key"]]
            payload: dict[str, Any] = {
                "user_prompt": user_prompt, "paper": {k: card.get(k) for k in ("key", "title", "year")}, "text": text,
                **({"tables": [{k: t[k] for k in ("caption", "rows")} for t in tables]} if tables else {}),
            }
            reader = self.agents_dir / "planning" / "background_researcher.md"
            notes, invented = reading_of(self._literature_answer(reader, payload), text)
            if not notes["findings"]:  # nothing of the answer stands on the paper: once more, told which quotes are not in it
                notes, invented = reading_of(self._literature_answer(reader, {**payload, "feedback": texts.quotes_not_found(invented)}), text)
            return notes, len(invented)

        with_text = [e for e in entries if e["key"] in found]
        for entry, (notes, invented) in zip(with_text, self._in_parallel(read_one, with_text)):
            tables, card = found[entry["key"]][1], cards[entry["key"]]
            dropped += invented
            if not notes["findings"]:
                continue
            card, reported = _read_card({**card, **({"tables": tables} if tables else {})}, notes)
            read.append(card)
            state.append({"key": entry["key"], **notes, "reported": reported + entry["reported"]})
            print(f"  [PLAN 0/4: CZYTANIE PRAC] {len(read)}. {card.get('title')}", flush=True)
        if found or searches_arxiv():
            self.logger.log_event(
                "PAPERS_READ", read=[e["key"] for e in state], unread=[e["key"] for e in entries if e["key"] not in {s["key"] for s in state}],
                quotes_not_in_paper=dropped,
            )
        return (read, state) if state else (papers, entries)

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
