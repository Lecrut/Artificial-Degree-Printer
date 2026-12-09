"""„Eksportuj i wstrzymaj” (§LXIII): the author pauses the run between two tasks, takes the thesis as LaTeX, and gives
it back edited, with notes, or goes on without them.

The viewer writes `state/pause_request.json`. Between two tasks (and before each pass of the final gate) the harness
renders the thesis as it stands to `state/export/praca.zip` (`thesis.tex` with the values in place and the section
marks, the bibliography, the figures, the template's class) and waits for the author's answer like any question of
the run (`ask_human`, kind `pause`): the process stays alive, so a thesis of the author's own pauses too. A file the
author drops in the viewer lands in `state/author_import/`. Every changed section becomes a writer task that carries
the change into thesis.md (the source; the TeX is rendered from it); the notes are sorted by `author_feedback_triage`
into sections to revise and modules to redesign, and take the routes of the final review (`_send_back`)."""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path
from typing import Any

from adk.core.human import ask_human
from adk.core.workspace_files import read_json_or
from adk.hypergraph import save
from adk.orchestration import agent_texts as texts
from adk.orchestration.common import THESIS_FILE, _RunState
from adk.orchestration.run.author_import import changed_parts, read_import
from adk.tools.building.thesis_layout import SECTION_MARK
from adk.orchestration.verification.thesis_checks import chapter_sections
from adk.orchestration.verification.thesis_review import review_findings

PAUSE_FILE = "pause_request.json"
EXPORT_DIR = "export"
EXPORT_ZIP = "praca.zip"
EXPORTED_TEX = "thesis.tex"  # the TeX the author was given, kept to read their edits against
IMPORT_DIR = "author_import"
# The folder of `main.py --author-feedback` (the viewer's „Wznów z poprawkami” on a finished or stopped run).
FEEDBACK_NOTES = "notes.json"
FEEDBACK_EXPORTED = "exported.tex"  # the LaTeX of the run the author downloaded and edited
_TEMPLATE_FILES = (".cls", ".sty", ".bst", ".png", ".jpg", ".pdf")  # the template's assets copied beside thesis.tex
# How to compile the zip; the same text as `viewer/server/utils/thesisExport.ts` (EXPORT_README).
EXPORT_README = """Praca w LaTeX-u - jak ją skompilować

Overleaf: New Project -> Upload Project -> ten plik zip.
Potem Menu -> Compiler: XeLaTeX -> Recompile (pdfLaTeX też działa, XeLaTeX lepiej składa polskie znaki).

Lokalnie: xelatex thesis, bibtex thesis, xelatex thesis, xelatex thesis (albo: tectonic thesis.tex).

Komentarzy "%% adk:N.k" nie usuwaj: po nich harness rozpoznaje podrozdziały, gdy wgrasz poprawiony plik z powrotem.
"""


def clear_pause(state_dir: Path) -> None:
    """A new run starts without a pause asked for or a file dropped in the run before."""
    (state_dir / PAUSE_FILE).unlink(missing_ok=True)
    shutil.rmtree(state_dir / IMPORT_DIR, ignore_errors=True)


class PauseMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _pause_if_requested(self, state: _RunState) -> bool:
        """Pause when the author asked; True when what they sent back made work (tasks, a module to re-design)."""
        if not (self.state_dir / PAUSE_FILE).is_file():
            return False
        exported = self._export_thesis()
        self.logger.log_event("RUN_PAUSED", exported=bool(exported))
        print("\n  [WSTRZYMANY] Praca do pobrania w viewerze; czekam na poprawki, uwagi albo „Kontynuuj bez uwag”.", flush=True)
        choice = ask_human(
            self.state_dir, texts.PAUSE_QUESTION, [texts.PAUSE_CONTINUE, texts.PAUSE_SEND], "author",
            details=self._pause_details(exported), free_text=True, kind="pause",
        )
        (self.state_dir / PAUSE_FILE).unlink(missing_ok=True)
        dropped = sorted((self.state_dir / IMPORT_DIR).glob("*")) if (self.state_dir / IMPORT_DIR).is_dir() else []
        if choice == texts.PAUSE_CONTINUE:
            shutil.rmtree(self.state_dir / IMPORT_DIR, ignore_errors=True)
            self.logger.log_event("RUN_RESUMED", notes=[], changed_sections=[])
            return False
        notes = [] if choice == texts.PAUSE_SEND else [choice]
        edits: dict[str, str] = {}
        if dropped and exported:
            edits, more = self._read_author_tex(dropped[-1], exported)
            notes += more
        shutil.rmtree(self.state_dir / IMPORT_DIR, ignore_errors=True)
        sent_back = self._take_author_feedback(state, edits, notes)
        self.logger.log_event("RUN_RESUMED", notes=notes, changed_sections=sorted(edits))
        return sent_back

    def _take_feedback_folder(self, state: _RunState, folder: Path) -> bool:
        """The author's edits and notes on a run that had ended, taken in as it resumes: the same comparison and routes
        as a pause. A LaTeX of an older run without the section marks is one note with the whole change."""
        notes = [str(n).strip() for n in read_json_or(folder / FEEDBACK_NOTES, []) if str(n).strip()]
        dropped = sorted(folder.glob("import.*"))
        exported = folder / FEEDBACK_EXPORTED
        edits: dict[str, str] = {}
        if dropped and exported.is_file() and SECTION_MARK in exported.read_text(encoding="utf-8", errors="replace"):
            edits, more = self._read_author_tex(dropped[-1], exported)
            notes += more
        elif dropped and exported.is_file():
            try:
                tex = read_import(dropped[-1])[0]
            except (OSError, ValueError, zipfile.BadZipFile) as exc:
                notes.append(texts.author_import_unreadable(dropped[-1].name, str(exc)))
            else:
                notes.append(texts.author_unmarked_change(exported.read_text(encoding="utf-8", errors="replace"), tex))
        sent = self._take_author_feedback(state, edits, notes)
        self.logger.log_event("AUTHOR_FEEDBACK_TAKEN", notes=notes, changed_sections=sorted(edits), sent_back=sent)
        print(f"  [POPRAWKI AUTORA] {len(edits)} zmienionych części, {len(notes)} uwag", flush=True)
        return sent

    def _export_thesis(self) -> Path | None:
        """The thesis as LaTeX the author can compile and edit: the values in place of the pointers, the section marks
        kept. Returns the exported `thesis.tex` (None without a thesis or when rendering fails)."""
        from adk.tools.building.thesis_publisher import _sanitize_unresolved_latex_tags
        from adk.tools.verification.ref_compiler import compile_symbolic_references

        if not (self.workspace_dir / THESIS_FILE).is_file():
            return None
        folder = self.state_dir / EXPORT_DIR
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        try:
            source = self._thesis_latex(self.workspace_dir)
            resolved = compile_symbolic_references(source, self.workspace_dir, write_compiled=False).get("compiled_text") or ""
        except Exception as exc:  # noqa: BLE001 - a thesis that cannot be rendered is paused without an export
            self.logger.log_event("THESIS_EXPORT_FAILED", error=str(exc)[:300])
            return None
        tex = folder / EXPORTED_TEX
        tex.write_text(_sanitize_unresolved_latex_tags(resolved), encoding="utf-8")
        with zipfile.ZipFile(folder / EXPORT_ZIP, "w", zipfile.ZIP_DEFLATED) as z:
            z.write(tex, EXPORTED_TEX)
            z.writestr("README.txt", EXPORT_README)
            ws = self.workspace_dir
            if (ws / "references.bib").is_file():
                z.write(ws / "references.bib", "references.bib")
            for path in sorted(ws.iterdir()):
                if path.is_file() and path.suffix.lower() in _TEMPLATE_FILES and path.name != "thesis.pdf":
                    z.write(path, path.name)
            for path in sorted((ws / "figures").glob("*")) if (ws / "figures").is_dir() else []:
                z.write(path, f"figures/{path.name}")
        return tex

    def _pause_details(self, exported: Path | None) -> str:
        summary = self._thesis_gate_summary() if (self.workspace_dir / THESIS_FILE).is_file() else ""
        return (texts.PAUSE_DETAILS if exported else texts.PAUSE_NO_EXPORT) + (f"\n\n{summary}" if summary else "")

    def _read_author_tex(self, dropped: Path, exported: Path) -> tuple[dict[str, str], list[str]]:
        """(changed sections, notes) of the author's file; their bibliography replaces the run's when it differs."""
        try:
            tex, bib = read_import(dropped)
        except (OSError, ValueError, zipfile.BadZipFile) as exc:
            self.logger.log_event("AUTHOR_IMPORT_UNREADABLE", file=dropped.name, error=str(exc)[:300])
            return {}, [texts.author_import_unreadable(dropped.name, str(exc))]
        bib_path = self.workspace_dir / "references.bib"
        if bib and (not bib_path.is_file() or bib.strip() != bib_path.read_text(encoding="utf-8", errors="replace").strip()):
            bib_path.write_text(bib, encoding="utf-8")
            self.logger.log_event("AUTHOR_BIB_TAKEN", file=dropped.name)
        return changed_parts(exported.read_text(encoding="utf-8", errors="replace"), tex)

    def _take_author_feedback(self, state: _RunState, edits: dict[str, str], notes: list[str]) -> bool:
        """The author's edits as writer tasks on their sections; the notes sorted into sections and modules."""
        thesis = self.workspace_dir / THESIS_FILE
        chapters = set(chapter_sections(thesis.read_text(encoding="utf-8", errors="replace"))) if thesis.is_file() else set()
        h = self._project_h()
        modules = {v for v, vertex in (h.vertices.items() if h else []) if vertex.kind in ("code", "entry")}
        findings = [
            {"type": "edit_section", "where": f"{THESIS_FILE}#ch{part.split('.')[0]}", "problem": texts.author_edited_part(part),
             "fix": texts.author_edit_fix(diff), "blocking": True, **({"sections": [part.split(".")[1]]} if "." in part else {})}
            for part, diff in sorted(edits.items()) if int(part.split(".")[0]) in chapters
        ]
        if notes:
            findings += self._triage_author_notes(notes, edits, chapters, modules)
        if not findings:
            return False
        round_no = getattr(self, "_author_rounds", 0) + 1
        self._author_rounds = round_no
        self._send_back(state, findings, round_no, by_author=True)
        if h is not None:
            save(h, self.hypergraph_path)
        return True

    def _triage_author_notes(self, notes: list[str], edits: dict[str, str], chapters: set[int], modules: set[str]) -> list[dict[str, Any]]:
        h = self._project_h()
        payload = {
            "author_notes": notes,
            "author_edited_sections": sorted(edits),
            "chapters": {n: t for n, t in self._planned_chapter_titles().items() if n in chapters},
            "sections": {
                f"{c.rpartition('#ch')[2]}.{k}": h.vertices[s].description
                for c in sorted(h.vertices) if h.vertices[c].kind == "chapter" for k, s in enumerate(h.sections_of(c), 1)
            } if h else {},
            "modules": sorted(modules),
        }
        answer = self._call_agent(self.agents_dir / "verification" / "author_feedback_triage.md", payload, model_tier="LRM", provider=self.provider)
        found = review_findings(answer.get("output") if answer.get("status") == "ok" else None, chapters, modules)[1]
        if not found:
            # A note nobody could place still reaches the work: the whole thesis's writer revision of chapter 1 would
            # be a guess, so it goes to the final review instead, which reads the whole.
            self._author_notes = getattr(self, "_author_notes", []) + notes
            self.logger.log_event("AUTHOR_NOTES_UNPLACED", notes=notes)
        return [{**f, "blocking": True} for f in found]
