"""The author's own project for an own thesis (§LXIV): dropped in the viewer (a zip or files) or cloned from a public
GitHub repository, audited here before the run, then handed to it.

The audit is a report, never an install (the author's decision of 9.12): which files are code, tests, data or notes,
what the code imports, which of it is not installed (`importlib.util.find_spec`) or declared in `requirements.txt` /
`pyproject.toml` and missing (`importlib.metadata`), which files do not parse. Secrets (`.env`, keys) and tool folders
(`.git`, `.venv`, `node_modules`) are never taken. The run gets the code and the data as its workspace (a brownfield
project: the plan builds on it, `planning/existing_code`), and the notes and the audit as the author's material in the
topic every agent reads."""

from __future__ import annotations

import ast
import importlib.metadata
import importlib.util
import json
import re
import sys
import tomllib
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Iterable
from pathlib import Path, PurePosixPath
from typing import Any

from pypdf import PdfReader
from pypdf.errors import PyPdfError

from adk.core.workspace_files import (
    AUTHOR_BIB_FILE, AUTHOR_THESIS_FILE, EARLIER_RUN, LARGE_FILE_BYTES, PROJECT, RESULTS, THESIS_FILE, file_shape, is_test_file, mark_of,
)
from adk.tools.building.author_thesis import author_thesis, thesis_candidates
from adk.benchmarks.intake_folders import folder_report
from adk.orchestration.agent_texts import author_marks, author_results

PROJECT_DIR = "project"
REPORT_FILE = "report.json"
SKIP_DIRS = {".git", ".hg", ".svn", ".venv", "venv", "env", "node_modules", "__pycache__", ".idea", ".vscode", ".mypy_cache",
             ".pytest_cache", ".ruff_cache", ".ipynb_checkpoints", "dist", "build", ".tox", "site-packages"}
CODE = {".py"}
DATA = {".csv", ".tsv", ".json", ".jsonl", ".yaml", ".yml", ".xml", ".arff"}
LOGS = {".log", ".txt"}  # in a folder marked as results: measurements, not notes
BINARY_DATA = {".npy", ".npz", ".pkl", ".pickle", ".parquet"}  # there too: copied for the code, no agent reads them
NOTES = {".md", ".tex", ".txt", ".rst", ".bib"}
HARNESS_FILES = {THESIS_FILE, "references.bib"}  # written by the harness in the workspace root
DOCUMENTS = {".pdf", ".docx", ".odt", ".pptx", ".ipynb"}  # notes too, read as text by `note_text`
MANIFEST = re.compile(r"^(requirements.*\.txt|pyproject\.toml|setup\.cfg|environment\.ya?ml)$", re.IGNORECASE)
UNREADABLE = {".doc"}  # material the harness cannot read as text (the old binary Word format)
_SECRET = re.compile(r"(^\.env(\..*)?$|\.pem$|\.key$|^id_(rsa|ed25519|ecdsa)|credentials|secret|\.p12$|\.pfx$)", re.IGNORECASE)
MAX_FILE_BYTES = LARGE_FILE_BYTES  # read as text into the workspace
MAX_DATA_FILE_BYTES = 1_000_000_000  # a data file up to this size is taken: above MAX_FILE_BYTES copied whole (`large_data_files`)
MAX_FILES = 400  # of code, tests and manifests together: the project itself
MAX_DATA_FILES = 100  # of data (a cache folder of thousands of JSON files must not take the room of the code)
MAX_NOTES = 100
MAX_RESULT_FILES = 100  # data that is the author's own measurements has a room of its own
MAX_MARKED_RESULTS = 2000  # in the folders the author marked as results: a table built from a part of them would be wrong
_GROUP = {"code": "code", "tests": "code", "config": "code", "data": "data", "notes": "notes"}  # kinds counted; the rest only listed
_LIMIT = {"code": MAX_FILES, "data": MAX_DATA_FILES, "notes": MAX_NOTES, "results": MAX_RESULT_FILES, "marked": MAX_MARKED_RESULTS}
_RESULT = re.compile(r"result|benchmark|metric|wynik|ablation|scor|eval|summary", re.IGNORECASE)  # in a data file's path
RESULT_LINES = 12  # the results the topic describes (path and shape); the files are all in the workspace
MATERIAL_CHARS = 12_000  # of the author's notes in the topic
TREE_DEPTH = 3  # folder levels the structure shows (fewer when they do not fit `TREE_LINES`)
TREE_LINES = 60
ABOUT_CHARS = 160  # of a folder's description in the structure
_README = re.compile(r"^readme(\.\w+)?$", re.IGNORECASE)
_TREE_KINDS = {"code": "kod", "tests": "testy", "data": "dane", "notes": "notatki", "other": "inne"}
_REQUIREMENT = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")


def extract_zip(archive: Path, target: Path) -> list[str]:
    """The archive's files under `target`, none outside it (a `../` or absolute name is skipped); a single top folder
    (`repo-main/…`, as GitHub zips it) is dropped. Returns the names skipped."""
    skipped: list[str] = []
    with zipfile.ZipFile(archive) as z:
        names = [n for n in z.namelist() if not n.endswith("/")]
        tops = {PurePosixPath(n).parts[0] for n in names if PurePosixPath(n).parts}
        strip = len(tops) == 1 and all(len(PurePosixPath(n).parts) > 1 for n in names)
        for name in names:
            parts = PurePosixPath(name.replace("\\", "/")).parts[1 if strip else 0:]
            if not parts or any(p in ("..", "") for p in parts) or PurePosixPath(name).is_absolute() or ":" in parts[0]:
                skipped.append(name)
                continue
            dest = target.joinpath(*parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(z.read(name))
    return skipped


def _kind(rel: str, mark: str = PROJECT) -> str:
    suffix = Path(rel).suffix.lower()
    if mark == RESULTS and suffix in LOGS | BINARY_DATA:
        return "data"
    if MANIFEST.match(Path(rel).name):
        return "config"
    if suffix in CODE:
        return "tests" if is_test_file(Path(rel).name) or "tests" in Path(rel).parts else "code"
    if suffix in DATA:
        return "data"
    if suffix in NOTES | DOCUMENTS:
        return "notes"
    return "unreadable" if suffix in UNREADABLE else "other"


def is_excluded(rel: str, excluded: Iterable[str]) -> bool:
    """Whether `rel` is a folder the author left out, or inside one (`exclude` of `experiment.json`)."""
    return any(rel == e or rel.startswith(e.rstrip("/") + "/") for e in excluded)


def project_files(project: Path, excluded: Iterable[str] = (), marks: dict[str, str] | None = None) -> tuple[dict[str, list[str]], list[dict[str, str]]]:
    """({kind: [relative paths]}, [{path, why}] skipped), tool folders, secrets and the folders the author left out missing.
    `marks`: what the author said the folders are (`workspace_files.mark_of`)."""
    marks = marks or {}
    kinds: dict[str, list[str]] = {k: [] for k in ("code", "tests", "config", "data", "notes", "unreadable", "other")}
    skipped: list[dict[str, str]] = []
    taken = dict.fromkeys(_LIMIT, 0)
    # From the root down: a limit drops the deepest files, not the project's top (21.12: in the alphabet `.agents/` and
    # `adk/` used up the code and the notes, and the root README, `main.py` and `viewer/` were never read).
    # Earlier runs come last: they are the first to go when there is too much.
    found = [(path, path.relative_to(project).as_posix()) for path in project.rglob("*")]
    for path, rel in sorted(found, key=lambda f: (mark_of(f[1], marks) == EARLIER_RUN, f[1].count("/"), f[1])):
        mark = mark_of(rel, marks)
        if any(part in SKIP_DIRS for part in path.relative_to(project).parts[:-1]) or not path.is_file() or is_excluded(rel, excluded):
            continue
        kind = _kind(rel, mark)
        group = "marked" if kind == "data" and mark == RESULTS else "results" if kind == "data" and _RESULT.search(rel) else _GROUP.get(kind)
        if _SECRET.search(path.name):
            skipped.append({"path": rel, "why": "secret"})
        elif path.stat().st_size > (MAX_DATA_FILE_BYTES if kind == "data" else MAX_FILE_BYTES):
            skipped.append({"path": rel, "why": "too_large"})
        elif group and taken[group] >= _LIMIT[group]:
            skipped.append({"path": rel, "why": "too_many"})
        else:
            kinds[kind].append(rel)
            if group:
                taken[group] += 1
    return kinds, skipped


def _imports(source: str) -> set[str]:
    found: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            found.add(node.module.split(".")[0])
    return found


def _declared(project: Path) -> list[str]:
    """Distribution names the project declares (`requirements*.txt`, `pyproject.toml`)."""
    names: list[str] = []
    for req in sorted(project.glob("requirements*.txt")):
        for line in req.read_text(encoding="utf-8", errors="replace").splitlines():
            if (m := _REQUIREMENT.match(line)) and not line.lstrip().startswith(("#", "-")):
                names.append(m.group(1))
    pyproject = project / "pyproject.toml"
    if pyproject.is_file():
        try:
            data = tomllib.loads(pyproject.read_text(encoding="utf-8", errors="replace"))
        except tomllib.TOMLDecodeError:
            data = {}
        for dep in (data.get("project") or {}).get("dependencies") or []:
            if m := _REQUIREMENT.match(str(dep)):
                names.append(m.group(1))
    return sorted(set(names), key=str.lower)


def _installed(distribution: str) -> bool:
    try:
        importlib.metadata.distribution(distribution)
    except importlib.metadata.PackageNotFoundError:
        return False
    return True


def result_files(data: list[str], marks: dict[str, str]) -> list[str]:
    """The data that is measurements: what the author marked as results, or, when nothing is, what its path says."""
    return [rel for rel in data if mark_of(rel, marks) == RESULTS] or [rel for rel in data if _RESULT.search(rel)]


def audit(project: Path, excluded: Iterable[str] = (), thesis: str | None = None, marks: dict[str, str] | None = None) -> dict[str, Any]:
    """What the run gets and what it lacks (written to `report.json` beside the project), without the folders the author
    left out; `folders` are the ones that look like noise, with the choice made; `theses` the LaTeX theses found, for
    the author to say which one is theirs (`thesis`, the one chosen, or None)."""
    excluded, marks = sorted(set(excluded)), marks or {}
    kinds, skipped = project_files(project, excluded, marks)
    local = {Path(rel).stem for rel in kinds["code"] + kinds["tests"]} | {Path(rel).parts[0] for rel in kinds["code"] + kinds["tests"]}
    imports: set[str] = set()
    syntax_errors: list[dict[str, Any]] = []
    entrypoints: list[str] = []
    for rel in kinds["code"] + kinds["tests"]:
        source = (project / rel).read_text(encoding="utf-8", errors="replace")
        try:
            imports |= _imports(source)
        except SyntaxError as exc:
            syntax_errors.append({"file": rel, "line": exc.lineno, "message": exc.msg})
            continue
        if rel in kinds["code"] and re.search(r"""if\s+__name__\s*==\s*["']__main__["']""", source):
            entrypoints.append(rel)
    external = sorted(m for m in imports if m not in local and m not in sys.stdlib_module_names and m != "__future__")
    declared = _declared(project)
    report = {
        "files": kinds,
        "skipped": skipped,
        "imports": external,
        "missing_imports": [m for m in external if importlib.util.find_spec(m) is None],
        "declared": declared,
        "missing_declared": [d for d in declared if not _installed(d)],
        "syntax_errors": syntax_errors,
        "entrypoints": entrypoints,
        "results": [{"file": rel, "shape": file_shape(project / rel)} for rel in result_files(kinds["data"], marks)],
        "marks": marks,
        "folders": folder_report(project, SKIP_DIRS, set(excluded)),
        "exclude": excluded,
        "theses": thesis_candidates(project, kinds["notes"]),
        "thesis": {k: v for k, v in (author_thesis(project, kinds["notes"], thesis) or {}).items() if k != "markdown"} or None,
    }
    (project.parent / REPORT_FILE).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


_XML_TEXT = {".docx": ["word/document.xml"], ".odt": ["content.xml"]}
_SLIDE = re.compile(r"^ppt/slides/slide(\d+)\.xml$")


def _paragraphs(xml: bytes) -> list[str]:
    """The text of every paragraph (`w:p`, `text:p`, `text:h`, `a:p`) of an office document's XML, in order."""
    root = ET.fromstring(xml)
    found = [el for el in root.iter() if el.tag.rpartition("}")[2] in ("p", "h")]
    return [t for el in found if (t := "".join(el.itertext()).strip())]


def note_text(path: Path) -> str:
    """A note of the author as text: plain text as it is, a PDF by its pages, a Word / OpenDocument / PowerPoint file by
    its paragraphs, a notebook by its markdown and code cells. A file that does not open as its kind says so instead of failing the run."""
    suffix = path.suffix.lower()
    try:
        if suffix == ".pdf":
            pages: list[str] = []
            for page in PdfReader(path).pages:  # a long paper is read only as far as the topic takes notes
                pages.append(page.extract_text() or "")
                if sum(map(len, pages)) >= MATERIAL_CHARS:
                    break
            return "\n\n".join(p.strip() for p in pages if p.strip())
        if suffix == ".ipynb":
            cells = json.loads(path.read_text(encoding="utf-8")).get("cells") or []
            return "\n\n".join("".join(c.get("source") or []) for c in cells if c.get("cell_type") in ("markdown", "code"))
        if suffix in _XML_TEXT or suffix == ".pptx":
            with zipfile.ZipFile(path) as z:
                slides = sorted((n for n in z.namelist() if _SLIDE.match(n)), key=lambda n: int(_SLIDE.match(n).group(1)))
                names = [n for n in _XML_TEXT.get(suffix, slides) if n in z.namelist()]
                return "\n\n".join("\n".join(_paragraphs(z.read(n))) for n in names)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError, PyPdfError) as exc:
        return f"(nie da się odczytać: {exc})"
    return path.read_text(encoding="utf-8", errors="replace")


def workspace_files(project: Path, excluded: Iterable[str] = (), thesis: str | None = None, marks: dict[str, str] | None = None) -> dict[str, str]:
    """The code, tests, manifests, data and text notes (`NOTES`) the run starts its workspace with (text files; the audit
    has left out the rest). The harness's own `thesis.md` and `references.bib` stay out: an author's file of that name
    would be written over by the thesis."""
    kinds, _ = project_files(project, excluded, marks)
    theirs = author_thesis(project, kinds["notes"], thesis)  # the thesis the author chose is the run's thesis.md, not a note (§LXXVIII)
    notes = [rel for rel in kinds["notes"] if Path(rel).suffix.lower() in NOTES and rel not in HARNESS_FILES and rel not in (theirs or {}).get("files", [])]
    data = [rel for rel in kinds["data"] if not _copied_whole(project / rel)]  # the rest: `large_data_files`
    found = {rel: (project / rel).read_text(encoding="utf-8", errors="replace") for rel in kinds["code"] + kinds["tests"] + kinds["config"] + data + notes}
    if theirs:
        found[THESIS_FILE] = found[AUTHOR_THESIS_FILE] = theirs["markdown"]
        if bib := next((rel for rel in notes if rel.lower().endswith(".bib")), None):
            found[AUTHOR_BIB_FILE] = found.pop(bib)  # joined to the verified bibliography when the plan writes references.bib
    return found


def _copied_whole(path: Path) -> bool:
    return path.stat().st_size > MAX_FILE_BYTES or path.suffix.lower() in BINARY_DATA


def large_data_files(project: Path, excluded: Iterable[str] = (), marks: dict[str, str] | None = None) -> dict[str, str]:
    """`{workspace path: source path}` of the data files too large to read as text (a table of 200 MB), or no text at all: the run copies
    them whole for the code, and agents read only their head (`workspace_files.read_sample`)."""
    kinds, _ = project_files(project, excluded, marks)
    return {rel: str(project / rel) for rel in kinds["data"] if _copied_whole(project / rel)}


def _about(folder: Path) -> str:
    """What a folder is, in its own words: the first line of its README, or of its package's docstring; "" without."""
    readme = next((p for p in sorted(folder.glob("*")) if p.is_file() and _README.match(p.name)), None)
    if readme is not None:
        for line in readme.read_text(encoding="utf-8", errors="replace").splitlines():
            if (text := line.strip().lstrip("#").strip()) and not text.startswith(("[!", "<", "![")):
                return text[:ABOUT_CHARS]
    init = folder / "__init__.py"
    if init.is_file():
        try:
            doc = ast.get_docstring(ast.parse(init.read_text(encoding="utf-8", errors="replace"))) or ""
        except (SyntaxError, ValueError):
            doc = ""
        return doc.strip().partition("\n")[0][:ABOUT_CHARS]
    return ""


def project_tree(project: Path, files: dict[str, list[str]]) -> list[str]:
    """The project's folders with how many files of each kind they hold and what they are (`_about`), as deep as fits
    `TREE_LINES`: the planner sees the project's parts (its core, its tools, the outputs of earlier runs) where flat lists
    of files showed none (21.12: hundreds of paths in a row, and the plan took a benchmark's code for the project)."""
    counts: dict[str, dict[str, int]] = {}
    for kind in _TREE_KINDS:
        for rel in files.get(kind) or []:
            parts = Path(rel).parts[:-1]
            for depth in range(1, min(len(parts), TREE_DEPTH) + 1):
                counts.setdefault("/".join(parts[:depth]), dict.fromkeys(_TREE_KINDS, 0))[kind] += 1
    depth = TREE_DEPTH
    while depth > 1 and sum(1 for f in counts if f.count("/") < depth) > TREE_LINES:
        depth -= 1
    shown = sorted((f for f in counts if f.count("/") < depth), key=lambda f: f.split("/"))
    lines = ["- struktura projektu (folder: ile plików kodu, testów, danych, notatek, innych; czym jest, z jego README albo docstringu pakietu):"]
    root = sorted(rel for kind in _TREE_KINDS for rel in files.get(kind) or [] if "/" not in rel)
    if root:
        lines.append(f"  ./ {', '.join(root)}")
    for folder in shown[:TREE_LINES]:
        held = ", ".join(f"{word} {counts[folder][kind]}" for kind, word in _TREE_KINDS.items() if counts[folder][kind])
        about = _about(project / folder)
        lines.append(f"  {'  ' * folder.count('/')}{folder.rsplit('/', 1)[-1]}/ ({held})" + (f": {about}" if about else ""))
    if len(shown) > TREE_LINES:
        lines.append(f"  … i {len(shown) - TREE_LINES} folderów więcej")
    return lines


def _note_order(rel: str) -> tuple[int, bool, str]:
    """From the root down, a folder's README before its other notes: the project says what it is before any note deep
    inside it (21.12: in the alphabet, three copies of coding guidelines used the room up and the README never came)."""
    return rel.count("/"), not _README.match(Path(rel).name), rel


def author_material(project: Path, report: dict[str, Any]) -> str:
    """The author's project as the topic tells it: what is there, what is missing, and their notes (capped)."""
    files = report.get("files") or {}
    lines = [
        "\n\nMateriał autora (jego projekt jest w przestrzeni roboczej; plan buduje na nim, nie pisze go od nowa):",
        *project_tree(project, files),
    ]
    if marks := report.get("marks"):
        lines.append(author_marks(marks))
    if thesis := report.get("thesis"):
        lines.append(f"- własna, niedokończona praca autora (w thesis.md; ma {len(thesis['chapters'])} rozdz.): kontynuuj ją i uzupełnij braki, nie pisz od nowa")
    if report.get("entrypoints"):
        lines.append(f"- punkty wejścia: {', '.join(report['entrypoints'])}")
    results = [f"{r['file']} ({r['shape']})" if r.get("shape") else r["file"] for r in report.get("results") or []]
    lines.append(author_results(results[:RESULT_LINES] + ([f"... and {len(results) - RESULT_LINES} more"] if len(results) > RESULT_LINES else [])))
    missing = sorted(set(report.get("missing_imports") or []) | set(report.get("missing_declared") or []))
    if missing:
        lines.append(f"- paczki, których nie ma w środowisku (nie używaj ich, zastąp zainstalowanymi): {', '.join(missing)}")
    if report.get("syntax_errors"):
        lines.append("- pliki, które się nie parsują: " + ", ".join(f"{e['file']}:{e['line']}" for e in report["syntax_errors"]))
    budget = MATERIAL_CHARS
    seen: set[str] = set()
    for rel in sorted(files.get("notes") or [], key=_note_order):
        if budget <= 0:
            break
        text = note_text(project / rel).strip()
        if text in seen:  # the same text under another name (AGENTS.md and a copy of it) is read once
            continue
        seen.add(text)
        lines.append(f"\n--- notatka autora: {rel} ---\n{text[:budget]}")
        budget -= len(text[:budget])
    return "\n".join(lines)


def main(argv: list[str]) -> None:
    """`python -m adk.benchmarks.intake <folder>`: extracts `<folder>/upload.zip` (when there) into `<folder>/project`,
    audits it and prints the report as JSON (the viewer's intake of an own project)."""
    folder = Path(argv[0])
    project = folder / PROJECT_DIR
    project.mkdir(parents=True, exist_ok=True)
    unsafe: list[str] = []
    if (folder / "upload.zip").is_file():
        unsafe = extract_zip(folder / "upload.zip", project)
        (folder / "upload.zip").unlink()
    report = audit(project)
    report["skipped"] += [{"path": name, "why": "unsafe_path"} for name in unsafe]
    (folder / REPORT_FILE).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
