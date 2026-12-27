"""Several model calls at once (§LXXXII): `HARNESS_PARALLEL` = 1-5, 1 is the serial run.

Two uses:
- calls that only read (papers, files, chapters under review) go side by side (`_in_parallel`), answers in order;
- the tasks nothing blocks (`readiness` in H) are written ahead, each by the same builder step in its own copy of the
  workspace and the state. The run itself stays serial: a task is taken up in its turn, and when the builder is about to
  ask what was already asked with the same input, it gets that answer. Files, H, checks and repairs have one writer as
  before; an answer whose input changed meanwhile (new results, another interface) is not used, only paid for."""

from __future__ import annotations

import atexit
import copy
import hashlib
import json
import os
import shutil
import tempfile
import threading
from collections.abc import Callable, Iterable, Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from typing import Any, TypeVar

from adk.core.workspace_files import THESIS_FILE
from adk.hypergraph import Hypergraph
from adk.hypergraph.schedule import readiness
from adk.orchestration.common import _RunState
from adk.orchestration.verification.thesis_checks import chapter_sections
from adk.tools.planning import select_model_tier

MAX_PARALLEL = 5
# What the run changes in a task between the writing ahead and its turn; the agent does not decide by it.
_TASK_BOOKKEEPING = {"status", "repair_attempts"}
_NOT_COPIED = shutil.ignore_patterns("logs", "__pycache__", ".*cache", ".git", "node_modules", "thesis.pdf")

_CODE_KINDS = ("code", "entry", "test")

T = TypeVar("T")
R = TypeVar("R")


def parallel_limit() -> int:
    try:
        return max(1, min(MAX_PARALLEL, int(os.environ.get("HARNESS_PARALLEL") or 1)))
    except ValueError:
        return 1


def _left_out(folder: str, names: list[str]) -> set[str]:
    """What a copy does without. A run in the repository itself (`main.py --scenario`) has the other runs in its workspace:
    known by their sandboxes, for a project may have a `benchmarks/` of its own."""
    runs = {name for name in names if (Path(folder) / name / "_evolved_adk_state").is_dir()}
    return runs | set(_NOT_COPIED(folder, names))


class _Dropped(BaseException):
    """The task written ahead is gone from the queue: its writing stops at the next call."""


class _Quiet:
    """The logger of a copy: only its model calls are events of the run (`llm_trace`)."""

    def __getattr__(self, _name: str) -> Callable[..., None]:
        return lambda *_args, **_kwargs: None


class _Ahead:
    """One task written ahead: what was asked, in order, and the answers. The task's own turn asks the same questions in
    the same order as long as its input is the same; the first other question ends the use of the rest."""

    def __init__(self, writer: tuple[str, str, str] = ("", "", "")) -> None:
        self.writer = writer  # who writes, with which prompt, on which topic (`_writer_of`)
        self.changed = threading.Condition()
        self.asked: list[str] = []
        self.answers: dict[str, dict[str, Any]] = {}
        self.started = self.finished = self.dropped = False
        self.used = 0

    def start(self) -> bool:
        with self.changed:
            self.started = not self.dropped
            return self.started

    def ask(self, key: str) -> None:
        with self.changed:
            if self.dropped:
                raise _Dropped
            self.asked.append(key)
            self.changed.notify_all()

    def answer(self, key: str, answer: dict[str, Any]) -> None:
        with self.changed:
            self.answers[key] = answer
            self.changed.notify_all()

    def finish(self) -> None:
        with self.changed:
            self.finished = True
            self.changed.notify_all()

    def drop(self) -> None:
        with self.changed:
            self.dropped = True

    def take(self, key: str) -> dict[str, Any] | None:
        """The answer to `key`, waiting for it while it is being written; None when something else was asked, or when
        the writing has not begun (then it never will: the task's turn came first)."""
        with self.changed:
            if self.started and not self.dropped:
                self.changed.wait_for(
                    lambda: key in self.answers or self.finished or (key not in self.asked and len(self.asked) > self.used)
                )
                if key in self.answers:
                    self.used += 1
                    return copy.deepcopy(self.answers[key])
            self.dropped = True
            return None


class ParallelMixin:
    """Mixin of `NeuroSymbolicOrchestrator`: see the module's docstring."""

    def _in_parallel(self, work: Callable[[T], R], items: Iterable[T]) -> list[R]:
        """`work` of every item, the results in the items' order. Only for work that writes nothing."""
        items = list(items)
        if parallel_limit() == 1 or len(items) < 2:
            return [work(item) for item in items]
        with ThreadPoolExecutor(parallel_limit()) as pool:
            return list(pool.map(work, items))

    # --- the call (`_call_agent`) ---------------------------------------------------------------------------------

    def _answered(self, agent_md: Any, payload: Any, tier: Any, call: Callable[[], dict[str, Any]]) -> dict[str, Any]:
        """The answer written ahead when this very question was asked then, else `call()`, one of at most `HARNESS_PARALLEL`."""
        if parallel_limit() == 1:
            return call()
        ahead: _Ahead | None = self.__dict__.get("_ahead_now")
        if ahead is None:
            with self._call_slots:
                return call()
        key = self._question(agent_md, payload, tier)
        if not self.__dict__.get("_writes_ahead"):
            answer = ahead.take(key)
            if answer is not None:
                return answer
            with self._call_slots:
                return call()
        with self._call_slots:
            ahead.ask(key)
            answer = call()
        if answer.get("status") != "ok":
            raise _Dropped  # the task's own turn asks again
        ahead.answer(key, copy.deepcopy(answer))
        return answer

    def _question(self, agent_md: Any, payload: dict[str, Any], tier: Any) -> str:
        """What is asked, without what does not change the answer: the queue's bookkeeping and, for a chapter, the rest
        of the document (another chapter written meanwhile changes the outline in `existing_content`)."""
        task = payload.get("task") or {}
        asked = {k: v for k, v in payload.items() if k not in ("task", "existing_content")}
        asked["task"] = {k: v for k, v in task.items() if k not in _TASK_BOOKKEEPING}
        own = payload.get("existing_content")
        _, _, chapter = str(task.get("target_node") or "").partition("#ch")
        if payload.get("target_file") == THESIS_FILE and chapter.isdigit():
            thesis = self.workspace_dir / THESIS_FILE
            text = thesis.read_text(encoding="utf-8", errors="replace") if thesis.is_file() else ""
            own = chapter_sections(text).get(int(chapter), "").strip()
        prompt = Path(agent_md).read_text(encoding="utf-8")
        asked_text = json.dumps([prompt, tier, asked, own], ensure_ascii=False, sort_keys=True, default=str)
        return hashlib.sha256(asked_text.encode("utf-8")).hexdigest()

    # --- the tasks (`_task_order`, `_execute_task`) ------------------------------------------------------------------

    def _writer_of(self, task: dict[str, Any]) -> tuple[str, str, str]:
        agent, prompt = self._builder_of(task)
        return agent, prompt.read_text(encoding="utf-8"), self.current_user_prompt

    def _write_ahead(self, state: _RunState, picked: dict[str, Any] | None) -> None:
        """While `picked` runs, write every other open task that nothing blocks, unless it is being written already; what
        is no longer open and ready is dropped. `picked` None: nothing runs, all is dropped.
        A task whose agent has evolved since (a rule, a split, the author's answer in the topic) is dropped and written
        again: its old answers would not be used, and without this the rest of the chapters was written one by one.
        No chapter beside a task of the code: that task changes what chapters cite (constants, results, tests), and all
        four chapters written beside the last module of a run were written again."""
        h = self._project_h()
        if parallel_limit() == 1 or h is None:
            return
        # Per vertex its first task: a second one works on the first's result.
        taken = {self._task_vertex(picked)} if picked is not None else set()
        code_changes = any(v and h.vertices[v].kind in _CODE_KINDS for v in taken)
        ready: dict[str, dict[str, Any]] = {}
        for task in self._open_tasks(state) if picked is not None else []:
            vertex = self._task_vertex(task)
            if task is picked or not vertex or vertex in taken:
                continue
            taken.add(vertex)
            if not readiness(h, vertex) and not (code_changes and h.vertices[vertex].kind not in _CODE_KINDS):
                ready[str(task.get("task_id"))] = task
        under_way: dict[str, _Ahead] = self.__dict__.setdefault("_ahead", {})
        for task_id in [i for i in under_way if i not in ready and (picked is None or i != str(picked.get("task_id")))]:
            under_way.pop(task_id).drop()
        evolved = [i for i, t in ready.items() if i in under_way and under_way[i].writer != self._writer_of(t)]
        for task_id in evolved:
            under_way.pop(task_id).drop()
        new = {i: t for i, t in ready.items() if i not in under_way}
        if not new:
            return
        root = Path(tempfile.mkdtemp(prefix="adk_ahead_"))
        atexit.register(shutil.rmtree, root, ignore_errors=True)
        shutil.copytree(self.workspace_dir, root / "from" / "workspace", ignore=_left_out)
        shutil.copytree(self.state_dir, root / "from" / "state", ignore=_left_out)
        self.logger.log_event("TASKS_WRITTEN_AHEAD", tasks=list(new), beside=picked.get("task_id"), limit=parallel_limit(), **({"evolved": evolved} if evolved else {}))
        print(f"  [RÓWNOLEGLE] do {parallel_limit()} zapytań naraz; obok {picked.get('task_id')} niezależne: {', '.join(new)}", flush=True)
        left = list(new)
        for task_id, task in new.items():
            under_way[task_id] = ahead = _Ahead(self._writer_of(task))
            twin = self._twin(root / task_id, ahead)
            threading.Thread(target=self._write_one_ahead, args=(twin, copy.deepcopy(task), root, left), daemon=True).start()

    def _twin(self, root: Path, ahead: _Ahead) -> Any:
        """This orchestrator on a copy of its files and of everything it remembers."""
        twin = copy.copy(self)
        for name, value in vars(self).items():
            if isinstance(value, (dict, list, set, Hypergraph)) and name != "_ahead":
                setattr(twin, name, copy.deepcopy(value))
            elif isinstance(value, Path) and value.is_relative_to(self.state_dir):
                setattr(twin, name, root / "state" / value.relative_to(self.state_dir))
        twin.workspace_dir = root / "workspace"
        twin.logger, twin._ahead_now, twin._writes_ahead = _Quiet(), ahead, True
        if self.ask_author is not None:
            twin.ask_author = _no_author
        return twin

    def _write_one_ahead(self, twin: Any, task: dict[str, Any], root: Path, left: list[str]) -> None:
        """The builder step of `task` on the copy, as `_task_order` and `_execute_task` would start it."""
        ahead: _Ahead = twin._ahead_now
        try:
            with self._lanes:
                if ahead.start():
                    shutil.copytree(root / "from", twin.workspace_dir.parent)
                    twin._take_up(task)
                    task["status"] = "IN_PROGRESS"
                    node_id, node_file = twin._resolve_target_node(str(task.get("target_node") or THESIS_FILE), task=task, fallback=THESIS_FILE)
                    task["target_node"] = node_id
                    tier = select_model_tier(failures=twin._vertex_failures(node_file), kind=twin._vertex_kind(node_file))
                    twin._execute_builder_step(task, model_tier=tier)
        except BaseException as exc:  # noqa: BLE001 - the task's own turn meets the same failure and reports it
            if not isinstance(exc, _Dropped):
                self.logger.log_event("AHEAD_STOPPED", task_id=task.get("task_id"), error=f"{type(exc).__name__}: {exc}"[:300])
        finally:
            ahead.finish()
            left.pop()
            shutil.rmtree(twin.workspace_dir.parent if left else root, ignore_errors=True)

    @contextmanager
    def _with_answers_ahead(self, task: dict[str, Any]) -> Iterator[None]:
        """The builder step of `task` may use what was written ahead for it."""
        ahead: _Ahead | None = self.__dict__.get("_ahead", {}).pop(str(task.get("task_id")), None)
        self._ahead_now = ahead
        try:
            yield
        finally:
            self._ahead_now = None
            if ahead is not None:
                ahead.drop()  # what it still writes nobody will ask for
                self.logger.log_event("ANSWERS_AHEAD_USED", task_id=task.get("task_id"), used=ahead.used, asked=len(ahead.asked))


def _no_author(*_args: Any, **_kwargs: Any) -> str:
    raise _Dropped  # the author is asked in the task's own turn, once
