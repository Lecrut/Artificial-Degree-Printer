"""Folders of an uploaded project that look like noise, for the author to choose from (§LXXVII).

The audit cannot know which part of a repository is the thesis's subject: 19.12, a whole repository about the harness
carried 236 MB of copies of earlier runs, and 205 of their modules came into H. So the system does not guess for the
author: it finds the folders that look like leftovers, by signs that hold for any project, says why, and lets the author
choose (the viewer's dialog; `exclude` in `experiment.json`). A folder with a sign is suggested for leaving out.

Signs: the project's own `.gitignore` names it; most of its files are byte-for-byte copies of files nearer the root of the
project; it holds a hundred data files of one kind (a cache, a log of records); it is very large. A folder is judged by
what no flagged folder inside it already explains. A folder carries
`needed_by`: the kept modules that import something only it provides, so leaving it out is a visible decision."""

from __future__ import annotations

import ast
import hashlib
from collections import defaultdict
from pathlib import Path
from typing import Any

from pathspec import GitIgnoreSpec

DUPLICATE_SHARE = 0.5  # of a folder's files that are copies of files outside it
MIN_COPIES = 5  # copies that make a folder a copy (two identical `__init__.py` are no sign)
MANY_FILES = 100  # of one kind of data in one folder (code and text are no records: a big package is no noise)
RECORD_EXTENSIONS = {".json", ".jsonl", ".csv", ".tsv", ".log", ".npy", ".npz", ".pkl", ".pickle", ".parquet", ".png", ".jpg", ".jpeg", ".xml"}
BIG_BYTES = 20_000_000
NEEDED_BY = 5  # modules named as needing a folder
_HASHED_BYTES = 2_000_000  # a bigger file is not compared


def _walk(project: Path, skip_dirs: set[str]) -> list[str]:
    return [
        p.relative_to(project).as_posix() for p in sorted(project.rglob("*"))
        if p.is_file() and not skip_dirs & set(p.relative_to(project).parts[:-1])
    ]


def _digests(project: Path, files: list[str], sizes: dict[str, int]) -> dict[str, str]:
    """Content hash of every file whose size another file shares (a file of a size of its own has no copy)."""
    by_size: dict[int, list[str]] = defaultdict(list)
    for rel in files:
        if 0 < sizes[rel] <= _HASHED_BYTES:
            by_size[sizes[rel]].append(rel)
    return {rel: hashlib.sha1((project / rel).read_bytes()).hexdigest() for group in by_size.values() if len(group) > 1 for rel in group}


def _imports(project: Path, files: list[str]) -> dict[str, set[str]]:
    found: dict[str, set[str]] = {}
    for rel in files:
        if rel.endswith(".py"):
            try:
                tree = ast.parse((project / rel).read_text(encoding="utf-8", errors="replace"))
            except (SyntaxError, ValueError):
                continue
            found[rel] = {
                (n.module or "").split(".")[0] if isinstance(n, ast.ImportFrom) and not n.level else a.name.split(".")[0]
                for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in (n.names if isinstance(n, ast.Import) else [n])
            } - {""}
    return found


def _rank(rel: str) -> tuple[int, str]:
    """The original is the file nearer the root: of two identical files the deeper one is the copy."""
    return rel.count("/"), rel


def _under(rel: str, folder: str) -> bool:
    return rel.startswith(folder + "/")


def folder_report(project: Path, skip_dirs: set[str], excluded: set[str]) -> list[dict[str, Any]]:
    """The folders with a sign of being noise, and the project's top folders, each with its size, its signs
    (`reasons`), whether it is `suggested` for leaving out, `excluded` now, and the kept modules that need it."""
    files = _walk(project, skip_dirs)
    sizes = {rel: (project / rel).stat().st_size for rel in files}
    digests = _digests(project, files, sizes)
    holders: dict[str, set[str]] = defaultdict(set)
    for rel, digest in digests.items():
        holders[digest].add(rel)
    ignore = GitIgnoreSpec.from_lines((project / ".gitignore").read_text(encoding="utf-8", errors="replace").splitlines()) \
        if (project / ".gitignore").is_file() else GitIgnoreSpec.from_lines([])
    folders = sorted({str(Path(rel).parents[i].as_posix()) for rel in files for i in range(len(Path(rel).parents) - 1)})
    members = {f: [rel for rel in files if _under(rel, f)] for f in folders}
    reasons: dict[str, list[str]] = {}
    for folder in sorted(members, key=lambda f: -f.count("/")):  # the deepest first: a folder is judged by what no flagged folder inside it explains
        inside = [rel for rel in members[folder] if not any(_under(rel, g) for g in reasons)]
        found = ["gitignored"] if ignore.match_file(folder + "/") else []
        copies = sum(1 for rel in inside if rel in digests and any(_rank(twin) < _rank(rel) for twin in holders[digests[rel]] - set(members[folder])))
        if copies >= MIN_COPIES and copies / len(inside) >= DUPLICATE_SHARE:
            found.append("copy")
        records: dict[str, int] = defaultdict(int)
        for rel in inside:
            if Path(rel).suffix.lower() in RECORD_EXTENSIONS:
                records[Path(rel).suffix.lower()] += 1
        if max(records.values(), default=0) >= MANY_FILES:
            found.append("many_files")
        if sum(sizes[rel] for rel in inside) >= BIG_BYTES:
            found.append("big")
        if found:
            reasons[folder] = found
    whole = [f for f, found in reasons.items() if "gitignored" in found or "copy" in found]  # a folder that is noise as a whole hides its insides
    shown = [f for f in folders if (f in reasons and not any(_under(f, g) for g in whole)) or "/" not in f]
    imports = _imports(project, files)
    report = []
    for folder in shown:
        inside = set(members[folder])
        outside_provided = {Path(rel).stem for rel in imports if rel not in inside}
        mine = {Path(rel).stem for rel in imports if rel in inside and Path(rel).stem != "__init__"} - outside_provided
        needed = sorted(rel for rel, names in imports.items() if rel not in inside and names & mine and not any(_under(rel, e) for e in excluded))
        report.append({
            "path": folder, "files": len(inside), "bytes": sum(sizes[rel] for rel in inside), "reasons": reasons.get(folder, []),
            "suggested": folder in reasons, "excluded": any(folder == e or _under(folder, e) for e in excluded),
            "needed_by": needed[:NEEDED_BY],
        })
    return sorted(report, key=lambda f: (not f["suggested"], -f["bytes"], f["path"]))
