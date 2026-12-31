"""Layer 2: run a builder agent and write its output to the workspace."""

from __future__ import annotations


import ast
import csv
import re
import time
from pathlib import Path
from typing import Any

from adk.orchestration.building.plan_facts import plan_setting
from adk.core.workspace_files import LARGE_FILE_BYTES, RESULTS_FILE, broken_figures, is_test_file, read_sample
from adk.hypergraph import save
from adk.hypergraph.model import module_import_path, section_id
from adk.hypergraph.oracles import stub_functions
from adk.hypergraph.schedule import CONTENT_STATE
from adk.orchestration import agent_texts as texts
from adk.orchestration.run.author_changes import changes_of_section
from adk.tools.verification.results_format import SETTING, row_key
from adk.tools.building.doc_editor import section_span
from adk.tools.building.paragraphs import numbered
from adk.core.models import read_json_state
from adk.orchestration.common import (
    GAPS_SECTION_TITLE,
    THESIS_FILE,
    available_package_imports,
    _is_document,
    MaterializationError,
)
from adk.orchestration.verification.failure_kinds import _collect_report_issues
from adk.orchestration.verification.findings import without_symbols

# pytest summary line: `FAILED path.py::Class::test_name - message` (or ERROR)
_FAILED_TEST_LINE = re.compile(r"^(?:FAILED|ERROR)\s+(\S+?\.py)::(\S+?)(?:\s+-\s+(.*))?$", re.MULTILINE)


def _test_function_source(path: Path, qualname: str) -> str | None:
    """Source of `Class::test` or `test` (parametrization suffix ignored) in a test file."""
    try:
        source = path.read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(source)
    except (OSError, SyntaxError, ValueError):
        return None
    scope: list[ast.stmt] = tree.body
    node: ast.stmt | None = None
    for part in [p.split("[")[0] for p in qualname.split("::")]:
        node = next((n for n in scope if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == part), None)
        if node is None:
            return None
        scope = node.body if isinstance(node, ast.ClassDef) else []
    return ast.get_source_segment(source, node) if node is not None else None


_POINTER = re.compile(r"\\ref_(?:ast|csv|fig)\{[^}]*\}")
_REPAIR_TASK = re.compile(r"_FIX|^Q\d+_|^GATE_3")


REJECTED_TEXT_CHARS = 3000  # one text of a writer's rejected answer given back to it


def _rejected_output(output: Any, document: bool) -> Any:
    """What of a rejected answer goes back to its agent. An unparsable one only as the start of its raw text, which
    `content` and `section_content` repeat; for the writer every text is cut, since the error names what to change and
    the text is in `existing_content` (§LXVII.4 N6, 12.12: 01 got its 25k-character answer back three times, 77k)."""
    if not isinstance(output, dict):
        return output
    if "raw_response" in output:
        output = {k: v for k, v in output.items() if k not in ("content", "section_content")}
    if not document and "raw_response" not in output:
        return output

    def cut(value: Any) -> Any:
        if isinstance(value, str) and len(value) > REJECTED_TEXT_CHARS:
            return value[:REJECTED_TEXT_CHARS] + f"… [{len(value) - REJECTED_TEXT_CHARS} more characters left out]"
        if isinstance(value, list):
            return [cut(v) for v in value]
        if isinstance(value, dict):
            return {k: cut(v) for k, v in value.items()}
        return value

    return cut(output) if document else {**output, "raw_response": cut(output["raw_response"])}


def _stubs(source: str) -> list[str]:
    """The functions and methods of a module still without an implementation (none for code that does not parse)."""
    try:
        return stub_functions(source)
    except SyntaxError:
        return []
_ABOUT_LITERATURE = re.compile(r"\\ref_lit|\\cite|LITERATURE_NUMBER|citation|literatur|paper", re.IGNORECASE)
DOC_CONTEXT_BUDGET = 60000


def sections_named(text: str, chapter: str, count: int) -> list[int]:
    """The sections `N.k` of chapter `chapter` (1 <= k <= count) that `text` names, in order: the localized findings
    of the harness ("Chapter 4, section 4.2") and the reviewer's ("w podsekcji 4.4", "Section 4.2 and 4.3")."""
    found = {int(m.group(2)) for m in re.finditer(r"(?<![\d.,])(\d+)\.(\d+)(?![\d.,]\d)", text) if m.group(1) == chapter}
    return sorted(k for k in found if 1 <= k <= count)


def with_numbered_section(existing: str, document: str, part: str) -> str:
    """`existing` with the paragraphs of section `part` numbered `[¶n]`, for edits by number (§LXX); as it was when
    the section is not in it whole (no heading yet, or clipped)."""
    span = section_span(document, part)
    section = document[span[0] : span[1]].rstrip() if span else ""
    return existing.replace(section, numbered(section), 1) if section and section in existing else existing


def _document_context(document: str, task_description: str, target_node: str = "") -> str:
    """The outline of a long document plus the part the task works on: the whole target chapter (from `target_node`'s
    `#chN` anchor first, else `task_description`), or the chapters holding the pointers the task names, or (neither)
    the end of the document. 2026-11-15: a chapter was cut to 1500 characters before "replace the section", and CRITIC
    tasks fixing pointers saw only the last 600 characters, never the chapters with the pointers (13 failed attempts)."""
    from adk.tools.building.doc_editor import _extract_canonical_chapter_num

    outline = "\n".join(
        [line for line in document.splitlines() if line.strip().startswith(("#", "\\chapter", "\\section", "\\subsection"))][:30]
    )
    heads = list(re.finditer(r"^##\s+([^\n]+)$", document, flags=re.MULTILINE))
    chapters = [
        (
            None if m.group(1).strip() == GAPS_SECTION_TITLE else (_extract_canonical_chapter_num(m.group(1)) or i + 1),
            document[m.start() : heads[i + 1].start() if i + 1 < len(heads) else len(document)].strip(),
        )
        for i, m in enumerate(heads)
    ]
    _, _, anchor = str(target_node).partition("#ch")
    target = int(anchor) if anchor.isdigit() else _extract_canonical_chapter_num(task_description)
    pointers = set(_POINTER.findall(task_description))
    # Both, when the task has both: a repair of chapter 4 that names a broken pointer of chapter 3 needs to see chapter 3
    # (§XXXVII.5: the `elif` showed one or the other, and the writer never saw the pointer it was to fix).
    parts: list[str] = []
    labels: list[str] = []
    if target is not None:
        parts += [text for number, text in chapters if number == target]
        labels.append(texts.chapter_context_label(target))
    if pointers and (extra := [text for _, text in chapters if text not in parts and any(p in text for p in pointers)]):
        parts += extra
        labels.append(texts.POINTER_CHAPTERS_LABEL)
    label = "\n".join(labels) if parts else ""
    body = "\n\n".join(parts)
    if not body:
        body, label = document[-600:], texts.DOCUMENT_TAIL_LABEL
    elif len(body) > DOC_CONTEXT_BUDGET:
        body = body[:DOC_CONTEXT_BUDGET] + texts.clipped(len(body) - DOC_CONTEXT_BUDGET)
    return f"{texts.DOCUMENT_OUTLINE_LABEL}\n{outline}\n\n{label}\n{body}"


RESULTS_REQUIRED = ("method", "metric", "value")
RESULTS_OPTIONAL = ("std_dev", "n_runs", SETTING)


def _results_format_problem(path: Path) -> str:
    """Why `results.csv` breaks its contract (empty: it keeps it): columns `method,metric,value` (+ `std_dev,n_runs`,
    `setting`), one row per method, metric and setting, and the aggregate row (empty `setting`) of every method and
    metric that has settings (§LII). Until 2026-11-21 the contract was only in the prompts: 02 wrote a row per seed
    with an extra `seed` column, and a thesis pointer `method+metric` silently cited the first seed."""
    if not path.is_file():
        return ""  # a missing file is reported by the experiment itself
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = [c.strip() for c in reader.fieldnames or []]
        rows = list(reader)
    extra = [c for c in columns if c not in RESULTS_REQUIRED + RESULTS_OPTIONAL]
    missing = [c for c in RESULTS_REQUIRED if c not in columns]
    keys = [row_key(r) for r in rows]
    repeated = sorted({k for k in keys if keys.count(k) > 1})
    pairs = {k.partition("@")[0] for k in keys}
    no_aggregate = sorted(p for p in pairs if p not in keys)  # settings without the aggregate row of their pair
    bad_settings = sorted({str(r.get(SETTING)) for r in rows if ":" in str(r.get(SETTING) or "") or ("=" not in str(r.get(SETTING) or "=") )})
    if missing or extra or repeated or no_aggregate or bad_settings:
        return texts.results_format_broken(missing, extra, repeated, no_aggregate, bad_settings)
    return ""


def _results_measure_nothing(path: Path, declared: list[str]) -> str:
    """Why a `results.csv` written by a clean run measured nothing: no rows, or no row for a declared metric."""
    if not path.is_file():
        return ""
    with path.open(encoding="utf-8", newline="") as handle:
        measured = {str(r.get("metric") or "").strip().lower() for r in csv.DictReader(handle)} - {""}
    missing = [m for m in declared if m and m.lower() not in measured]
    return texts.experiment_metrics_missing(missing) if missing or not measured else ""


class BuildingMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""


    def _builder_of(self, task: dict[str, Any]) -> tuple[str, Path]:
        """The active agent that builds `task` and its prompt file."""
        registry = read_json_state(self.registry_path).get("agents", {})
        agent_id = self._resolve_active_agent(
            task.get("assigned_agent"), fallback="seed_coder", role=self._task_role(task),
            mode="repair" if task.get("repair_of") else "write",
        )
        agent_md = self.adk_root / registry.get(agent_id, {}).get("path", f"agents/building/{agent_id}.md")
        return agent_id, agent_md if agent_md.exists() else self.adk_root / "agents" / "building" / "seed_coder.md"

    def _execute_builder_step(self, task: dict[str, Any], model_tier: str) -> dict[str, Any]:
        """Invoke Layer 2 builder agent and apply deterministic Python AST / doc tools."""
        agent_id, agent_md = self._builder_of(task)
        task["assigned_agent"] = agent_id

        node_id, node_path = self._resolve_target_node(task.get("target_node") or THESIS_FILE, task=task, fallback=THESIS_FILE)
        task["target_node"] = node_id
        full_target = self.workspace_dir / node_path
        existing_content = full_target.read_text(encoding="utf-8") if full_target.exists() else ""

        # A long document goes in as its outline plus the part the task works on, never as a whole.
        if node_path.endswith((".md", ".tex")) and len(existing_content) > 1500:
            payload_existing_content = _document_context(existing_content, str(task.get("description", "")), str(node_id))
        else:
            payload_existing_content = existing_content

        if node_path.endswith(".py") and isinstance(focus := task.get("repair_focus"), dict) and focus.get("symbols"):
            payload_existing_content = without_symbols(payload_existing_content, focus["symbols"])
        self.logger.log_step(
            "BUILDING",
            f"Zadanie {task.get('task_id')} -> agent '{agent_id}' na wierzchołku {node_id} ({node_path})",
            {"model_tier": model_tier, "include_docs": self.include_docs},
        )
        # The task's content and the slice of H its vertex determines; nothing else about the project (Audit VIII §X).
        builder_payload: dict[str, Any] = {
            "user_prompt": self.current_user_prompt,
            # The harness's own copies of the description stay out: in 01 of 30.11 `planned_description` doubled a
            # 13k-character task to 25.8k (§XLVII H13).
            "task": {k: v for k, v in task.items() if k not in ("planned_description", "results_base_description")},
            "target_file": node_path,
            "existing_content": payload_existing_content,
            # One source of truth for external imports (D2): the canonical import line of every package this
            # fixed environment provides. Anything else is unavailable for the whole run (D1).
            "available_packages": available_package_imports(),
            **self._context_for(self._task_vertex(task), node_path),
        }
        # Text writers do not import anything.
        if agent_id == "seed_writer":
            builder_payload.pop("available_packages")
        # A repair of the text that is not about the literature needs no paper cards: 02 of 30.11 sent 39.5k characters
        # of them to each of three repairs of one TikZ line (§XLVII P1).
        if _REPAIR_TASK.search(str(task.get("task_id") or "")) and not _ABOUT_LITERATURE.search(str(task.get("description") or "")):
            builder_payload.pop("papers", None)
        done_when = self._done_when(node_path, builder_payload)
        if done_when:
            builder_payload["done_when"] = done_when
        # A repair sees the tests it has to satisfy, not only a prose summary of their failure.
        if task.get("repair_of") and not (_is_document(node_path) or agent_id == "seed_writer"):
            failing = self._failing_test_sources()
            if failing:
                builder_payload["failing_tests"] = failing

        rejected_outputs = self.__dict__.setdefault("_last_rejected_outputs", {})
        # Per vertex, not per file: chapter 2.4 was given the rejected answer of 2.3 (24.12, §LXXXII).
        if node_id in rejected_outputs and not task.get("stuck"):  # stuck: a new approach, not the old answer (§LXXIII.3)
            builder_payload["previous_rejected_answer"] = rejected_outputs[node_id]
        if task.get("interface_sides"):
            builder_payload["interface_sides"] = task["interface_sides"]

        writer = {"agent": agent_id, "task_id": str(task.get("task_id", ""))}
        # `revise_sections`: a chapter sent back by `_requeue_stale_chapters` with the sections at fault (§LXIII.0).
        revision = bool(
            task.get("repair_of") or task.get("review_round") or task.get("by_author") or "revise_sections" in task
            or _REPAIR_TASK.search(str(task.get("task_id") or ""))
        )
        if node_path.endswith(".py") and not is_test_file(Path(node_path).name) and agent_id != "seed_writer" and not revision:
            if len(_stubs(existing_content)) >= 2:
                return self._write_by_function(agent_md, builder_payload, model_tier, node_path, full_target, task, writer, rejected_outputs, agent_id)
        sections = (builder_payload.get("chapter") or {}).get("sections") or []
        if agent_id != "seed_writer" or not sections:
            return self._answer_and_write(agent_md, builder_payload, model_tier, node_path, task, writer, rejected_outputs, agent_id)
        chapter = re.search(r"#ch(\d+)$", str(node_id))
        chapter_no = chapter.group(1) if chapter else "?"
        base = str(task.get("description", ""))
        # A repair or a review round changes the sections its findings name, one answer each; without a named section
        # one answer returns only the sections it changes. One answer of a whole revised chapter (five sections, ~27k
        # characters) ran into the output limit and was cut off (02 of 4.12, §LVI P1), and a review round rewrote every
        # section anew and brought new faults each round (§LVI P7).
        if revision:
            given = task.get("revise_sections")
            named = [k for k in given if 1 <= k <= len(sections)] if isinstance(given, list) else sections_named(base, chapter_no, len(sections))
            if not named:
                changes = changes_of_section(task.get("author_changes") or [], chapter_no, None)
                document = full_target.read_text(encoding="utf-8") if full_target.exists() else ""
                # The chapter's paragraphs numbered too (§LXXII): the repairs of 02 of 13.12 (`_FIX`) came here, saw no
                # numbers, and answered by number anyway.
                payload = {**builder_payload, "task": {**builder_payload["task"], "description": base + texts.REVISE_CHANGED_SECTIONS_ONLY},
                           "existing_content": with_numbered_section(str(builder_payload.get("existing_content") or ""), document, chapter_no),
                           **({"author_changes": changes} if changes else {})}
                whole = {**writer, "author_changes": changes}
                return self._answer_and_write(agent_md, payload, model_tier, node_path, task, whole, rejected_outputs, agent_id, chapter_no)
            plan = [
                (k, texts.revise_section_task(
                    # The second run of an author's request rewrites the section whole (`author_task_retry`).
                    base, f"{chapter_no}.{k}", sections[k - 1]["title"], self._author_edited(str(node_id), k) and not task.get("author_retry"),
                ))
                for k in named
            ]
        else:
            # A chapter with planned sections is written one section per answer (§LV): one answer of a whole chapter
            # was 400-1200 words, and the theses of 1.12 had 4k words in 23 pages. The task and its verification stay
            # the chapter's; each answer sees the sections written before it.
            plan = [
                (k, texts.write_section_task(base, f"{chapter_no}.{k}", s["title"], s["focus"], k == 1, k == len(sections)))
                for k, s in enumerate(sections, 1)
                if not self._author_edited(str(node_id), k)  # the author's own written section is kept; a critic may still revise it (§LXXVIII)
            ]
            if not plan:
                return {"status": "ok", "output": {}}
        llm_res: dict[str, Any] = {}
        for k, description in plan:
            document = full_target.read_text(encoding="utf-8") if full_target.exists() else ""
            # The author's changes of this section: given to the writer and checked at the write (`author_changes`).
            changes = changes_of_section(task.get("author_changes") or [], chapter_no, k)
            existing = _document_context(document, description, str(node_id)) if len(document) > 1500 else document
            payload = {
                **builder_payload,
                "task": {**builder_payload["task"], "description": description},
                # Numbered wherever the section exists, not in a revision only: a writing task of a chapter already
                # written answered with edits too (02 of 13.12, R1_5), and the numbers it guessed did not exist.
                "existing_content": with_numbered_section(existing, document, f"{chapter_no}.{k}"),
                **({"author_changes": changes} if changes else {}),
            }
            of_section = {**writer, "author_changes": changes}
            llm_res = self._answer_and_write(
                agent_md, payload, model_tier, node_path, task, of_section, rejected_outputs, agent_id, f"{chapter_no}.{k}",
            )
            # Only the author's own words mark a section as theirs: a section an author's comment was about stays the
            # writer's (13.12: every section an author task touched was "edits only" for good).
            self._section_written(str(node_id), k, {**writer, "author_edited": True} if changes else writer)
        return llm_res

    def _write_by_function(
        self, agent_md: Path, builder_payload: dict[str, Any], model_tier: str, node_path: str, full_target: Path,
        task: dict[str, Any], writer: dict[str, str], rejected_outputs: dict[str, Any], agent_id: str,
    ) -> dict[str, Any]:
        """A module with several stubs is written one function per answer, the way a chapter is written by section
        (§LV). Over the runs of 24.11-7.12 a whole module in one answer passed at once in 79% of first builds up to 30
        lines and in 36-43% at 31-100 (scripts/repair_paths.py); the functions themselves are short (median 10 lines).
        The task and its verification stay the module's; each answer sees the functions written before it."""
        base = str(task.get("description", ""))
        planned = _stubs(full_target.read_text(encoding="utf-8"))
        llm_res: dict[str, Any] = {}
        for k, symbol in enumerate(planned, 1):
            current = full_target.read_text(encoding="utf-8")
            if symbol not in _stubs(current):
                continue  # an earlier answer implemented it too
            payload = {
                **builder_payload,
                "task": {**builder_payload["task"], "description": texts.write_function_task(base, symbol, k, len(planned))},
                "existing_content": current,
            }
            llm_res = self._answer_and_write(agent_md, payload, model_tier, node_path, task, writer, rejected_outputs, agent_id)
            self.logger.log_event("FUNCTION_WRITTEN", task_id=task.get("task_id"), file=node_path, symbol=symbol, k=k, n=len(planned))
        return llm_res

    def _section_written(self, chapter: str, k: int, writer: dict[str, str]) -> None:
        """The section vertex of an accepted answer: written, by whom (§LVIII.4); verified only with its chapter."""
        h = self._project_h()
        section = h.vertices.get(section_id(chapter, k)) if h is not None else None
        if section is None:
            return
        # The author's own edit stays marked through later revisions: they keep the author's wording.
        kept = {"author_edited": True} if (section.last_writer or {}).get("author_edited") else {}
        section.state, section.last_writer = CONTENT_STATE["section"], {**dict(writer), **kept}
        save(h, self.hypergraph_path)
        self.logger.log_event("VERTEX_STATE", vertex=section.id, state=section.state, task_id=writer.get("task_id"))


    def _author_edited(self, chapter: str, k: int) -> bool:
        h = self._project_h()
        section = h.vertices.get(section_id(chapter, k)) if h is not None else None
        return bool(section is not None and (section.last_writer or {}).get("author_edited"))

    def _answer_and_write(
        self, agent_md: Path, builder_payload: dict[str, Any], model_tier: str, node_path: str, task: dict[str, Any],
        writer: dict[str, str], rejected_outputs: dict[str, Any], agent_id: str, part: str = "",
    ) -> dict[str, Any]:
        """One answer of the builder, written to its file; a rejected answer is retried once right away. `part`: the
        chapter or section of thesis.md the answer works on (`4.1`, `4`)."""
        llm_res = self._call_agent(agent_md, builder_payload, model_tier=model_tier, provider=self.provider)
        if isinstance(cut := (llm_res.get("output") or {}).get("cut_off"), int):
            self.logger.log_event("ANSWER_CUT_OFF", task_id=task.get("task_id"), agent=agent_id, chars=cut)
        try:
            self._materialize_workspace_artifact(node_path, llm_res.get("output", {}), writer=writer, part=part)
        except MaterializationError as exc:
            # A rejected answer (unparsable code, wrong shape, unexplained contract change) is deterministic and
            # self-describing, so the same agent gets the exact message once, right away, before any planner or
            # evolution call (Audit I §5.4 / R7). A second rejection goes the regular way.
            self.logger.log_step(
                "BUILDING_RETRY",
                f"Odpowiedź dla zadania {task.get('task_id')} odrzucona; natychmiastowe ponowienie u '{agent_id}'",
                {"error": str(exc)[:2000]},
            )
            self._record_evolution_event(
                {"type": "BUILDER_ANSWER_REJECTED", "task_id": task.get("task_id"), "agent": agent_id, "error": str(exc)[:2000]}
            )
            self._count_rejected_write(node_path, str(exc))
            retry_payload = {
                **{k: v for k, v in builder_payload.items() if k != "previous_rejected_answer"},  # the newer rejection replaces the older
                "rejected_answer": {
                    "error": str(exc),
                    "output": _rejected_output(llm_res.get("output", {}), _is_document(node_path)),
                    "instruction": texts.RETRY_INSTRUCTION,
                },
            }
            llm_res = self._call_agent(agent_md, retry_payload, model_tier=model_tier, provider=self.provider)
            try:
                self._materialize_workspace_artifact(node_path, llm_res.get("output", {}), writer=writer, part=part)
            except MaterializationError as exc2:
                # The vertex remembers a rejection that stood like a failed verification: the next attempt, the model
                # choice and the re-plan's dossier all see it (§XI B4, A). An answer the retry put right is not a failure
                # (§XXIX D6): it must not push the vertex to the large model.
                h = self._project_h()
                self._remember_verdict(h.owner_of(node_path) if h is not None else None, task.get("task_id"), [f"ANSWER_REJECTED: {exc2}"])
                self._count_rejected_write(node_path, str(exc2))
                rejected_outputs[task["target_node"]] = {
                    "error": str(exc2),
                    "output": _rejected_output(llm_res.get("output", {}), _is_document(node_path)),
                }
                raise
            rejected_outputs.pop(task["target_node"], None)
        else:
            rejected_outputs.pop(task["target_node"], None)
        return llm_res

    def _done_when(self, node_path: str, payload: dict[str, Any]) -> list[str]:
        """What the verification of this task will check, stated up front (U6, 2026-11-15: a task was prose only;
        the agent learned what counts as done from its first failure). The tests of a module come from its I bag."""
        if node_path.endswith(".py"):
            name = Path(node_path).name
            if is_test_file(name):
                return texts.done_when_test(node_path)
            return texts.done_when_module(node_path, list(payload.get("tested_by") or []))
        if _is_document(node_path):
            return texts.done_when_document(
                bool((payload.get("may_cite") or {}).get("available_csv_rows")), (payload.get("chapter") or {}).get("role")
            )
        return []

    def _failing_test_sources(self, limit: int = 12, budget: int = 60000) -> dict[str, dict[str, str]]:
        """`file::Class::test` -> {error, source} for the failing tests of the last verification report."""
        report = read_json_state(self.validation_report_path) if self.validation_report_path.exists() else {}
        if report.get("status") != "FAIL":
            return {}
        found: dict[str, dict[str, str]] = {}
        used = 0
        for match in _FAILED_TEST_LINE.finditer("\n".join(_collect_report_issues(report))):
            rel, qualname, error = match.group(1), match.group(2), (match.group(3) or "").strip()
            key = f"{Path(rel).name}::{qualname}"
            if key in found:
                continue
            candidates = (self.workspace_dir / rel, self.workspace_dir / Path(rel).name)
            path = next((p for p in candidates if p.is_file()), None)
            source = _test_function_source(path, qualname) if path else None
            if not source or used + len(source) > budget:
                continue
            found[key] = {"error": error, "source": source}
            used += len(source)
            if len(found) >= limit:
                break
        return found

    def _collect_workspace_snapshot(self) -> dict[str, Any]:
        """The code and the results files in workspace/, for the red team at the defense."""
        code_files: dict[str, str] = {}
        csv_files: dict[str, str] = {}
        if self.workspace_dir.exists():
            for p in sorted(self.workspace_dir.rglob("*")):
                if not p.is_file() or "__pycache__" in p.parts or p.name == ".gitkeep":
                    continue
                rel_parts = p.relative_to(self.workspace_dir).parts
                if "benchmarks" in rel_parts or ".git" in rel_parts:
                    continue
                rel = p.relative_to(self.workspace_dir).as_posix()
                if p.suffix == ".py":
                    code_files[rel] = p.read_text(encoding="utf-8", errors="ignore")
                elif p.suffix == ".csv":  # the author's large table: its head (2026-12-21)
                    csv_files[rel] = read_sample(p) if p.stat().st_size > LARGE_FILE_BYTES else p.read_text(encoding="utf-8", errors="ignore")
        return {"code_files": code_files, "csv_files": csv_files}

    def _experiment_still_stubbed(self) -> bool:
        """A module the experiment runs (a code member of R in H) is still a stub: running it can only raise
        NotImplementedError (mock 01, 2026-11-18: DATA_FAILED after config.py while core.py was a stub)."""
        from adk.hypergraph.oracles import is_stub

        h = self._project_h()
        run = h.edges.get("R:run") if h is not None else None
        if run is None:
            return False
        for member, role in run.members.items():
            path = self.workspace_dir / member
            if role not in ("P", "C") or not member.endswith(".py") or not path.is_file():
                continue
            try:
                if is_stub(path.read_text(encoding="utf-8", errors="replace")):
                    return True
            except (SyntaxError, ValueError):
                continue  # an unparsable module is the syntax guard's finding; the run shows the real error
        return False

    def _refresh_experiment_after_code(self, node_id: str, full: bool = False) -> None:
        """After any change to Python code, results are whatever the declared entrypoint just wrote. A change runs the
        smoke run (the parameters module's `SMOKE_OVERRIDES`); `full` the run whose results the thesis reports
        (`_full_experiment_run`, §LXXIII.7)."""
        node_path = str(node_id).partition("#")[0]
        if not node_path.endswith(".py"):
            return
        if self._experiment_still_stubbed():
            self._last_experiment_error = ""
            return
        from adk.tools.building.experiment_runner import execute_workspace_experiment, figure_problems

        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        entrypoint = str(plan_setting(self._project_h(), blueprint, "entrypoint")).strip()
        plots = str(plan_setting(self._project_h(), blueprint, "plots")).strip()
        # The figures run only on results that passed their checks: run together, a figures script that read an
        # incomplete results.csv raised first and took the blame for the experiment (03 of 28.11; the mock of 03).
        parameters = str(plan_setting(self._project_h(), blueprint, "parameters")).strip()
        smoke = None if full or not parameters.endswith(".py") else module_import_path(parameters)
        result = execute_workspace_experiment(self.workspace_dir, entrypoint=entrypoint or None, smoke=smoke)
        if result.get("normalized"):
            self.logger.log_event("RESULTS_NORMALIZED", changes=result["normalized"])
        if result.get("ok") and (problem := _results_format_problem(self.workspace_dir / RESULTS_FILE)):
            result = {"ok": False, "error": problem}
        # The runner deletes results.csv before the run: a clean exit without it measured nothing (03 of 27.11: a
        # `run_experiment` that only read its config was verified, DATA_PRODUCED, and the results chapter was invented).
        if result.get("ok") and not result.get("skipped") and not (self.workspace_dir / RESULTS_FILE).is_file():
            result = {"ok": False, "error": texts.EXPERIMENT_NO_RESULTS}
        # A clean exit with a file that lacks a declared metric measured nothing either (01 of 29.11: `run_experiment`
        # caught every error, wrote the header alone, and results.csv and the results chapter were `verified`).
        declared = [str(m).strip() for m in plan_setting(self._project_h(), blueprint, "metrics")]
        if result.get("ok") and not result.get("skipped") and (problem := _results_measure_nothing(self.workspace_dir / RESULTS_FILE, declared)):
            result = {"ok": False, "error": problem}
        if result.get("ok") and not result.get("skipped") and plots:
            started = time.time()
            result = execute_workspace_experiment(self.workspace_dir, entrypoint=entrypoint or None, plots=plots, only_plots=True, smoke=smoke)
            if result.get("ok") and (broken := broken_figures(self.workspace_dir, started)):
                result = {"ok": False, "error": texts.figures_broken(broken)}
            elif result.get("ok") and (problems := figure_problems(self.workspace_dir, smoke is not None)):
                result = {"ok": False, "error": texts.figures_unreadable(problems)}
        if result.get("skipped") or result.get("ok"):
            self._last_experiment_error = ""
            if result.get("ok"):
                self._record_data_produced(full=smoke is None)
            return
        self._last_experiment_error = str(result.get("error") or texts.EXPERIMENT_NO_RESULTS)
        # The end of a traceback is the error; its first 400 characters were only the path of the runner (27.11: 31 events, none readable).
        err = self._last_experiment_error
        # The head names what is wrong in a finding of the harness, the tail is where a traceback ends (§LII).
        self.logger.log_event("DATA_FAILED", error=err if len(err) <= 900 else f"{err[:300]} … {err[-600:]}")
