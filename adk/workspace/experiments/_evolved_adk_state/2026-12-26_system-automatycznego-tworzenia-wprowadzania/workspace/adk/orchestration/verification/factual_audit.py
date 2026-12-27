"""Milestone checks of the whole workspace: the factual audit behind queue rebuilds, the PDF build, files still to come."""

from __future__ import annotations


import os
import re
import shutil
import tempfile
from pathlib import Path
from typing import Any

from adk.core.workspace_files import THESIS_FILE, RESULTS_FILE
from adk.orchestration import agent_texts as texts
from adk.core.models import read_json_state, write_json_state
from adk.tools.verification import (
    compile_symbolic_references,
    run_isolated_tests,
)
from adk.orchestration.common import _fit_items
from adk.tools.building.page_fit import overflows
from adk.orchestration.verification.failure_kinds import _collect_report_issues
from adk.tools.verification.findings import PDF, TEXT, Finding


def _past_the_margin(workspace: Path) -> list[dict[str, Any]]:
    """What of the PDF just built in `workspace` stands past its margin (`page_fit.overflows`, §LXXXI)."""
    log, tex = workspace / "logs" / "tectonic.log", workspace / "thesis.tex"
    if not log.is_file() or not tex.is_file():
        return []
    return overflows(log.read_text(encoding="utf-8", errors="replace"), tex.read_text(encoding="utf-8", errors="replace"))


_ROMAN = {"i": 1, "v": 5, "x": 10}
# §XLVII H1: during the run the harness compiles `thesis.tex`; only publishing compiles `thesis.compiled.tex`.
# A `warning:` line has the same shape but stopped nothing (03 of 1.12: `Underfull \hbox` was reported as the error,
# the real one, `\section{\subsection{…}}` at line 164, never reached the writer; §LIII).
_TEX_ERROR = re.compile(r"^(?!warning:).*?(thesis(?:\.compiled)?\.tex):(\d+):\s*(.+)", re.MULTILINE)
_TEX_CHAPTER = re.compile(r"^\\chapter\*?\{")
_TEX_SECTION = re.compile(r"^\\section\*?\{")
_MD_CHAPTER = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
LINE_SHOWN = 200
_UNDEFINED_AT = re.compile(r"^l\.\d+ .*?(\\[A-Za-z@À-ž]+)\s*$", re.MULTILINE)


def pdf_error_location(log_text: str, workspace: Path) -> str:
    """The first LaTeX error as a place the writer can fix: the chapter of `thesis.md` it is in and the offending
    line. The k-th chapter heading of the compiled TeX is the k-th `## ` chapter of thesis.md. Empty when the log
    names no line of the thesis (§XLII.3.3)."""
    m = _TEX_ERROR.search(log_text)
    if not m or not (tex := workspace / m.group(1)).is_file():
        return ""
    lines = tex.read_text(encoding="utf-8", errors="replace").splitlines()
    number = int(m.group(2))
    shown = lines[number - 1].strip()[:LINE_SHOWN] if 0 < number <= len(lines) else ""
    # A thesis template: chapters are `\chapter` and `###` becomes `\section`; a paper: chapters are `\section`.
    sectioning = _TEX_CHAPTER if any(_TEX_CHAPTER.match(line) for line in lines) else _TEX_SECTION
    heading_index = sum(1 for line in lines[: max(number - 1, 0)] if sectioning.match(line))
    md = workspace / THESIS_FILE
    headings = _MD_CHAPTER.findall(md.read_text(encoding="utf-8", errors="replace")) if md.is_file() else []
    if heading_index == 0 or heading_index > len(headings):
        return texts.pdf_error_outside_chapters(shown, m.group(3).strip())
    chapter = _chapter_number(headings[heading_index - 1]) or heading_index
    error = m.group(3).strip()
    # TeX prints the input line up to the token it could not resolve: `l.207 ...Z-score\ndla` names `\ndla` (G3).
    undefined = _UNDEFINED_AT.search(log_text) if "Undefined control sequence" in error else None
    named = texts.undefined_latex_command(undefined.group(1)) if undefined else ""
    return texts.pdf_error_in_chapter(chapter, shown, error) + named


_SECTION_MARKED = re.compile(r"^%% adk:(\d+(?:\.\d+)?)\s*$")


def pdf_error_section(log_text: str, workspace: Path) -> str:
    """The section (`3.2`) of thesis.md the first LaTeX error is in, from the `%% adk:` mark above its line; empty
    when the error stands before the chapter's first section or the log names no line. A chapter sent back for it
    revises only that section (it was written anew in full, 03 of 8.12: 3.1-3.2 seven times for one TikZ error)."""
    m = _TEX_ERROR.search(log_text)
    if not m or not (tex := workspace / m.group(1)).is_file():
        return ""
    lines = tex.read_text(encoding="utf-8", errors="replace").splitlines()[: int(m.group(2))]
    mark = next((mk.group(1) for line in reversed(lines) if (mk := _SECTION_MARKED.match(line.strip()))), "")
    return mark if "." in mark else ""


def _error_excerpt(log_text: str, context: int = 6) -> str:
    """The TeX error (`! …` with the lines after it, which name the input line) instead of the log's tail: in 02 and 04
    of 30.11 the error stood after ~50 harmless `Citation … undefined` warnings of a 4000-character tail (§XLVII H2)."""
    lines = log_text.splitlines()
    start = next((i for i, line in enumerate(lines) if line.startswith("!")), None)
    if start is None:
        start = next((i for i, line in enumerate(lines) if line.startswith("error:")), None)
    if start is None:
        return log_text[-1500:]
    return "\n".join(lines[start : start + context])


def _chapter_number(heading: str) -> int | None:
    """The number in `Rozdział 3`, `Chapter 3`, `Rozdział III` or a leading `2.` (03 of 29.11: `## 2. Literatura i luka
    badawcza` was no chapter for any check); None without one."""
    # §XLVII H11: a paper numbers its chapters `Section III` or `IV. Eksperymenty` (04 of 30.11).
    found = re.search(r"(?:rozdzia[łl]|chapter|section)\s+(\d+|[ivx]+)\b", heading.lower()) or re.match(
        r"\s*(\d+|[ivx]+)[.:)]\s", heading.lower()
    )
    if not found:
        return None
    token = found.group(1)
    if token.isdigit():
        return int(token)
    values = [_ROMAN[c] for c in token]
    return sum(-v if i + 1 < len(values) and v < values[i + 1] else v for i, v in enumerate(values))


def thesis_missing_chapters(thesis_text: str, expected: dict[int, str]) -> list[int]:
    """Planned chapters (number -> title) with no `## ` heading in the thesis: a heading counts by its number
    (`Rozdział 3`, `Chapter 3`) or, without one, by the planned title it contains."""
    found: set[int] = set()
    for match in re.finditer(r"^##\s+([^\n]+)", thesis_text, flags=re.MULTILINE):
        heading = match.group(1).lower()
        number = _chapter_number(heading)
        if number is not None:
            found.add(number)
            continue
        hit = next((n for n, title in expected.items() if title and title.lower()[:18] in heading), None)
        if hit is not None:
            found.add(hit)
    return [n for n in expected if n not in found]


class FactualAuditMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _expected_chapters(self) -> dict[int, str]:
        """The chapters this thesis must have (number -> title): only the plan's `planned_chapters` — no canonical
        six (2026-11-17: 5 planned chapters, the final gate demanded a sixth; §XIII F6)."""
        return self._planned_chapter_titles()

    def _get_pending_future_files(self, current_task: dict[str, Any]) -> set[str]:
        """Return filenames scheduled to be created by subsequent TODO tasks in the queue."""
        pending: set[str] = set()
        if not self.task_queue_path.exists():
            return pending
        tasks = read_json_state(self.task_queue_path)
        if not isinstance(tasks, list):
            return pending

        current_id = str(current_task.get("task_id", ""))
        found_current = False
        h = self._project_h()
        run = h.edges.get("R:run") if h is not None else None

        for t in tasks:
            if not isinstance(t, dict):
                continue
            t_id = str(t.get("task_id", ""))
            if t_id == current_id:
                found_current = True
                continue
            if found_current and t.get("status") in ("TODO", "WAITING"):
                path_str = str(t.get("target_node", "")).partition("#")[0]
                if path_str:
                    pending.add(Path(path_str).name)
                    pending.add(path_str)
                # Code the experiment still has to run: its results and figures are pending too (from R in H).
                if run is not None and run.members.get(path_str) in ("P", "C"):
                    plots_file = str(run.spec.get("plots") or "").partition(":")[0]
                    pending.update({m for m, role in run.members.items() if role == "O"} | {"figures"} | ({plots_file} - {""}))
        return pending

    def _audit_factual_state(self, report: dict[str, Any]) -> dict[str, Any]:
        """Read the workspace as it is. The next queue is built from this, not from the abandoned plan."""
        h = self._project_h()
        test_res = run_isolated_tests(
            self.workspace_dir,
            verification_dir=self.adk_root / "tools" / "verification",
            planned=h.planned_python() if h is not None else (),
            skip=self._untouched_author_code(),
        )
        files: list[str] = []
        if self.workspace_dir.exists():
            for path in sorted(self.workspace_dir.rglob("*")):
                if path.is_file() and "__pycache__" not in path.parts and ".compiled." not in path.name:
                    files.append(path.relative_to(self.workspace_dir).as_posix())

        expected = self._expected_chapters()
        thesis = self.workspace_dir / THESIS_FILE
        thesis_text = thesis.read_text(encoding="utf-8") if thesis.exists() else ""
        chapters_missing = thesis_missing_chapters(thesis_text, expected) if self.include_docs else []

        symbolic_errors: list[str] = []
        if thesis.exists() and self.include_docs:
            compiled = compile_symbolic_references(thesis, self.workspace_dir)
            symbolic_errors = _fit_items([str(err) for err in compiled.get("errors", [])])

        csv_columns: list[str] = []
        csv_path = self.workspace_dir / RESULTS_FILE
        if csv_path.exists():
            header = csv_path.read_text(encoding="utf-8", errors="replace").splitlines()
            csv_columns = [part.strip() for part in header[0].split(",")] if header else []

        trigger_issues = _collect_report_issues(report)
        audit = {
            "files": files,
            "pytest_status": test_res.get("status"),
            "pytest_errors": [str(err) for err in test_res.get("errors", [])][:8],
            "chapters_present": [n for n in expected if n not in chapters_missing],
            "chapters_missing": chapters_missing,
            "symbolic_errors": symbolic_errors,
            "csv_columns": csv_columns,
            "trigger_issues": trigger_issues,  # as they are: a finding keeps its kind (F3)
        }
        write_json_state(self.state_dir / "factual_audit.json", audit)
        return audit

    def _pdf_failure_report(self) -> dict[str, Any] | None:
        """Compile the thesis. A failure comes back as a queue-rebuild reason. `HARNESS_SKIP_PDF=1` (the test suite)
        skips the LaTeX build; which agents answered — a model or a simulation — never changes this path."""
        if os.environ.get("HARNESS_SKIP_PDF") == "1":
            return None
        thesis_md = self.workspace_dir / THESIS_FILE
        if not thesis_md.exists():
            return {"status": "FAIL", "issues": [Finding(texts.NO_THESIS_FOR_PDF, kind=PDF, file=THESIS_FILE)]}
        try:
            failure = self._compile_thesis(self.workspace_dir)
        except Exception as exc:
            return {"status": "FAIL", "issues": [Finding(f"{texts.PDF_FAILED}: {exc}", kind=PDF, file=THESIS_FILE)]}
        if failure is None:
            return None
        located, log_text = failure
        # §XLII.3.3: the place first — three rebuilds of 02 (28.11) got only the tail of the log and changed nothing.
        # F3: the failure says it is the PDF's, so the queue rebuild gives it a `*_PDF` task checked by compiling (G2)
        # whatever its message says; the wording used to decide that (§LVII.10).
        message = f"{texts.PDF_FAILED}.{' ' + located if located else ''}\n{log_text}"
        return {"status": "FAIL", "issues": [Finding(message, kind=PDF, file=THESIS_FILE, section=self._tex_error_section(self.workspace_dir))]}

    @staticmethod
    def _tex_error_section(workspace: Path) -> str:
        log_path = workspace / "logs" / "tectonic.log"
        return pdf_error_section(log_path.read_text(encoding="utf-8", errors="replace"), workspace) if log_path.is_file() else ""

    def _chapter_compile_findings(self, chapter: int) -> list[str]:
        """B3 (audit of 7.12): the chapter of a task compiled on its own, the way code is compiled at its write, instead
        of a family of patterns over its LaTeX: a stray `$` after a pointer in 01 passed every pattern and only the PDF
        at the end failed, with no chapter left to answer for it. The thesis keeps every chapter's heading (so the
        place names the right chapter) and only this chapter's text. Skipped like the PDF (`HARNESS_SKIP_PDF=1`)."""
        thesis_md = self.workspace_dir / THESIS_FILE
        if os.environ.get("HARNESS_SKIP_PDF") == "1" or not thesis_md.is_file():
            return []
        text = thesis_md.read_text(encoding="utf-8", errors="replace")
        heads = list(_MD_CHAPTER.finditer(text))
        mine = [i for i, m in enumerate(heads) if (_chapter_number(m.group(1)) or i + 1) == chapter][:1]
        if not mine:
            return []
        def keeping(kept: list[int]) -> str:
            return text[: heads[0].start()] + "".join(
                text[m.start(): heads[i + 1].start() if i + 1 < len(heads) else len(text)] if i in kept else m.group(0) + "\n\n"
                for i, m in enumerate(heads)
            )

        with tempfile.TemporaryDirectory(prefix="adk_chapter_") as tmp:
            copy = Path(tmp) / "workspace"
            shutil.copytree(self.workspace_dir, copy, ignore=shutil.ignore_patterns("logs", "__pycache__", ".*cache", "thesis.pdf"))
            try:
                # the chapter answers only for what it adds: when the headings alone fail (template, front matter,
                # the build itself) every chapter would be blamed and none could fix it; the PDF gate owns that
                (copy / THESIS_FILE).write_text(keeping([]), encoding="utf-8")
                if self._compile_thesis(copy) is not None:
                    self.logger.log_event("CHAPTER_COMPILE_SKIPPED", chapter=chapter, error="the thesis without any chapter text does not compile")
                    return []
                (copy / THESIS_FILE).write_text(keeping(mine), encoding="utf-8")
                failure = self._compile_thesis(copy)
                section = self._tex_error_section(copy) if failure else ""
                past = [] if failure else [p for p in _past_the_margin(copy) if p["chapter"] in ("", str(chapter))]
            except Exception as exc:  # noqa: BLE001 - a build that cannot run is no finding of the chapter's text
                self.logger.log_event("CHAPTER_COMPILE_SKIPPED", chapter=chapter, error=str(exc)[:300])
                return []
        if failure is None:
            where = f"thesis.md, Chapter {chapter}"
            return [Finding(texts.past_the_margin(where, past), kind=TEXT, file=THESIS_FILE, chapter=chapter, section=str(past[0]["section"]))] if past else []
        located, log_text = failure
        return [Finding(texts.chapter_does_not_compile(chapter, located, log_text), kind=TEXT, file=THESIS_FILE, chapter=chapter, section=section)]

    def _compile_thesis(self, workspace: Path) -> tuple[str, str] | None:
        """Build the thesis of `workspace` to PDF; None when it compiled, else (the place of the first error, the error)."""
        from adk.tools.building.thesis_publisher import compile_latex_to_pdf

        tex_path = self._thesis_latex(workspace)
        pdf_path = workspace / "thesis.pdf"
        compiled = compile_latex_to_pdf(tex_path, pdf_path)
        if compiled and pdf_path.exists() and pdf_path.read_bytes()[:5] == b"%PDF-":
            return None
        log_path = workspace / "logs" / "tectonic.log"
        full_log = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
        return pdf_error_location(full_log, workspace), _error_excerpt(full_log) if full_log else texts.NO_TECTONIC_LOG

    def _thesis_latex(self, workspace: Path) -> Path:
        """`thesis.tex` of `workspace` rendered from thesis.md with the planned template (pointers not yet resolved)."""
        from adk.benchmarks.tasks import BenchmarkTaskSpec
        from adk.tools.building.thesis_publisher import build_latex_source

        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        spec = BenchmarkTaskSpec(
            task_id=str(blueprint.get("task_id") or "live"),
            slug=str(blueprint.get("slug") or "live"),
            title_pl=str(blueprint.get("title_pl") or blueprint.get("title") or "Praca dyplomowa"),
            title_en=str(blueprint.get("title_en") or blueprint.get("title_pl") or "Thesis"),
            domain=str(blueprint.get("domain") or "general"),
            prompt=self.current_user_prompt,
            thesis_type=str(getattr(self, "planned_thesis_type", None) or blueprint.get("thesis_type") or "inzynierska"),
            template_name=blueprint.get("template_name"),
        )
        return build_latex_source(
            spec,
            workspace,
            template_name=spec.template_name,
            thesis_type=spec.thesis_type,
            abstract=str(blueprint.get("thesis_statement") or ""),
        )
