"""The author's requests carried out as asked (13.12, the resume of 02 with the author's review):

- a request to rename a section or a chapter is a change of the plan, which no writer may make (the write gate keeps
  every heading line); the harness renames it itself, in the plan, in H and in the heading of thesis.md;
- the author's tasks go first in the queue, and one that fails runs once more before it is reported as not applied.
  Before, a failed author task was left to the re-plan, which wrote the request again in its own words beside its
  other work: "1.4 Układ pracy" stayed after five tasks that named it;
- a preference of the author that holds for the whole thesis (style, terms, what to avoid) is kept: it joins the topic
  every agent reads and goes to the final reviewer as `author_guidance`, so a chapter written later follows it too."""

from __future__ import annotations

import re
from typing import Any

from adk.core.models import read_json_state, write_json_state
from adk.core.workspace_files import THESIS_FILE
from adk.hypergraph import save
from adk.hypergraph.model import section_id
from adk.orchestration import agent_texts as texts
from adk.orchestration.common import _RunState
from adk.tools.building.doc_editor import section_span

AUTHOR_RETRIES = 1  # runs of a failed author task before it is reported as not applied
RETRY_SUFFIX = "_AGAIN"
GUIDANCE_FILE = "author_guidance.json"  # in state/: the author's standing preferences, in their words
GUIDANCE_CHARS = 500
CHECKED_TEXT_CHARS = 20_000  # of the revised text the author request critic reads
_OPEN = ("TODO", "WAITING")
_PART = re.compile(r"(\d+)(?:\.(\d+))?")
_TITLE_PREFIX = re.compile(r"^\s*(?:#+\s*)?(?:(?:rozdzia[łl]|chapter)\s+\d+\s*[:.\-–—]?\s*|\d+(?:\.\d+)*\.?\s+)", re.IGNORECASE)


def clean_title(title: str) -> str:
    """The bare title the author gave: no `#`, no number of the part (`1.4`, `Rozdział 1:`), one line."""
    return " ".join(_TITLE_PREFIX.sub("", " ".join(str(title).split()), count=1).split()).strip(" .")


def heading_rename(change: dict[str, str], thesis: str) -> str | None:
    """The new title when the author's change replaces the heading of its part and nothing else (the viewer gives the
    heading as `1.4 Układ pracy`); None for a change of the text."""
    match = _PART.fullmatch(str(change.get("section") or ""))
    if not match or "\n" in change.get("replacement", ""):
        return None
    current = current_title(thesis, change["section"])
    if current is None or clean_title(change.get("passage", "")).lower() != current.lower():
        return None
    title = clean_title(change.get("replacement", ""))
    return title if title and title.lower() != current.lower() else None


def _heading(part: str) -> re.Pattern[str]:
    chapter, _, k = part.partition(".")
    if k:
        return re.compile(rf"^(#{{3,}})[ \t]+{chapter}\.{k}(?=\s)[^\n]*$", re.MULTILINE)
    return re.compile(rf"^##[ \t]+(?:Rozdzia[łl]|Chapter)[ \t]+{chapter}\b[^\n]*$", re.MULTILINE | re.IGNORECASE)


def current_title(thesis: str, part: str) -> str | None:
    """The title of `part` (`1.4`, or `1` for a chapter) as its heading in thesis.md has it."""
    match = _heading(part).search(thesis)
    return clean_title(match.group(0)) if match else None


def renamed_heading(thesis: str, part: str, title: str) -> str:
    """thesis.md with the heading of `part` carrying `title` (unchanged when the part has no heading yet)."""
    chapter, _, k = part.partition(".")
    if k:
        return _heading(part).sub(lambda m: f"{m.group(1)} {chapter}.{k} {title}", thesis, count=1)
    return _heading(part).sub(f"## Rozdział {chapter}: {title}", thesis, count=1)


def renamed_in_chapters(chapters: list[Any], part: str, title: str) -> str | None:
    """Rename `part` in the plan's `planned_chapters` in place; the old title, or None when the plan has no such part."""
    chapter, _, k = part.partition(".")
    for i, ch in enumerate(chapters, 1):
        if not isinstance(ch, dict) or int(ch.get("index") or i) != int(chapter):
            continue
        if not k:
            old, ch["title"] = str(ch.get("title") or ""), title
            return old
        titled = [s for s in ch.get("sections") or [] if isinstance(s, dict) and str(s.get("title") or "").strip()]
        if not 1 <= int(k) <= len(titled):
            return None
        old, titled[int(k) - 1]["title"] = str(titled[int(k) - 1]["title"]), title
        return old
    return None


_MARKUP = "[*_`]*"
_NEXT_HEADING = re.compile(r"^#{2,3}[ \t]", re.MULTILINE)


def _span_of(thesis: str, part: str) -> tuple[int, int]:
    """Where `part` (`1.2`, or `1` for the opening of chapter 1) stands in thesis.md; the whole text when it has no heading."""
    match = _heading(part).search(thesis)
    if not match:
        return 0, len(thesis)
    following = _NEXT_HEADING.search(thesis, match.end())
    return match.end(), following.start() if following else len(thesis)


def source_passage(thesis: str, part: str, passage: str, widen: bool = True) -> str:
    """The author's passage as it stands in thesis.md. The viewer gives the rendered text: `(Random Subspace Ensemble)`
    for `(*Random Subspace Ensemble*)` (02 of 13.12), which no writer's `find` can match. Matched in its own part with
    the markup between any two characters. `widen` (a comment, whose passage only says where): widened to its sentence
    (then its line) until it occurs once in the file; a change keeps its span, since its replacement is for it alone.
    The passage as given when it is not found."""
    words = passage.split()
    if not words:
        return passage
    pattern = re.compile(r"\s+".join(_MARKUP.join(re.escape(ch) for ch in w) for w in words))
    start, end = _span_of(thesis, part)
    match = pattern.search(thesis, start, end)
    if not match:
        return passage
    s, e = match.span()
    if not widen or thesis.count(thesis[s:e]) == 1:
        return thesis[s:e]
    line_start, line_end = thesis.rfind("\n", 0, s) + 1, (thesis.find("\n", e) + 1 or len(thesis) + 1) - 1
    sentence_start = max(thesis.rfind(". ", line_start, s) + 2, line_start) if thesis.rfind(". ", line_start, s) >= 0 else line_start
    sentence_end = thesis.find(". ", e, line_end)
    sentence = thesis[sentence_start:(sentence_end + 1 if sentence_end >= 0 else line_end)]
    return sentence if thesis.count(sentence) == 1 else thesis[line_start:line_end]


def section_renames(raw: list[Any], comments: list[dict[str, str]]) -> list[tuple[str, str]]:
    """(part, new title) of each `rename_section` the triage gave: a comment's part is the section it is pinned to,
    a note's the `section` the triage named."""
    by_id = {c["id"]: c for c in comments}
    found: list[tuple[str, str]] = []
    for item in raw:
        if not isinstance(item, dict) or item.get("type") != "rename_section":
            continue
        comment = by_id.get(str(item.get("comment") or ""))
        part = comment["section"] if comment else str(item.get("section") or "").strip()
        title = clean_title(str(item.get("title") or ""))
        if _PART.fullmatch(part) and title:
            found.append((part, title))
    return found


class AuthorRequestsMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _rename_part(self, part: str, title: str) -> bool:
        """The author's new title of a section (`1.4`) or a chapter (`1`): the plan, its outline, H and thesis.md."""
        title = clean_title(title)
        if not title or not _PART.fullmatch(part):
            return False
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        chapters = blueprint.get("planned_chapters") if isinstance(blueprint, dict) else None
        old = renamed_in_chapters(chapters, part, title) if isinstance(chapters, list) else None
        if old is None:
            self.logger.log_event("SECTION_RENAME_REFUSED", part=part, title=title, reason="no such part in the plan")
            return False
        write_json_state(self.blueprint_path, blueprint)
        if self.plan_outline_path.exists():
            outline = read_json_state(self.plan_outline_path)
            planned = (outline.get("academic_blueprint") or {}).get("planned_chapters") if isinstance(outline, dict) else None
            if isinstance(planned, list) and renamed_in_chapters(planned, part, title) is not None:
                write_json_state(self.plan_outline_path, outline)
        h = self._project_h()
        chapter, _, k = part.partition(".")
        edge = h.edges.get(f"N:{THESIS_FILE}#ch{chapter}") if h is not None else None
        if h is not None and edge is not None:
            vertex = section_id(f"{THESIS_FILE}#ch{chapter}", int(k)) if k else f"{THESIS_FILE}#ch{chapter}"
            spec = edge.spec["sections"][int(k) - 1] if k and int(k) <= len(edge.spec.get("sections") or []) else edge.spec
            spec["title"] = title
            if vertex in h.vertices:
                h.vertices[vertex].description = f"{title} — {spec.get('focus') or ''}".strip(" —")
            save(h, self.hypergraph_path)
        thesis = self.workspace_dir / THESIS_FILE
        if thesis.is_file():
            text = thesis.read_text(encoding="utf-8")
            thesis.write_text(renamed_heading(text, part, title), encoding="utf-8")
        self.logger.log_event("SECTION_RENAMED", part=part, old=old, title=title, by="author")
        return True

    def _keep_author_guidance(self, items: list[Any]) -> list[str]:
        """The author's preferences for the whole thesis (the triage's `guidance`) not kept yet: added to the topic and to
        `state/author_guidance.json` (the final reviewer's `author_guidance`). Returns the new ones."""
        path = self.state_dir / GUIDANCE_FILE
        kept = read_json_state(path) if path.is_file() else []
        given = dict.fromkeys(" ".join(str(i).split())[:GUIDANCE_CHARS] for i in items if isinstance(i, str) and i.strip())
        new = [g for g in given if g not in kept]
        if not new:
            return []
        write_json_state(path, [*kept, *new])
        self._set_user_prompt(self.current_user_prompt + texts.author_guidance(new))
        self.logger.log_event("AUTHOR_GUIDANCE_KEPT", guidance=new)
        return new

    def _queue_first(self, state: _RunState, tasks: list[dict[str, Any]]) -> None:
        """`tasks` before every open task of the queue: the author's requests are not done after the rest of the run."""
        at = next((i for i, t in enumerate(state.tasks) if t.get("status") in _OPEN), len(state.tasks))
        state.tasks[at:at] = tasks

    def _author_task_failed(self, state: _RunState, task: dict[str, Any], report: dict[str, Any]) -> None:
        """A failed author task runs once more, first in the queue and told why; after that it is reported as not
        applied (to the final review, and in the log the viewer reads)."""
        if not task.get("by_author"):
            return
        issues = [str(i)[:300] for i in (report.get("issues") or report.get("errors") or [])][:3]
        tries = int(task.get("author_retry") or 0)
        if tries < AUTHOR_RETRIES:
            base = str(task["task_id"]).removesuffix(RETRY_SUFFIX)
            again = {k: v for k, v in task.items() if k not in ("status", "repair_attempts", "blamed", "requeued")}
            again.update({
                "task_id": f"{base}{RETRY_SUFFIX}", "status": "TODO", "author_retry": tries + 1,
                "description": f"{task.get('description', '')}\n\n{texts.author_task_retry(issues)}",
            })
            self._queue_first(state, [again])
            write_json_state(self.task_queue_path, state.tasks)
            self.logger.log_event("AUTHOR_TASK_RETRIED", task_id=task.get("task_id"), again=again["task_id"], issues=issues)
            return
        self._author_notes = getattr(self, "_author_notes", []) + [texts.author_request_not_applied(str(task.get("description") or ""))]
        self.logger.log_event("AUTHOR_REQUEST_NOT_APPLIED", task_id=task.get("task_id"), node=task.get("target_node"), issues=issues)

    def _author_request_unmet(self, task: dict[str, Any]) -> list[str]:
        """The author request critic on a revision of the author's request that passed every other check (§LXX): a
        comment or a note was taken as done when the text passed, whatever it said. The author's own words (`author_changes`)
        are checked by code at the write already. One finding when the text does not do what was asked; none when it
        does or the critic did not answer."""
        thesis = self.workspace_dir / THESIS_FILE
        chapter = str(task.get("target_node") or "").rpartition("#ch")[2]
        if not task.get("by_author") or task.get("author_changes") or not chapter.isdigit() or not thesis.is_file():
            return []
        text = thesis.read_text(encoding="utf-8", errors="replace")
        parts = [f"{chapter}.{k}" for k in task.get("revise_sections") or []] or [chapter]
        spans = [span for part in parts if (span := section_span(text, part))]
        payload = {
            "request": texts.author_request_words(str(task.get("description") or "")),
            **({"passage": task["passage"]} if task.get("passage") else {}),
            "text": "\n\n".join(text[s:e] for s, e in spans)[:CHECKED_TEXT_CHARS],
        }
        answer = self._call_agent(self.agents_dir / "verification" / "author_request_critic.md", payload, model_tier="LRM", provider=self.provider)
        output = answer.get("output") if answer.get("status") == "ok" and isinstance(answer.get("output"), dict) else None
        if output is None or not isinstance(output.get("applied"), bool):
            self.logger.log_event("AUTHOR_REQUEST_UNCHECKED", task_id=task.get("task_id"))
            return []
        missing = str(output.get("missing") or "").strip()
        self.logger.log_event("AUTHOR_REQUEST_CHECKED", task_id=task.get("task_id"), applied=output["applied"], missing=missing[:500])
        return [] if output["applied"] else [texts.author_request_unmet(missing)]
