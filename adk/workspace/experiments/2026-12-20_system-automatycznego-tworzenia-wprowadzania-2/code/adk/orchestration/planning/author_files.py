"""What the author's files that are not code are (§LXXVI): a prompt of their agents, the parameters of their game, the
results of a run, input data, a document. The extension does not say (a JSON may hold results or the size of a board), so
`implementation_auditor` reads each file, or a sample of a folder of many, and says what it is and what it holds; the
facts it is given (the shape, which modules open the file) are counted by code.

The audit runs once, before planning, on the files the author brought: the planner reads the answers, and H gets a
`file` vertex per item (`hypergraph/existing.add_existing_files`).
Nothing here blocks a run: an answer that fails the schema leaves the item `other`, and past `MAX_DESCRIBED` items the
rest stay unread."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from adk.core.models import read_json_state, write_json_state
from adk.core.workspace_files import AUTHOR_BIB_FILE, AUTHOR_THESIS_FILE, THESIS_FILE, file_shape
from adk.hypergraph.existing import FILE_ROLES, SKIP_PARTS, author_items

AUTHOR_FILES = "author_files.json"
MAX_DESCRIBED = 40  # items read per run; a folder is one item
HEAD_CHARS = 3000  # of a file, for its description; a folder shows the head of three of its files
THESIS_PARTS = {THESIS_FILE, AUTHOR_THESIS_FILE, AUTHOR_BIB_FILE}  # the thesis the author brought is H's chapters, not a file to describe
MAX_BYTES = 500_000  # a bigger file is listed, not read
READERS = 8  # modules named as readers of an item
PLANNER_CHARS = 6000  # of the answers the planner reads


def _clip(text: Any, limit: int) -> str:
    return " ".join(str(text).split())[:limit]


def author_text_files(workspace: Path) -> list[str]:
    """The text files of the workspace that are no Python (the author's code is `add_existing_code`'s), tool folders left out."""
    found: list[str] = []
    for path in sorted(workspace.rglob("*")) if workspace.is_dir() else []:
        rel = path.relative_to(workspace)
        if path.is_file() and path.suffix != ".py" and rel.as_posix() not in THESIS_PARTS and not SKIP_PARTS & set(rel.parts) and path.stat().st_size <= MAX_BYTES:
            try:
                path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            found.append(rel.as_posix())
    return found


def _head(workspace: Path, members: list[str]) -> str:
    """The text the auditor reads: the head of the file, or of three files of a folder."""
    shown = members[:3]
    parts = [(workspace / rel).read_text(encoding="utf-8", errors="replace")[:HEAD_CHARS // len(shown)] for rel in shown]
    return "\n".join(parts) if len(shown) == 1 else "\n".join(f"--- {rel} ---\n{part}" for rel, part in zip(shown, parts, strict=True))


def item_card(workspace: Path, members: list[str], sources: dict[str, str]) -> dict[str, Any]:
    """The facts of an item, counted by code: how many files, a sample, the shape of the first, who reads it."""
    names = {Path(rel).name for rel in members[:READERS]}
    readers = sorted(rel for rel, source in sources.items() if any(name in source for name in names))[:READERS]
    return {
        "files": len(members), "sample": members[:5], "bytes": sum((workspace / rel).stat().st_size for rel in members),
        "shape": file_shape(workspace / members[0]), "read_by": readers,
    }


def _answer(output: Any) -> dict[str, str]:
    """What the auditor said, in the shape the audit keeps; `{}` when the role is no known one or the summary is empty."""
    if not isinstance(output, dict) or output.get("role") not in FILE_ROLES or not str(output.get("summary") or "").strip():
        return {}
    return {"role": str(output["role"]), "summary": _clip(output["summary"], 400)}


class AuthorFilesMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    @property
    def author_files_path(self) -> Path:
        return self.state_dir / AUTHOR_FILES

    def _author_items(self) -> dict[str, dict[str, Any]]:
        """The audited items of the author's files (`{}` for a run without any)."""
        items = read_json_state(self.author_files_path).get("items") if self.author_files_path.exists() else {}
        return items if isinstance(items, dict) else {}

    def _audit_author_files(self) -> dict[str, dict[str, Any]]:
        """Reads the author's non-code files once (the workspace holds only them before planning) and keeps what each
        item is in `state/author_files.json`; a later call (a resume, a redesign) returns that record."""
        if self.author_files_path.exists():
            return self._author_items()
        files = author_text_files(self.workspace_dir)
        if not files:
            return {}
        sources = {
            p.relative_to(self.workspace_dir).as_posix(): p.read_text(encoding="utf-8", errors="replace")
            for p in self.workspace_dir.rglob("*.py") if not SKIP_PARTS & set(p.relative_to(self.workspace_dir).parts)
        }
        items: dict[str, dict[str, Any]] = {}
        described = 0
        for item, members in sorted(author_items(files).items(), key=lambda kv: (len(kv[1]) > 1, kv[0])):
            card = item_card(self.workspace_dir, members, sources)
            entry: dict[str, Any] = {"role": "other", "summary": "", "count": len(members), "sample": members[:5]}
            if described < MAX_DESCRIBED:
                described += 1
                head = _head(self.workspace_dir, members)
                entry.update(self._describe_item(item, card, head))
            items[item] = entry
        write_json_state(self.author_files_path, {"files": files, "items": items})
        self.logger.log_event("AUTHOR_FILES_AUDITED", items=len(items), described=described, unread=len(items) - described)
        return items

    def _author_thesis(self) -> str:
        """The author's own thesis as it came in (`author_thesis.md`), or an empty text (§LXXVIII)."""
        path = self.workspace_dir / AUTHOR_THESIS_FILE
        return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""

    def _describe_item(self, item: str, card: dict[str, Any], head: str) -> dict[str, str]:
        """One call of the small model: what the file or folder is, in its role and in words (the only place it is read)."""
        answer = self._call_agent(
            self.agents_dir / "verification" / "implementation_auditor.md",
            {"file": item, "card": card, "source": head},
            model_tier="SML",
            provider=self.provider,
        )
        said = _answer(answer.get("output") if answer.get("status") == "ok" else None)
        if not said:
            self.logger.log_event("AUTHOR_FILE_AUDIT_FAILED", file=item, status=answer.get("status"))
        return said


def author_files_view(items: dict[str, dict[str, Any]], budget: int = PLANNER_CHARS) -> dict[str, str]:
    """`{item: "role: summary"}` of the items the auditor read, as the planner reads them (capped, what is unread left out)."""
    view: dict[str, str] = {}
    for item, info in items.items():
        if info.get("summary"):
            line = f"{info['role']}: {info['summary']}"
            if sum(len(k) + len(v) for k, v in view.items()) + len(item) + len(line) > budget:
                break
            view[item] = line
    return view
