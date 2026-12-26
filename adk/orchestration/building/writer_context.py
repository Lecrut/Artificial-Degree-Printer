"""What a chapter's writer is given beyond what it may cite, by the chapter's role (§XLI.5 B1).

A thesis describes the concept behind the code, how it was tested and what came out: the writer of 27.11 had only the
names of symbols and pointers, so it described names ("w pliku env.py") and interpreted results it never saw. Each
role gets what it needs and no more, each part capped, so one writer is not drowned (and can be split by role).
Values are read-only: the thesis writes every number of the project as a pointer, because a redesign changes them."""

from __future__ import annotations

import ast
import csv
import json
import sys
from itertools import combinations
from pathlib import Path
from typing import Any

from adk.orchestration.building.plan_facts import plan_setting, planned_interfaces
from adk.core.workspace_files import is_test_file
from adk.hypergraph import Hypergraph
from adk.hypergraph.oracles import is_stub
from adk.orchestration.building.interface_view import interface_view
from adk.tools.building.literature_engine import REVIEW_FILE, load_papers
from adk.tools.verification.contract_check import code_reads, workspace_trees
from adk.tools.verification.labels import labels_in
from adk.tools.verification.ref_compiler import format_number
from adk.tools.verification.results_format import SETTING, aggregate_rows, canonical_setting, is_aggregate

CONCEPTS_CHARS = 9000  # all module interfaces together (docstrings carry the concept)
TESTS_CHARS = 5000
FIGURE_SOURCE_CHARS = 4000
PAPER_FIELD_CHARS = 240  # each text field of a card for the literature chapter (40 papers stay readable)
CLAIMS_PER_PAPER = 10  # those of the findings first; the ids stay the paper's, so `\ref_lit{key:id}` resolves whatever is shown
TABLES_CHARS = 16_000  # tables of all papers in one prompt, shared out paper by paper
RESULTS_ROLES = ("experiments", "conclusions")
COMPARE_ALL_UP_TO = 6  # methods per metric compared pairwise; more are compared with their neighbour by value
SETTING_ROWS_SHOWN = 120  # rows of single settings in the writer's material (the aggregates are always there)


def _as_float(text: str) -> float:
    try:
        return float(text)
    except ValueError:
        return float("inf")
_CARD_FIELDS = ("key", "title", "author", "year", "methodology", "dataset", "reported_metrics", "limitation", "claims")


def results_view(workspace: Path, outputs: list[str]) -> dict[str, Any]:
    """The rows of the tidy results files with their current values, and per metric every pair of methods compared by
    code: which is higher, by how much, and whether the difference is within the larger standard deviation."""
    rows: list[dict[str, str]] = []
    for rel in outputs:
        path = workspace / rel
        if path.is_file() and path.suffix == ".csv":
            with path.open(encoding="utf-8", newline="") as handle:
                # A verdict on the hypothesis is the harness's (`hypothesis_status`), never a row of the experiment: 24.12 its
                # own code wrote `confirmed`, and the thesis repeated it.
                rows += [{**r, "file": rel} for r in csv.DictReader(handle) if r.get("method") and r.get("metric") and r["metric"] != "hypothesis_status"]
    if not rows:
        return {}
    # §LII: the aggregate rows always, the rows of single settings within a budget (they are for `@setting` pointers
    # and the figures); comparisons only between aggregates — a method against itself in another setting is no claim.
    aggregates = aggregate_rows(rows)
    by_setting = [r for r in rows if not is_aggregate(r)][:SETTING_ROWS_SHOWN]
    shown = [
        {k: format_number(r[k]) if k in ("value", "std_dev") else canonical_setting(r[k]) if k == SETTING else r[k]
         for k in ("file", "method", "metric", SETTING, "value", "std_dev", "n_runs") if r.get(k)}
        for r in aggregates + by_setting
    ]
    comparisons = []
    for metric in dict.fromkeys(r["metric"] for r in aggregates):
        of_metric = [r for r in aggregates if r["metric"] == metric]
        pairs = combinations(of_metric, 2)
        if len(of_metric) > COMPARE_ALL_UP_TO:
            # §XLVII H8: 72 methods of 03 (30.11) gave 2322 pairs, 351k characters, over the model's context; neighbours
            # by value keep the order and every gap in n - 1 comparisons.
            ranked = sorted(of_metric, key=lambda r: _as_float(r["value"]))
            pairs = zip(ranked, ranked[1:])
        for a, b in pairs:
            try:
                va, vb = float(a["value"]), float(b["value"])
                spread = max(float(a.get("std_dev") or 0), float(b.get("std_dev") or 0))
            except ValueError:
                continue
            high, low = (a, b) if va >= vb else (b, a)
            comparisons.append({
                "metric": metric, "higher": high["method"], "lower": low["method"],
                "difference": format_number(abs(va - vb)),
                # Equal values are never "higher": 02 of 1.12 had 0.0 ± 0 for both methods and the writer was told
                # `ensemble > zscore`, wrote that the method wins, and the conclusions never changed (§LIII).
                "within_spread": abs(va - vb) <= spread,
            })
    return {"results": {"rows": shown, "comparisons": comparisons}}


def concepts_view(interfaces: dict[str, str], h: Hypergraph) -> dict[str, Any]:
    """What each module does, in the words of its planned interface (signatures and docstrings, bodies as `...`)."""
    parts: dict[str, str] = {}
    budget = CONCEPTS_CHARS
    for rel in sorted(rel for rel in interfaces if f"I:{rel}" in h.edges and not is_test_file(rel)):
        view = interface_view(interfaces[rel])[:budget]
        if not view:
            break
        parts[rel] = view
        budget -= len(view)
    return {"method_concepts": parts} if parts else {}


def tests_view(workspace: Path, h: Hypergraph) -> dict[str, Any]:
    """How the code was tested: every test by name with its docstring (the edge cases it checks)."""
    cases: list[dict[str, str]] = []
    for rel in sorted(v for v, vertex in h.vertices.items() if vertex.kind == "test"):
        path = workspace / rel
        if not path.is_file():
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
                cases.append({"test": node.name, **({"checks": doc} if (doc := ast.get_docstring(node)) else {})})
    shown, size = [], 0
    for case in cases:
        size += len(str(case))
        if size > TESTS_CHARS:
            break
        shown.append(case)
    return {"test_cases": shown} if shown else {}


def libraries_view(workspace: Path, h: Hypergraph) -> dict[str, Any]:
    """The external packages the project's code imports (what the work was built with)."""
    planned = {Path(rel).stem for rel in h.vertices} | {rel.split("/")[0] for rel in h.vertices}
    found: set[str] = set()
    for rel, vertex in h.vertices.items():
        path = workspace / rel
        if vertex.kind not in ("code", "entry") or not path.is_file():
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) and node.module and not node.level else []
            found |= {n.split(".")[0] for n in names}
    external = sorted(n for n in found if n not in planned and n not in sys.stdlib_module_names)
    return {"libraries": external} if external else {}


def unread_settings(workspace: Path, h: Hypergraph) -> set[str]:
    """The settings (UPPER_CASE) no code of the experiment reads, once every module of H is written: a pointer to one
    is refused (`ref_compiler._unread_setting`), so the writer is not offered it (02 of 13.12: `may_cite` listed
    `N_REPETITIONS`, and 61 chapter answers failed on it, §LXXII). While a module is still a stub nothing is hidden:
    the audit lets such a pointer wait for that code too (`document_audit._waits_for`)."""
    code = [workspace / v for v, x in h.vertices.items() if x.kind in ("code", "entry")]
    if not code or any(not p.is_file() or is_stub(p.read_text(encoding="utf-8", errors="replace")) for p in code):
        return set()
    reads = code_reads(workspace_trees(workspace))
    declared = {n for e in h.edges.values() if e.type == "I" for n, s in e.spec.get("symbols", {}).items() if s.get("kind") == "const"}
    return {n for n in declared if n.isupper() and n not in reads}


def constants_view(workspace: Path, h: Hypergraph, parameters: str = "") -> dict[str, Any]:
    """Every research parameter (the constants of the `parameters` module; without one, of every module) with its
    current value, read-only: the thesis cites it with the pointer."""
    found: list[dict[str, str]] = []
    unread = unread_settings(workspace, h)  # refused as pointers (§LXXII)
    for e in h.edges.values():
        if e.type != "I":
            continue
        rel = e.id.removeprefix("I:")
        if parameters and rel != parameters:
            continue
        path = workspace / rel
        consts = [n for n, s in e.spec.get("symbols", {}).items() if s.get("kind") == "const" and n not in unread]
        if not consts or not path.is_file():
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        for stmt in tree.body:
            target = stmt.targets[0] if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 else stmt.target if isinstance(stmt, ast.AnnAssign) else None
            if isinstance(target, ast.Name) and target.id in consts and stmt.value is not None:
                found.append({"pointer": f"\\ref_ast{{{rel}:{target.id}}}", "value": ast.unparse(stmt.value)[:120]})
    return {"constants": found} if found else {}


def figures_view(workspace: Path, figures: list[str], plots: str) -> dict[str, Any]:
    """The figures with the source of the function that draws them, so a caption says what a figure shows."""
    if not figures:
        return {}
    file, _, func = plots.partition(":")
    source = ""
    path = workspace / file if file else None
    if path is not None and path.is_file():
        try:
            tree = ast.parse(text := path.read_text(encoding="utf-8", errors="replace"))
            node = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == func), None)
            source = (ast.get_source_segment(text, node) or "")[:FIGURE_SOURCE_CHARS] if node else ""
        except SyntaxError:
            source = ""
    return {"figures": {"files": figures, **({"drawn_by": source} if source else {})}}


def _tables_shown(papers: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """key -> the tables of the paper the writer sees: the first of every paper, then the second, … within `TABLES_CHARS`,
    so one paper of long tables does not take the place of the others."""
    shown: dict[str, list[dict[str, Any]]] = {}
    left = TABLES_CHARS
    for i in range(max((len(p.get("tables") or []) for p in papers), default=0)):
        for p in papers:
            if i < len(p.get("tables") or []):
                table = {k: p["tables"][i][k] for k in ("id", "caption", "rows")}
                if (size := len(json.dumps(table, ensure_ascii=False))) <= left:
                    left -= size
                    shown.setdefault(p["key"], []).append(table)
    return shown


def papers_view(workspace: Path, role: str | None, baseline_source: str) -> dict[str, Any]:
    """The paper cards, by role (§XLI.5 A1/A3): the literature and the introduction read what each paper does and
    reports; the method reads the paper its baseline reproduces; experiments and conclusions read the numbers the
    papers report, to set our results beside them. Every number of a paper is cited as `\\ref_lit{key:id}`, a cell of
    its tables too (§LXXIX)."""
    papers = [p for p in load_papers(workspace) if p.get("key")]
    if role in ("literature", "introduction"):
        shown = [{k: (v[:CLAIMS_PER_PAPER] if k == "claims" else str(v)[:PAPER_FIELD_CHARS]) for k, v in p.items() if k in _CARD_FIELDS and v} for p in papers]
    elif role == "method":
        shown = [{k: v for k, v in p.items() if k in _CARD_FIELDS and v} for p in papers if p["key"] == baseline_source]
    elif role in RESULTS_ROLES:
        shown = [{"key": p["key"], "title": p.get("title"), "claims": (p.get("claims") or [])[:CLAIMS_PER_PAPER]} for p in papers if p.get("claims") or p.get("tables")]
    else:
        shown = []
    if role != "introduction":  # the introduction names a few results, it does not compare them
        cited = {p["key"] for p in shown}
        tables = _tables_shown([p for p in papers if p["key"] in cited])
        shown = [{**p, **({"tables": t} if (t := tables.get(p["key"])) else {})} for p in shown]
    return ({"papers": shown} if shown else {}) | (review_view(workspace) if role in ("literature", "introduction", *RESULTS_ROLES) else {})


def review_view(workspace: Path) -> dict[str, Any]:
    """What the researchers made of the papers before planning (§LIX): the state of the art the literature chapter is
    written from, where the papers contradict each other, and the direction of the work the introduction states as its gap.
    The reviewer of the thesis reads the same, or a criticism with a passage behind it would look unsupported (§LXXX)."""
    try:
        review = json.loads((workspace / REVIEW_FILE).read_text(encoding="utf-8")) if (workspace / REVIEW_FILE).is_file() else {}
    except (OSError, ValueError):
        review = {}
    view = {"state_of_the_art": review.get("state_of_the_art"), "disagreements": review.get("disagreements"), "research_direction": review.get("direction")}
    return {k: v for k, v in view.items() if v}


def writer_material(workspace: Path, h: Hypergraph, blueprint: dict[str, Any], role: str | None, outputs: list[str], figures: list[str]) -> dict[str, Any]:
    """The material of one chapter's writer, by its role. A chapter without a role gets none of it (a plan before roles)."""
    interfaces = planned_interfaces(h, blueprint)
    parameters = str(plan_setting(h, blueprint, "parameters"))
    material: dict[str, Any] = {"labels": labels} if (labels := labels_in(interfaces.get(parameters, ""))) else {}
    if role == "method":
        material |= concepts_view(interfaces, h) | tests_view(workspace, h) | libraries_view(workspace, h) | constants_view(workspace, h, parameters)
    if role in RESULTS_ROLES:
        material |= results_view(workspace, outputs) | figures_view(workspace, figures, str(plan_setting(h, blueprint, "plots")))
    if role == "experiments":
        material |= constants_view(workspace, h, parameters)
    return material | papers_view(workspace, role, str(blueprint.get("baseline_source") or ""))
