"""„Eksportuj i wstrzymaj” (§LXIII): the author pauses the run between two tasks, takes the thesis as LaTeX, and gives
it back edited, with notes, or goes on without them.

The viewer writes `state/pause_request.json`. Between two tasks (and before each pass of the final gate) the harness
renders the thesis as it stands to `state/export/praca.zip` (`thesis.tex` with the values in place and the section
marks, the bibliography, the figures, the template's class) and waits for the author's answer like any question of
the run (`ask_human`, kind `pause`): the process stays alive, so a thesis of the author's own pauses too. A file the
author drops in the viewer lands in `state/author_import/`; the viewer reads it into changes of the text word by word,
sent with the comments (`run/author_changes.py`), and every changed section becomes a writer task that must carry
them into thesis.md (the source; the TeX is rendered from it). From the file the harness takes the bibliography and
notes on what changed outside the sections. The notes are sorted by `author_feedback_triage`
into sections to revise and modules to redesign, and take the routes of the final review (`_send_back`).

Comments (the viewer's comment mode, 11.12) are notes the author pinned to a passage: their section and passage are
set by the harness, never guessed; the triage only says whether one is about the text or the method. A comment the
triage does not place goes to the writer of its section, so none is lost."""

from __future__ import annotations

import re
import shutil
import zipfile
from pathlib import Path
from typing import Any

from adk.core.human import ask_human
from adk.core.workspace_files import read_json_or
from adk.hypergraph import save
from adk.orchestration import agent_texts as texts
from adk.orchestration.common import THESIS_FILE, _RunState
from adk.orchestration.run.author_changes import read_changes
from adk.orchestration.run.author_import import changed_parts, read_import
from adk.orchestration.run.author_requests import heading_rename, section_renames, source_passage
from adk.tools.building.thesis_layout import SECTION_MARK
from adk.orchestration.verification.thesis_checks import chapter_sections
from adk.orchestration.verification.thesis_review import _SECTION_TYPES, review_findings

PAUSE_FILE = "pause_request.json"
EXPORT_DIR = "export"
EXPORT_ZIP = "praca.zip"
EXPORTED_TEX = "thesis.tex"  # the TeX the author was given, kept to read their edits against
IMPORT_DIR = "author_import"
# The folder of `main.py --author-feedback` (the viewer's „Wznów z poprawkami” on a finished or stopped run).
FEEDBACK_NOTES = "notes.json"
FEEDBACK_EXPORTED = "exported.tex"  # the LaTeX of the run the author downloaded and edited
FEEDBACK_COMMENTS = "comments.json"  # the author's comments on passages (`section`, `passage`, `comment`)
PAUSE_COMMENTS = "author_comments.json"  # the same comments given on the pause card, in the state folder
MAX_COMMENTS = 200
PASSAGE_CHARS = 1500
_SECTION = re.compile(r"\d+(?:\.\d+)?")  # `3.2`, or `3` for the opening of chapter 3
_TEMPLATE_FILES = (".cls", ".sty", ".bst", ".png", ".jpg", ".pdf")  # the template's assets copied beside thesis.tex
# How to compile the zip; the same text as `viewer/server/utils/thesisExport.ts` (EXPORT_README).
EXPORT_README = """Praca w LaTeX-u - jak ją skompilować

Overleaf: New Project -> Upload Project -> ten plik zip.
Potem Menu -> Compiler: XeLaTeX -> Recompile (pdfLaTeX też działa, XeLaTeX lepiej składa polskie znaki).

Lokalnie: xelatex thesis, bibtex thesis, xelatex thesis, xelatex thesis (albo: tectonic thesis.tex).

Komentarzy "%% adk:N.k" nie usuwaj: po nich harness rozpoznaje podrozdziały, gdy wgrasz poprawiony plik z powrotem.
"""


def read_comments(path: Path) -> list[dict[str, str]]:
    """The author's comments on passages of the thesis, numbered `C1`, `C2`, ... in their order: a section (`3.2`, or
    `3`) and a comment each, the passage they selected if any; anything else is dropped."""
    found: list[dict[str, str]] = []
    raw = read_json_or(path, [])
    for item in raw if isinstance(raw, list) else []:
        if not isinstance(item, dict) or isinstance(item.get("replacement"), str):
            continue  # a change of the text (`author_changes.read_changes`)
        section, comment = str(item.get("section") or "").strip(), str(item.get("comment") or "").strip()
        if _SECTION.fullmatch(section) and comment:
            passage = " ".join(str(item.get("passage") or "").split())[:PASSAGE_CHARS]
            found.append({"id": f"C{len(found) + 1}", "section": section, "passage": passage, "comment": comment})
    return found[:MAX_COMMENTS]


def comment_findings(
    raw: list[Any], comments: list[dict[str, str]], chapters: set[int], modules: set[str],
) -> tuple[list[dict[str, Any]], list[str]]:
    """(findings, comments that fit no chapter written so far). Each comment keeps its place: a finding on the text is
    on its chapter and section, with the author's words and passage; on the method, on the module the triage named.
    A comment the triage did not place becomes an `edit_section` on its own section."""
    by_id = {c["id"]: c for c in comments}
    found: list[dict[str, Any]] = []
    placed: set[str] = set()

    def pinned(finding: dict[str, Any], c: dict[str, str]) -> dict[str, Any]:
        out = {**finding, "problem": texts.author_comment(c["section"], c["passage"], c["comment"]), "passage": c["passage"]}
        if finding["type"] in _SECTION_TYPES and "." in c["section"]:
            out["sections"] = [c["section"].split(".")[1]]
        return out

    for item in raw:
        c = by_id.get(str(item.get("comment") or "")) if isinstance(item, dict) else None
        if c is None:
            continue
        kind = str(item.get("type") or "")
        if kind == "rename_section":
            placed.add(c["id"])  # the harness renames it (`author_requests`); a further request is a finding of its own
            continue
        where = f"{THESIS_FILE}#ch{c['section'].split('.')[0]}" if kind in _SECTION_TYPES else str(item.get("where") or "")
        for usable in review_findings({"findings": [{**item, "where": where}]}, chapters, modules)[1]:
            found.append(pinned(usable, c))
            placed.add(c["id"])
    unplaced: list[str] = []
    for c in comments:
        if c["id"] in placed:
            continue
        if int(c["section"].split(".")[0]) in chapters:
            where = f"{THESIS_FILE}#ch{c['section'].split('.')[0]}"
            found.append(pinned({"type": "edit_section", "where": where, "fix": texts.AUTHOR_COMMENT_FIX}, c))
        else:
            unplaced.append(texts.author_comment(c["section"], c["passage"], c["comment"]))
    return found, unplaced


ROLE_CHARS = 200


def module_roles(h: Any, figures: list[str]) -> dict[str, str]:
    """What each code module of H does, for the triage: the figures module names the figures it draws, the entry the
    outputs it writes. 01 of 13.12: "the figures look strange, horizontal lines" went to the writer of chapter 4, who
    cannot change a figure; the triage had the bare module names only."""
    if h is None:
        return {}
    plots, entry = h.plots(), h.entry()
    outputs = sorted(m for e in h.edges.values() if e.type == "R" for m, role in e.members.items() if role == "O")
    roles: dict[str, str] = {}
    for v, vertex in sorted(h.vertices.items()):
        if vertex.kind not in ("code", "entry"):
            continue
        what = " ".join(vertex.description.split())[:ROLE_CHARS]
        if v == plots:
            what = texts.draws_figures(figures) + " " + what
        elif v == entry:
            what = texts.runs_experiment(outputs) + " " + what
        roles[v] = what.strip()
    return roles


def on_drawing_module(findings: list[dict[str, Any]], drawn: dict[str, str]) -> list[dict[str, Any]]:
    """A finding the triage placed on a figure goes to the module that draws it, naming the figure."""
    return [
        {**f, "where": drawn[f["where"]], "problem": texts.on_figure(f["where"], str(f.get("problem") or ""))} if f.get("where") in drawn else f
        for f in findings
    ]


def _parts(changes: list[dict[str, str]]) -> list[str]:
    """The sections (`3.2`) and chapter openings (`3`) the author changed, in order."""
    return sorted({c["section"] for c in changes}, key=lambda p: [int(n) for n in p.split(".")])


def clear_pause(state_dir: Path) -> None:
    """A new run starts without a pause asked for or a file dropped in the run before."""
    (state_dir / PAUSE_FILE).unlink(missing_ok=True)
    (state_dir / PAUSE_COMMENTS).unlink(missing_ok=True)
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
        comments = read_comments(self.state_dir / PAUSE_COMMENTS)
        changes = read_changes(self.state_dir / PAUSE_COMMENTS)
        (self.state_dir / PAUSE_COMMENTS).unlink(missing_ok=True)
        if choice == texts.PAUSE_CONTINUE:
            shutil.rmtree(self.state_dir / IMPORT_DIR, ignore_errors=True)
            self.logger.log_event("RUN_RESUMED", notes=[], changed_sections=[])
            return False
        notes = [] if choice == texts.PAUSE_SEND else [choice]
        if dropped and exported:
            notes += self._read_author_tex(dropped[-1], exported)
        shutil.rmtree(self.state_dir / IMPORT_DIR, ignore_errors=True)
        sent_back = self._take_author_feedback(state, changes, notes, comments)
        self.logger.log_event("RUN_RESUMED", notes=notes, changed_sections=_parts(changes), comments=comments, changes=changes)
        return sent_back

    def _take_feedback_folder(self, state: _RunState, folder: Path) -> bool:
        """The author's edits and notes on a run that had ended, taken in as it resumes: the same comparison and routes
        as a pause. A LaTeX of an older run without the section marks is one note with the whole change."""
        notes = [str(n).strip() for n in read_json_or(folder / FEEDBACK_NOTES, []) if str(n).strip()]
        dropped = sorted(folder.glob("import.*"))
        exported = folder / FEEDBACK_EXPORTED
        if dropped and exported.is_file() and SECTION_MARK in exported.read_text(encoding="utf-8", errors="replace"):
            notes += self._read_author_tex(dropped[-1], exported)
        elif dropped and exported.is_file():
            try:
                tex = read_import(dropped[-1])[0]
            except (OSError, ValueError, zipfile.BadZipFile) as exc:
                notes.append(texts.author_import_unreadable(dropped[-1].name, str(exc)))
            else:
                notes.append(texts.author_unmarked_change(exported.read_text(encoding="utf-8", errors="replace"), tex))
        comments = read_comments(folder / FEEDBACK_COMMENTS)
        changes = read_changes(folder / FEEDBACK_COMMENTS)
        sent = self._take_author_feedback(state, changes, notes, comments)
        self.logger.log_event("AUTHOR_FEEDBACK_TAKEN", notes=notes, changed_sections=_parts(changes), comments=comments, changes=changes, sent_back=sent)
        print(f"  [POPRAWKI AUTORA] {len(changes)} zmian tekstu, {len(notes)} uwag, {len(comments)} komentarzy", flush=True)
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

    def _read_author_tex(self, dropped: Path, exported: Path) -> list[str]:
        """The notes of the author's file (what changed outside the sections); their bibliography replaces the run's
        when it differs. The changes of the sections' text come as the viewer read them, word by word (`changes`)."""
        try:
            tex, bib = read_import(dropped)
        except (OSError, ValueError, zipfile.BadZipFile) as exc:
            self.logger.log_event("AUTHOR_IMPORT_UNREADABLE", file=dropped.name, error=str(exc)[:300])
            return [texts.author_import_unreadable(dropped.name, str(exc))]
        bib_path = self.workspace_dir / "references.bib"
        if bib and (not bib_path.is_file() or bib.strip() != bib_path.read_text(encoding="utf-8", errors="replace").strip()):
            bib_path.write_text(bib, encoding="utf-8")
            self.logger.log_event("AUTHOR_BIB_TAKEN", file=dropped.name)
        return changed_parts(exported.read_text(encoding="utf-8", errors="replace"), tex)[1]

    def _take_author_feedback(
        self, state: _RunState, changes: list[dict[str, str]], notes: list[str], comments: list[dict[str, str]] | None = None,
    ) -> bool:
        """The author's changes of the text as writer tasks on their sections (taken, never judged: `author_changes`);
        the notes and comments sorted into sections and modules."""
        thesis = self.workspace_dir / THESIS_FILE
        text = thesis.read_text(encoding="utf-8", errors="replace") if thesis.is_file() else ""
        chapters = set(chapter_sections(text))
        # A change of a heading alone renames the part: the plan's change, which no writer may make (`author_requests`).
        renames = [(c["section"], title) for c in changes if (title := heading_rename(c, text))]
        changes = [c for c in changes if not heading_rename(c, text)]
        renamed = sum(self._rename_part(part, title) for part, title in renames)
        text = thesis.read_text(encoding="utf-8", errors="replace") if thesis.is_file() else ""
        # The viewer gives the rendered passage; the writer's `find` needs it as thesis.md has it (`source_passage`).
        changes = [{**c, "passage": source_passage(text, c["section"], c["passage"], widen=False)} for c in changes]
        comments = [{**c, "passage": source_passage(text, c["section"], c["passage"])} if c.get("passage") else c for c in comments or []]
        h = self._project_h()
        modules = {v for v, vertex in (h.vertices.items() if h else []) if vertex.kind in ("code", "entry")}
        findings = [
            {"type": "edit_section", "where": f"{THESIS_FILE}#ch{part.split('.')[0]}", "problem": texts.author_changed_part(part),
             "fix": texts.author_changes_fix(of_part), "blocking": True, "author_changes": of_part,
             **({"sections": [part.split(".")[1]]} if "." in part else {})}
            for part in _parts(changes) if int(part.split(".")[0]) in chapters
            for of_part in [[c for c in changes if c["section"] == part]]
        ]
        if notes or comments:
            placed, by_triage = self._triage_author_notes(notes, _parts(changes), chapters, modules, comments or [])
            findings += placed
            renamed += by_triage
        if not findings:
            return renamed > 0
        # Before the tasks are made: `last_writer` still names who wrote each place the author asked to change.
        self._learn_from_author(state, findings)
        round_no = getattr(self, "_author_rounds", 0) + 1
        self._author_rounds = round_no
        self._send_back(state, findings, round_no, by_author=True)
        if h is not None:
            save(h, self.hypergraph_path)
        return True

    def _triage_author_notes(
        self, notes: list[str], edited: list[str], chapters: set[int], modules: set[str], comments: list[dict[str, str]],
    ) -> tuple[list[dict[str, Any]], int]:
        """(the findings the notes and comments give, how many parts the author asked to rename and the harness did)."""
        h = self._project_h()
        drawn = h.figures() if h is not None else {}  # figure → the module that draws it (§LXX)
        payload = {
            "author_notes": notes,
            **({"author_comments": comments} if comments else {}),
            "author_edited_sections": edited,
            "chapters": {n: t for n, t in self._planned_chapter_titles().items() if n in chapters},
            "sections": {
                f"{c.rpartition('#ch')[2]}.{k}": h.vertices[s].description
                for c in sorted(h.vertices) if h.vertices[c].kind == "chapter" for k, s in enumerate(h.sections_of(c), 1)
            } if h else {},
            "modules": {m: role for m, role in module_roles(h, sorted(drawn)).items() if m in modules},
            **({"figures": drawn} if drawn else {}),
        }
        answer = self._call_agent(self.agents_dir / "verification" / "author_feedback_triage.md", payload, model_tier="LRM", provider=self.provider)
        output = answer.get("output") if answer.get("status") == "ok" and isinstance(answer.get("output"), dict) else {}
        raw = output.get("findings") if isinstance(output.get("findings"), list) else []
        renamed = sum(self._rename_part(part, title) for part, title in section_renames(raw, comments))
        guidance = self._keep_author_guidance(output.get("guidance") if isinstance(output.get("guidance"), list) else [])
        ids = {c["id"] for c in comments}
        on_notes = [f for f in raw if not (isinstance(f, dict) and str(f.get("comment") or "") in ids)]
        found = review_findings({"findings": on_notes}, chapters, modules | set(drawn))[1] if notes else []
        on_comments, unplaced = comment_findings(raw, comments, chapters, modules | set(drawn))
        found, on_comments = on_drawing_module(found, drawn), on_drawing_module(on_comments, drawn)
        if unplaced:
            self._author_notes = getattr(self, "_author_notes", []) + unplaced
            self.logger.log_event("AUTHOR_NOTES_UNPLACED", notes=unplaced)
        if notes and not found and not renamed and not guidance:
            # A note nobody could place still reaches the work: the whole thesis's writer revision of chapter 1 would
            # be a guess, so it goes to the final review instead, which reads the whole.
            self._author_notes = getattr(self, "_author_notes", []) + notes
            self.logger.log_event("AUTHOR_NOTES_UNPLACED", notes=notes)
        return [{**f, "blocking": True} for f in [*found, *on_comments]], renamed
