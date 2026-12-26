"""What the author's files that are not code are (§LXXVI): a prompt of their agents, the parameters of their game, the
results of a run, input data, a document. The extension does not say (a JSON may hold results or the size of a board), so
`implementation_auditor` reads each file, or a sample of a folder of many, and says what it is and what it holds; the
facts it is given (the shape, which modules open the file) are counted by code.

The audit runs once, before planning, on the files the author brought: the planner reads the answers, and H gets a
`file` vertex per item (`hypergraph/existing.add_existing_files`). The auditor also says what can be measured from an
item (`measures`: a value in the file, or one countable from it, like the length of a prompt); the discoverer reads that
list (`measures_view`) when it chooses how the work shows its result, since it never sees the files (2026-12-21).
Nothing here blocks a run: an answer that fails the schema leaves the item `other`, and past `MAX_DESCRIBED` items the
rest stay unread."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from adk.core.models import read_json_state, write_json_state
from adk.core.workspace_files import AUTHOR_BIB_FILE, AUTHOR_THESIS_FILE, EARLIER_RUN, MARKS_FILE, THESIS_FILE, file_shape, folder_marks, mark_of, marked_results, read_sample
from adk.hypergraph.existing import FILE_ROLES, SKIP_PARTS, author_items
from adk.orchestration import agent_texts as texts
from adk.tools.planning.data_samples import data_samples

AUTHOR_FILES = "author_files.json"
MAX_DESCRIBED = 80  # items read per run; a folder is one item (a call of about 4 s each)
HEAD_CHARS = 3000  # of a file, for its description; a folder shows the head of three of its files
THESIS_PARTS = {THESIS_FILE, AUTHOR_THESIS_FILE, AUTHOR_BIB_FILE, MARKS_FILE}  # the thesis the author brought is H's chapters, not a file to describe
MAX_BYTES = 500_000  # a bigger file is listed, not read; a data file is read from its head (`DATA_SUFFIXES`)
READERS = 8  # modules named as readers of an item
PLANNER_CHARS = 20_000  # of the answers the planner reads
# Data is described before notes and prompts: past `MAX_DESCRIBED` items the rest stay unread, and 82 items of 20.12
# left the folders (the logs with the tokens of every call) unread.
# Tables and logs come first wherever they lie: they are the measurements the thesis stands on. Then the project's own
# files before those of earlier runs in it (22.12: states of old benchmarks took the room; with the own files alone in
# front, `tsconfig.json` was read and no table of results).
RECORD_SUFFIXES = {".csv", ".tsv", ".jsonl"}
DATA_SUFFIXES = {".csv", ".tsv", ".json", ".jsonl"}
MEASURE_HOWS = ("in_file", "countable")
MAX_MEASURES = 3  # per item
MAX_RESULTS_LISTED = 60  # of the results to analyse, in a planning payload
RESULTS_NAMED = 5  # in the finding about an outline that ignores them
MEASURES_CHARS = 6000  # of the list the discoverer reads


def _clip(text: Any, limit: int) -> str:
    return " ".join(str(text).split())[:limit]


def _skipped(rel: Path) -> bool:
    """A tool folder, or the harness's own `logs/`, `figures/` and `.gitignore` (of the large data, `benchmarks/runner`)
    at the workspace root; a `logs/` of the author's project deeper down holds their measurements and is read."""
    return bool((SKIP_PARTS - {"logs", "figures"}) & set(rel.parts)) or rel.parts[0] in ("logs", "figures", ".gitignore")


def author_text_files(workspace: Path) -> list[str]:
    """The text files of the workspace that are no Python (the author's code is `add_existing_code`'s), tool folders left out; what the
    author marked as results is always read (a `logs/` at the root is the harness's own, the author's files in it are not)."""
    found: list[str] = []
    marked = set(marked_results(workspace))
    for path in sorted(workspace.rglob("*")) if workspace.is_dir() else []:
        rel = path.relative_to(workspace)
        if (
            path.is_file() and path.suffix != ".py" and rel.as_posix() not in THESIS_PARTS
            and (rel.as_posix() in marked or not _skipped(rel) and (path.stat().st_size <= MAX_BYTES or path.suffix.lower() in DATA_SUFFIXES))
        ):
            try:  # a text file by its head: a data file may be hundreds of MB
                with path.open(encoding="utf-8") as f:
                    f.read(HEAD_CHARS)
            except (UnicodeDecodeError, OSError):
                continue
            found.append(rel.as_posix())
    return found


def results_to_analyse(workspace: Path) -> list[str]:
    """What the author marked as their results, as the planner reads it: a file, or `folder/*.ext` for a folder of many."""
    return sorted(author_items(marked_results(workspace)))


def results_view(workspace: Path) -> dict[str, list[str]]:
    """`{"existing_results": [...]}` for the planning payloads, `{}` when the author marked none: the experiment then
    analyses these files, and nothing demands factors to sweep (`spec.factor_problems`)."""
    found = results_to_analyse(workspace)
    more = [f"... and {len(found) - MAX_RESULTS_LISTED} more"] if len(found) > MAX_RESULTS_LISTED else []
    return {"existing_results": found[:MAX_RESULTS_LISTED] + more} if found else {}


def ignores_results(outline: dict[str, Any], results: list[str]) -> str:
    """Why the outline does not analyse the results the author marked: no `purpose` names one of the files or their
    folders. Empty when one does, or when there are none."""
    named = {part for item in results for part in (item, Path(item).parent.as_posix()) if part != "."}
    if not named or any(name in module["purpose"] for module in outline["modules"] for name in named):
        return ""
    return texts.outline_ignores_results(results[:RESULTS_NAMED])


def _head(workspace: Path, members: list[str]) -> str:
    """The text the auditor reads: the head of the file, or of three files of a folder."""
    shown = members[:3]
    parts = [read_sample(workspace / rel, HEAD_CHARS // len(shown)) for rel in shown]
    return "\n".join(parts) if len(shown) == 1 else "\n".join(f"--- {rel} ---\n{part}" for rel, part in zip(shown, parts, strict=True))


def item_card(workspace: Path, members: list[str], sources: dict[str, str]) -> dict[str, Any]:
    """The facts of an item, counted by code: how many files, a sample, the shape of the first, who reads it."""
    names = {Path(rel).name for rel in members[:READERS]}
    readers = sorted(rel for rel, source in sources.items() if any(name in source for name in names))[:READERS]
    return {
        "files": len(members), "sample": members[:5], "bytes": sum((workspace / rel).stat().st_size for rel in members),
        "shape": file_shape(workspace / members[0]), "read_by": readers,
    }


def _measures(raw: Any, seen: str) -> list[dict[str, str]]:
    """What can be measured from an item, as far as code stands behind it: a value `in_file` names its `key` (a column,
    a JSON key) and that key is in what the auditor was shown (`seen`), or it is only `countable`."""
    found: list[dict[str, str]] = []
    for m in raw if isinstance(raw, list) else []:
        what = _clip(m.get("what") or "", 120) if isinstance(m, dict) else ""
        if not what or m.get("how") not in MEASURE_HOWS:
            continue
        key = str(m.get("key") or "").strip()
        in_file = m["how"] == "in_file" and bool(key) and key in seen
        found.append({"what": what, "how": "in_file", "key": key} if in_file else {"what": what, "how": "countable"})
    return found[:MAX_MEASURES]


def _answer(output: Any, seen: str = "") -> dict[str, Any]:
    """What the auditor said, in the shape the audit keeps; `{}` when the role is no known one or the summary is empty."""
    if not isinstance(output, dict) or output.get("role") not in (*FILE_ROLES, "code") or not str(output.get("summary") or "").strip():
        return {}
    measures = _measures(output.get("measures"), seen)
    return {"role": str(output["role"]), "summary": _clip(output["summary"], 400), **({"measures": measures} if measures else {})}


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
        grouped = sorted(author_items(files).items(), key=lambda kv: (len(kv[1]) > 1, kv[0]))
        marks, marked = folder_marks(self.workspace_dir), set(results_to_analyse(self.workspace_dir))
        read = {item for item, _ in sorted(grouped, key=lambda kv: (kv[0] not in marked, Path(kv[0]).suffix.lower() not in RECORD_SUFFIXES, mark_of(kv[0], marks) == EARLIER_RUN, Path(kv[0]).suffix.lower() not in DATA_SUFFIXES))[:MAX_DESCRIBED]}
        items: dict[str, dict[str, Any]] = {}
        for item, members in grouped:
            entry: dict[str, Any] = {"role": "other", "summary": "", "count": len(members), "sample": members[:5]}
            if item in read:
                entry.update(self._describe_item(item, item_card(self.workspace_dir, members, sources), _head(self.workspace_dir, members)))
            if item in marked:  # the author said so; the auditor only says what they hold
                entry["role"] = "results"
            items[item] = entry
        described = len(read)
        write_json_state(self.author_files_path, {"files": files, "items": items})
        self.logger.log_event(
            "AUTHOR_FILES_AUDITED", items=len(items), described=described, unread=len(items) - described,
            measures=sum(len(i.get("measures") or []) for i in items.values()),
        )
        return items

    def _data_samples(self, text: str | None = None) -> dict[str, Any]:
        """Records of the author's data files (their marked results, and what the audit read as input data), all of
        them or those `text` names."""
        items = [*results_to_analyse(self.workspace_dir), *(i for i, info in self._author_items().items() if info.get("role") == "input_data")]
        return data_samples(self.workspace_dir, list(dict.fromkeys(items)), text)

    def _author_thesis(self) -> str:
        """The author's own thesis as it came in (`author_thesis.md`), or an empty text (§LXXVIII)."""
        path = self.workspace_dir / AUTHOR_THESIS_FILE
        return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""

    def _describe_item(self, item: str, card: dict[str, Any], head: str) -> dict[str, Any]:
        """One call of the small model: what the file or folder is, in its role and in words (the only place it is read)."""
        answer = self._call_agent(
            self.agents_dir / "verification" / "implementation_auditor.md",
            {"file": item, "card": card, "source": head},
            model_tier="SML",
            provider=self.provider,
        )
        said = _answer(answer.get("output") if answer.get("status") == "ok" else None, f"{card.get('shape') or ''}\n{head}")
        if not said:
            self.logger.log_event("AUTHOR_FILE_AUDIT_FAILED", file=item, status=answer.get("status"))
        return said


def _results_first(items: dict[str, dict[str, Any]]) -> list[tuple[str, dict[str, Any]]]:
    return sorted(items.items(), key=lambda kv: kv[1].get("role") != "results")


def author_files_view(items: dict[str, dict[str, Any]], budget: int = PLANNER_CHARS) -> dict[str, str]:
    """`{item: "role: summary"}` of the items the auditor read, as the planner reads them (capped, the results first, what is unread left out)."""
    view: dict[str, str] = {}
    for item, info in _results_first(items):
        if info.get("summary"):
            line = f"{info['role']}: {info['summary']}"
            if sum(len(k) + len(v) for k, v in view.items()) + len(item) + len(line) > budget:
                break
            view[item] = line
    return view


def measures_view(items: dict[str, dict[str, Any]], budget: int = MEASURES_CHARS) -> list[str]:
    """What the author's files let the work measure, one line each (`item: what (in_file: key)` or `(countable)`), as
    the discoverer reads it: the cards themselves would crowd its payload (capped)."""
    lines: list[str] = []
    for item, info in _results_first(items):
        for m in info.get("measures") or []:
            line = f"{item}: {m['what']} ({'in_file: ' + m['key'] if m.get('how') == 'in_file' else 'countable'})"
            if sum(len(x) for x in lines) + len(line) > budget:
                return lines
            lines.append(line)
    return lines
