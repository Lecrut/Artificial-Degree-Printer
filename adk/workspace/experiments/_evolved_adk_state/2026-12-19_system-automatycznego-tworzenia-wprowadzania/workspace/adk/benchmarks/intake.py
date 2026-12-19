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
from pathlib import Path, PurePosixPath
from typing import Any

from pypdf import PdfReader
from pypdf.errors import PyPdfError

from adk.core.workspace_files import is_test_file

PROJECT_DIR = "project"
REPORT_FILE = "report.json"
SKIP_DIRS = {".git", ".hg", ".svn", ".venv", "venv", "env", "node_modules", "__pycache__", ".idea", ".vscode", ".mypy_cache",
             ".pytest_cache", ".ruff_cache", ".ipynb_checkpoints", "dist", "build", ".tox", "site-packages"}
CODE = {".py"}
DATA = {".csv", ".tsv", ".json", ".jsonl", ".yaml", ".yml", ".xml", ".arff"}
NOTES = {".md", ".tex", ".txt", ".rst", ".bib"}
DOCUMENTS = {".pdf", ".docx", ".odt", ".pptx", ".ipynb"}  # notes too, read as text by `note_text`
MANIFEST = re.compile(r"^(requirements.*\.txt|pyproject\.toml|setup\.cfg|environment\.ya?ml)$", re.IGNORECASE)
UNREADABLE = {".doc"}  # material the harness cannot read as text (the old binary Word format)
_SECRET = re.compile(r"(^\.env(\..*)?$|\.pem$|\.key$|^id_(rsa|ed25519|ecdsa)|credentials|secret|\.p12$|\.pfx$)", re.IGNORECASE)
MAX_FILE_BYTES = 2_000_000
MAX_FILES = 400
MATERIAL_CHARS = 12_000  # of the author's notes in the topic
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


def _kind(rel: str) -> str:
    suffix = Path(rel).suffix.lower()
    if MANIFEST.match(Path(rel).name):
        return "config"
    if suffix in CODE:
        return "tests" if is_test_file(Path(rel).name) or "tests" in Path(rel).parts else "code"
    if suffix in DATA:
        return "data"
    if suffix in NOTES | DOCUMENTS:
        return "notes"
    return "unreadable" if suffix in UNREADABLE else "other"


def project_files(project: Path) -> tuple[dict[str, list[str]], list[dict[str, str]]]:
    """({kind: [relative paths]}, [{path, why}] skipped), tool folders and secrets left out."""
    kinds: dict[str, list[str]] = {k: [] for k in ("code", "tests", "config", "data", "notes", "unreadable", "other")}
    skipped: list[dict[str, str]] = []
    for path in sorted(project.rglob("*")):
        rel = path.relative_to(project).as_posix()
        if any(part in SKIP_DIRS for part in path.relative_to(project).parts[:-1]) or not path.is_file():
            continue
        if _SECRET.search(path.name):
            skipped.append({"path": rel, "why": "secret"})
        elif path.stat().st_size > MAX_FILE_BYTES:
            skipped.append({"path": rel, "why": "too_large"})
        elif sum(len(v) for v in kinds.values()) >= MAX_FILES:
            skipped.append({"path": rel, "why": "too_many"})
        else:
            kinds[_kind(rel)].append(rel)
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


def audit(project: Path) -> dict[str, Any]:
    """What the run gets and what it lacks (written to `report.json` beside the project)."""
    kinds, skipped = project_files(project)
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


def workspace_files(project: Path) -> dict[str, str]:
    """The code, tests, manifests and data the run starts its workspace with (text files; the audit has left out the rest)."""
    kinds, _ = project_files(project)
    return {rel: (project / rel).read_text(encoding="utf-8", errors="replace") for rel in kinds["code"] + kinds["tests"] + kinds["config"] + kinds["data"]}


def author_material(project: Path, report: dict[str, Any]) -> str:
    """The author's project as the topic tells it: what is there, what is missing, and their notes (capped)."""
    files = report.get("files") or {}
    lines = [
        "\n\nMateriał autora (jego projekt jest w przestrzeni roboczej; plan buduje na nim, nie pisze go od nowa):",
        f"- kod: {', '.join(files.get('code') or []) or 'brak'}",
        f"- testy: {', '.join(files.get('tests') or []) or 'brak'}",
        f"- dane: {', '.join(files.get('data') or []) or 'brak'}",
    ]
    if report.get("entrypoints"):
        lines.append(f"- punkty wejścia: {', '.join(report['entrypoints'])}")
    missing = sorted(set(report.get("missing_imports") or []) | set(report.get("missing_declared") or []))
    if missing:
        lines.append(f"- paczki, których nie ma w środowisku (nie używaj ich, zastąp zainstalowanymi): {', '.join(missing)}")
    if report.get("syntax_errors"):
        lines.append("- pliki, które się nie parsują: " + ", ".join(f"{e['file']}:{e['line']}" for e in report["syntax_errors"]))
    budget = MATERIAL_CHARS
    for rel in files.get("notes") or []:
        if budget <= 0:
            break
        text = note_text(project / rel).strip()[:budget]
        lines.append(f"\n--- notatka autora: {rel} ---\n{text}")
        budget -= len(text)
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
