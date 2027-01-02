"""The author's own code in H (§LXXV): a brownfield project the plan does not name is still part of the project.

H holds the planned artefacts; before this, a module of the author's repository that no planned module imported was in
the workspace but not in H, so no verification, culprit or agent context could see it (19.12: an own thesis about a whole
repository got five new modules and none of the author's). Every Python module the workspace already has and the plan
leaves alone becomes a vertex in the state `verified`, with an I bag whose σ is read from its real source and whose
`uses` edges are its imports. `spec["existing"]` marks it: it has no planned `interface`, so no plan tool treats it as
planned, it is never stubbed and nothing re-verifies it unless a task targets it."""

from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import Any

from adk.tools.building.author_thesis import MIN_WORDS, outline_of, written_sections
from adk.core.workspace_files import PROJECT, folder_marks, is_test_file, mark_of
from adk.hypergraph.build import spec_from_stub
from adk.hypergraph.model import Edge, Hypergraph, Vertex, module_import_path

SKIP_PARTS = {"logs", "__pycache__", "figures", ".git", ".venv", "venv", "node_modules", "site-packages"}


def _public_symbols(tree: ast.Module) -> bool:
    """Whether the module declares anything (an empty `__init__.py` is a package marker, not part of the project)."""
    return any(not isinstance(node, (ast.Import, ast.ImportFrom, ast.Expr)) for node in tree.body)


def existing_modules(workspace: Path, known: set[str]) -> dict[str, tuple[str, str]]:
    """`{rel: (source, first line of its docstring)}` of the workspace's modules outside `known` (tests, tool folders,
    files that do not parse and empty ones left out)."""
    found: dict[str, tuple[str, str]] = {}
    marks = folder_marks(workspace)
    for path in sorted(workspace.rglob("*.py")) if workspace.is_dir() else []:
        rel = path.relative_to(workspace).as_posix()
        if rel in known or is_test_file(rel) or mark_of(rel, marks) != PROJECT or SKIP_PARTS & set(Path(rel).parts):
            continue
        source = path.read_text(encoding="utf-8", errors="replace")
        try:
            tree = ast.parse(source)
        except (SyntaxError, ValueError):
            continue
        if _public_symbols(tree):
            found[rel] = (source, (ast.get_docstring(tree) or "").strip().partition("\n")[0])
    return found


def add_existing_code(h: Hypergraph, workspace: Path) -> list[str]:
    """Adds the workspace's own modules the plan does not name to `h` (see the module's docstring); returns them.
    Imports between them, and to and from planned modules, become `C` members of the producer's I bag and `≺` pairs
    (a pair that would close a cycle in the author's code is left out: the author's imports are not ours to refuse)."""
    found = existing_modules(workspace, set(h.vertices))
    if not found:
        return []
    modules = {module_import_path(e.id.removeprefix("I:")): e.id.removeprefix("I:") for e in h.edges.values() if e.type == "I"}
    modules |= {module_import_path(rel): rel for rel in found}
    for rel, (source, summary) in found.items():
        h.vertices[rel] = Vertex(rel, "code", "coder", "verified", summary)
        h.edges[f"I:{rel}"] = Edge(f"I:{rel}", "I", {rel: "P"}, {**spec_from_stub(rel, source, modules), "existing": True})
    order = set(h.order)
    for rel in found:
        for producer in h.edges[f"I:{rel}"].spec["uses"]:
            edge = h.edges[f"I:{producer}"]
            edge.members.setdefault(rel, "C")
            if not h.would_cycle(edge.id, f"I:{rel}"):
                order.add((edge.id, f"I:{rel}"))
                h.order = sorted(order)
    return sorted(found)


# The author's files that are not code (prompts, parameters, results, data, documents), by what the implementation auditor
# said they are (§LXXVI). A folder of many files of one kind is one item: a vertex per file would drown H.
GROUP_AT = 8  # files of one kind in one folder that make one item
FILE_ROLES = ("prompt", "parameters", "results", "input_data", "documentation", "generated", "other")


def author_items(files: list[str]) -> dict[str, list[str]]:
    """Item id -> the files it stands for: a file alone, or `folder/*.ext` for `GROUP_AT` or more of one extension in one folder."""
    by_kind: dict[tuple[str, str], list[str]] = {}
    for rel in sorted(files):
        by_kind.setdefault((Path(rel).parent.as_posix(), Path(rel).suffix.lower()), []).append(rel)
    items: dict[str, list[str]] = {}
    for (folder, suffix), members in by_kind.items():
        if len(members) >= GROUP_AT:
            items[f"{folder}/*{suffix}".removeprefix("./").removeprefix("/")] = members
        else:
            items.update({rel: [rel] for rel in members})
    return items


def add_existing_files(h: Hypergraph, items: dict[str, dict[str, Any]]) -> list[str]:
    """Adds the author's non-code items (`{item: {role, summary, count, sample}}`) to `h` as `file` vertices in the state
    `verified`, each with its own I bag marked `existing` (no `interface`, so no plan tool treats it as planned)."""
    added: list[str] = []
    for item, info in items.items():
        if item in h.vertices:
            continue
        role = info.get("role") if info.get("role") in FILE_ROLES else "other"
        h.vertices[item] = Vertex(item, "file", None, "verified", str(info.get("summary") or ""))
        h.edges[f"I:{item}"] = Edge(f"I:{item}", "I", {item: "P"}, {
            "existing": True, "role": role, "count": int(info.get("count") or 1), "sample": list(info.get("sample") or []),
        })
        added.append(item)
    return added


def _same_title(a: str, b: str) -> bool:
    return re.sub(r"\W+", "", a).casefold() == re.sub(r"\W+", "", b).casefold()


def add_author_thesis(h: Hypergraph, markdown: str) -> list[str]:
    """The text of the author's own thesis (§LXXVIII) is in H as written: a planned section whose title is the author's
    section of that number, and that has text, is `drafted` and marked the author's words, so a writer task skips it
    (`builder`) and a critic may still send it back as a revision. A chapter is `drafted` when it has no section left to
    write. What the plan renamed or moved is not matched: it is written as planned. Returns the vertices marked."""
    marked: list[str] = []
    done = {(n, k) for (n, k) in written_sections(markdown)}
    by_index = {c["index"]: c for c in outline_of(markdown)}
    for cid, chapter in list(h.vertices.items()):
        number = re.fullmatch(r"thesis\.md#ch(\d+)", cid)
        theirs = by_index.get(int(number.group(1))) if number else None
        if chapter.kind != "chapter" or theirs is None or not _same_title(str(h.edges[f"N:{cid}"].spec.get("title") or ""), theirs["title"]):
            continue
        sections = h.sections_of(cid)
        for k, sid in enumerate(sections, 1):
            if (theirs["index"], k) in done and k <= len(theirs["sections"]) and _same_title(
                str(h.edges[f"N:{cid}"].spec["sections"][k - 1]["title"]), theirs["sections"][k - 1]["title"],
            ):
                h.vertices[sid].state, h.vertices[sid].last_writer = "drafted", {"agent": "author", "author_edited": True}
                marked.append(sid)
        written = bool(sections) and all(s in marked for s in sections) or (not sections and theirs["words"] >= MIN_WORDS)
        if written:
            chapter.state, chapter.last_writer = "drafted", {"agent": "author", "author_edited": True}
            marked.append(cid)
    return marked
