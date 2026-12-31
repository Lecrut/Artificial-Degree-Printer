"""The scheduler on the project hypergraph (Audit VI A7): tasks run when their vertex is ready, a failure blocks only
what depends on it, nothing planned is lost when the queue is rebuilt."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from adk.core.models import write_json_state
from adk.hypergraph import Hypergraph, save
from adk.hypergraph.oracles import is_stub
from adk.hypergraph.schedule import CONTENT_STATE, readiness, vertex_of
from adk.orchestration import agent_texts as texts
from adk.orchestration.common import THESIS_FILE, _RunState
from adk.orchestration.run.send_back_scope import sections_at_fault
from adk.tools.verification.findings import PDF, kind_of

VERTEX_BUDGET = 8  # tasks (first build + repairs) on one vertex in one run, over all queue generations
_OPEN = ("TODO", "WAITING")


def _requested(task: dict[str, Any]) -> bool:
    """A finding of the final review or a request of the author: new work, not one more repair of the vertex."""
    return bool(task.get("review_round") or task.get("by_author"))


class SchedulerMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _waits_for(self, h: Hypergraph, vertex: str) -> list[str]:
        """Why `vertex` cannot be worked on yet, from H; a run without H's choices (`benchmarks.ablation`) waits for nothing."""
        return readiness(h, vertex)

    def _requeue_blamed(self, state: _RunState) -> list[str]:
        """Tasks that failed because another vertex was at fault (a module's task, a test that kept failing) and whose own
        vertex is still unfinished, now that the blamed vertex is `verified`: back to TODO, once each. Before, the experiment
        stayed `impl` after its test was repaired and the run ended with it as a gap (§XXXII P1, 01 of 2026-11-26: `R2_1`
        failed on `tests/test_environment.py`, the test was fixed by `R2_2`, nobody ran the experiment again)."""
        h = self._project_h()
        if h is None:
            return []
        again: list[str] = []
        for task in state.tasks:
            blamed, own = task.get("blamed"), self._task_vertex(task)
            if task.get("status") != "FAILED" or task.get("requeued") or blamed not in h.vertices or own not in h.vertices:
                continue
            if h.vertices[blamed].state == "verified" and h.vertices[own].state not in ("verified", "failed"):
                task.update({"status": "TODO", "requeued": True, "repair_attempts": 0})
                self.logger.log_event("TASK_REQUEUED", task_id=task.get("task_id"), node=own, blamed=blamed)
                again.append(str(task.get("task_id")))
        if again:
            write_json_state(self.task_queue_path, state.tasks)
        return again

    def _send_chapter_back(self, vertex: str, reason: str, found: list[str]) -> None:
        """A chapter goes back to its writer: why, in its history in H (§LXVI H3), and `stale`. The scheduler makes the
        task (`_requeue_stale_chapters`). Before, the why lived only in the orchestrator's memory: a resumed run had
        the chapter `stale` and nothing that would send it back. Where the findings point (sections, a LaTeX error) is
        kept with them: a finding's place does not survive JSON."""
        h = self._project_h()
        if h is None or vertex not in h.vertices:
            return
        history = h.vertices[vertex].history
        history.append({
            "task_id": reason, "sent_back": reason, "issues": [str(f) for f in found],
            "sections": self._sections_at_fault(vertex, found), "pdf": any(kind_of(f) == PDF for f in found),
        })
        del history[:-4]
        save(h, self.hypergraph_path)
        self._set_vertex_state(vertex, "stale", by=reason, **({"changes": found[:5]} if reason == "CITED_VALUES_CHANGED" else {"findings": found[:3]}))

    @staticmethod
    def _pending_send_back(history: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [e for e in history if e.get("sent_back") and not e.get("taken")]

    def _chapters_to_send_back(self) -> bool:
        """Whether a chapter waits to go back to its writer (`_requeue_stale_chapters`, run by `_task_order`)."""
        h = self._project_h()
        return h is not None and any(x.kind == "chapter" and self._pending_send_back(x.history) for x in h.vertices.values())

    def _requeue_stale_chapters(self, state: _RunState) -> list[str]:
        """Chapters sent back (`_send_chapter_back`: new values they cite, a pointer broken): the last task that wrote
        each goes back to TODO with why. Read from H, so a resumed run sends them back too. Before, 02 of 2026-11-28
        ended claiming the proposed method wins while its F1 had fallen to 0.0 after the chapter was verified."""
        h = self._project_h()
        if h is None:
            return []
        open_vertices = {self._task_vertex(t) for t in state.tasks if t.get("status") in _OPEN}
        again: list[str] = []
        for vertex, x in h.vertices.items():
            pending = self._pending_send_back(x.history) if x.kind == "chapter" else []
            if not pending:
                continue
            latest = {e["sent_back"]: e for e in pending}  # the latest of each reason
            for e in pending:
                e["taken"] = True
            if vertex in open_vertices:
                continue
            changed = latest.get("CITED_VALUES_CHANGED", {}).get("issues")
            broken = latest.get("POINTER_BROKEN")
            # Both at once (a re-plan renamed the methods, §LI): the broken pointers first, then what the comparisons say now.
            reason, note = ("POINTER_BROKEN", texts.chapter_pointers_broken(broken["issues"]) + (texts.cited_values_changed(changed, pointers_broken=True) if changed else "")) \
                if broken else ("CITED_VALUES_CHANGED", texts.cited_values_changed(changed or []))
            task = next((t for t in reversed(state.tasks) if t.get("status") == "DONE" and self._task_vertex(t) == vertex), None)
            if task is None:  # written by a task that named no single chapter: a new one, on the vertex
                number = vertex.rpartition("#ch")[2]
                task = {"task_id": f"RC{len(state.tasks) + 1}_ch{number}", "target_node": THESIS_FILE, "assigned_agent": "seed_writer", "vertex": vertex,
                        "description": f"Chapter {number}: bring the text in line with the current results."}
                state.tasks.append(task)
            base = str(task.setdefault("results_base_description", task.get("planned_description") or task.get("description") or ""))
            # A revision of the sections at fault, not the chapter written anew (§LXIII.0).
            task.update({"status": "TODO", "repair_attempts": 0, "description": base + note,
                         "revise_sections": sorted({n for e in latest.values() for n in e.get("sections") or []})})
            # A LaTeX error of the chapter: its task passes only when the PDF compiles (G2).
            if broken and broken.get("pdf"):
                task["compile_pdf"] = True
            else:
                task.pop("compile_pdf", None)
            if "planned_description" in task:
                task["planned_description"] = task["description"]
            self.logger.log_event("TASK_REQUEUED", task_id=task.get("task_id"), node=vertex, by=reason)
            again.append(str(task.get("task_id")))
        save(h, self.hypergraph_path)
        if again:
            write_json_state(self.task_queue_path, state.tasks)
        return again

    def _sections_at_fault(self, chapter: str, findings: list[str]) -> list[int]:
        h = self._project_h()
        md = self.workspace_dir / THESIS_FILE
        if h is None or chapter not in h.vertices or not md.is_file():
            return []
        text = md.read_text(encoding="utf-8", errors="replace")
        return sections_at_fault(text, chapter.rpartition("#ch")[2], len(h.sections_of(chapter)), findings)

    def _task_vertex(self, task: dict[str, Any]) -> str | None:
        """The vertex of H a task works on: its `vertex`, set where the task is made (§LXVI H2). A task without one (a
        queue from before, a re-plan's answer) gets it here once, from its target and description, and keeps it: the
        description grows with notes and findings that name other chapters."""
        h = self._project_h()
        if h is None:
            return None
        pinned = str(task.get("vertex") or "")
        if pinned in h.vertices:
            return pinned
        target = str(task.get("target_node", "")).replace("\\", "/")
        # A helper file is worked on as part of the module that owns it.
        vertex = vertex_of(h, target, str(task.get("description", ""))) or h.owner_of(target)
        if vertex is not None:
            task["vertex"] = vertex
        return vertex

    def _report_uncovered(self, state: _RunState) -> list[str]:
        """Unfinished vertices no open task works on, when the queue runs dry (§LXVI H2). Failed ones are the re-plan's;
        a section is worked on through its chapter. Only reported for now: whether the harness should make a task by
        itself is decided on what this finds in a benchmark."""
        h = self._project_h()
        if h is None:
            return []
        # A task that failed on another vertex's fault covers its own: `_requeue_blamed` runs it again once that one is
        # verified (03 in the mocks, 10.12: the experiment stayed `impl` while the re-plan repaired `figures.py`).
        covered = {
            self._task_vertex(t) for t in state.tasks
            if t.get("status") in _OPEN or (t.get("status") == "FAILED" and t.get("blamed") and not t.get("requeued"))
        }
        uncovered = sorted(
            v for v, x in h.vertices.items()
            if x.kind in ("code", "entry", "test", "chapter") and x.state not in ("verified", "failed") and v not in covered
        )
        seen: set[str] = self.__dict__.setdefault("_uncovered_reported", set())
        if new := [v for v in uncovered if v not in seen]:
            seen.update(new)
            self.logger.log_event(
                "VERTEX_WITHOUT_TASK",
                vertices=[{"vertex": v, "state": h.vertices[v].state, "waits_for": self._waits_for(h, v)} for v in new],
            )
        return uncovered

    def _set_vertex_state(self, vertex: str, state: str, **why: Any) -> None:
        h = self._project_h()
        if h is None or vertex not in h.vertices:
            return
        # A chapter's verdict is its sections' too, except "drafted": a failed check reopens only the sections its
        # findings name (`_remember_in_sections`), the others keep what they had (§LVIII.4). Also when the chapter
        # keeps its state: a revision of a verified chapter re-wrote sections that its new verdict now covers.
        sections = [s for s in h.sections_of(vertex) if h.vertices[s].state != state] if state != CONTENT_STATE["chapter"] else []
        for section in sections:
            h.vertices[section].state = state
        if h.vertices[vertex].state == state:
            if sections:
                save(h, self.hypergraph_path)
            return
        h.vertices[vertex].state = state
        if state == "verified":
            self._record_cited_values(h, vertex)
            # Its own verification passed: what another chapter's check reported in it is gone; sending it back again
            # rewrote a chapter that was already right (the mock of 02 for §LVI).
            for e in h.vertices[vertex].history:
                if e.get("sent_back") == "POINTER_BROKEN":
                    e["taken"] = True
        save(h, self.hypergraph_path)
        self.logger.log_event("VERTEX_STATE", vertex=vertex, state=state, **why)

    def _task_order(self, state: _RunState) -> Iterator[tuple[int, dict[str, Any]]]:
        """Next task to run, chosen after every task so readiness sees the latest states."""
        h = self._project_h()
        announced: set[str] = set()
        while True:
            self._apply_author_edits(state)  # the author's edits of the queue in the viewer, between two tasks
            self._pause_if_requested(state)  # „Eksportuj i wstrzymaj” (§LXIII)
            # The one place chapters sent back become tasks (§LX.2 pt 6): by new conclusions, by a broken pointer found
            # in another chapter's check, by the defense.
            self._requeue_stale_chapters(state)
            pick: tuple[int, dict[str, Any]] | None = None
            for idx, task in enumerate(state.tasks):
                if task.get("status") not in _OPEN:
                    continue
                vertex = self._task_vertex(task)
                # A finding of the final review is a new request, not one more repair (its rounds are capped there).
                if self._budget_spent(task):
                    task["status"] = "FAILED"
                    self.logger.log_event("VERTEX_BUDGET_SPENT", vertex=vertex, task_id=task.get("task_id"))
                    continue
                reasons = self._waits_for(h, vertex) if vertex and h is not None and not task.pop("force_ready", False) else []
                if reasons:
                    task["status"] = "WAITING"
                    if str(task.get("task_id")) not in announced:
                        announced.add(str(task.get("task_id")))
                        self.logger.log_event("TASK_WAITING", task_id=task.get("task_id"), vertex=vertex, reasons=reasons)
                    continue
                pick = (idx, task)
                break
            if pick is None:
                self._write_ahead(state, None)
                self._report_uncovered(state)
                return
            idx, task = pick
            task["status"] = "TODO"
            self._take_up(task)
            self._write_ahead(state, task)
            yield idx, task

    def _open_tasks(self, state: _RunState) -> list[dict[str, Any]]:
        return [t for t in state.tasks if t.get("status") in _OPEN and not self._budget_spent(t)]

    def _budget_spent(self, task: dict[str, Any]) -> bool:
        h, vertex = self._project_h(), self._task_vertex(task)
        return bool(vertex and h is not None and h.vertices[vertex].attempts >= VERTEX_BUDGET and not _requested(task))

    def _take_up(self, task: dict[str, Any]) -> None:
        """The attempt counted and the description made from H as it is now."""
        h, vertex = self._project_h(), self._task_vertex(task)
        if vertex and h is not None:
            # A finding of the final review is a new request, not a failed attempt: counting it spent ch4's budget in
            # five review rounds, and its one real failure got three empty re-plans (02 of 4.12, §LVI P5).
            if not _requested(task):
                h.vertices[vertex].attempts += 1
            save(h, self.hypergraph_path)
            self._fresh_description(h, task)

    def _on_task_result(self, task: dict[str, Any], passed: bool, findings: list[str] | None = None) -> None:
        """Vertex state after a task: verified when its verification passed, otherwise the content it now has.
        `findings`: what the failed verdict found (a thesis task names no single chapter)."""
        vertex = self._task_vertex(task)
        if vertex is None:
            if str(task.get("target_node", "")).startswith(THESIS_FILE):
                self._chapter_states_from_thesis(passed, task, findings or [])
            return
        v = self._project_h().vertices[vertex]
        kind = v.kind
        # An author's request that passed on what it added leaves the chapter's inherited findings (`debt`) standing.
        if passed and not (task.get("by_author") and v.debt):
            self._set_vertex_state(vertex, "verified", task_id=task.get("task_id"))
            return
        path = self.workspace_dir / vertex.partition("#")[0]
        if kind in ("code", "entry") and (not path.is_file() or is_stub(path.read_text(encoding="utf-8"))):
            return
        if kind not in ("code", "entry") and not path.is_file():
            return
        self._set_vertex_state(vertex, CONTENT_STATE.get(kind, "drafted"), task_id=task.get("task_id"))

    def _chapter_states_from_thesis(self, passed: bool, task: dict[str, Any], findings: list[str]) -> None:
        """A thesis task that names no single chapter (several at once, a critic's fixes): every planned chapter
        now present in thesis.md takes the task's outcome (mock 01, 2026-11-18: six chapters written, all `spec`).
        A failure takes back only the verified chapters its findings are in: 01 of 15.12, a rejected answer of the
        writer (nothing saved) failed the fix of the whole thesis, and its six verified chapters ended `drafted`."""
        from adk.orchestration.verification.document_audit import chapters_of_findings
        from adk.orchestration.verification.factual_audit import thesis_missing_chapters

        h = self._project_h()
        thesis = self.workspace_dir / THESIS_FILE
        if h is None or not thesis.is_file():
            return
        chapters = sorted(int(v.rpartition("#ch")[2]) for v, x in h.vertices.items() if x.kind == "chapter")
        titles = self._planned_chapter_titles()
        expected = {n: titles.get(n, "") for n in chapters}
        missing = set(thesis_missing_chapters(thesis.read_text(encoding="utf-8", errors="replace"), expected))
        at_fault = set() if passed else chapters_of_findings(self.workspace_dir, findings)
        for number in (n for n in chapters if n not in missing):
            vertex = f"{THESIS_FILE}#ch{number}"
            if not passed and h.vertices[vertex].state == "verified" and number not in at_fault:
                continue
            self._set_vertex_state(vertex, "verified" if passed else "drafted", task_id=task.get("task_id"))
