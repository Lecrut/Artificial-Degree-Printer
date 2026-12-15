"""Work from the state of H (Audit VI §VII.12.8): which vertex a task works on, whether it is ready, and the
state a vertex reaches. Pure functions; the orchestrator's scheduler (orchestration/run/schedule.py) applies them."""

from __future__ import annotations

import re

from adk.core.workspace_files import THESIS_FILE
from adk.hypergraph.model import Hypergraph

# "Chapter 3", "Rozdział 3", and the sections of a chapter ("Section 1.1", "podrozdział 2.3"): 2026-11-17, T1 wrote
# "Section 1.1 (Introduction)", matched no chapter, and chapter 1 stayed `spec` although its task was DONE.
_CHAPTER = re.compile(r"(?:chapter|rozdzia[lł]u?|section|sekcj[ai]|podrozdzia[lł]u?)\s*(\d+)", re.I)
HAS_CONTENT = {"impl", "written", "drafted", "verified"}
CONTENT_STATE = {"code": "impl", "entry": "impl", "test": "written", "chapter": "drafted", "section": "drafted", "bib": "drafted"}


def vertex_of(h: Hypergraph, target: str, description: str = "") -> str | None:
    """The vertex a task works on: its target path, or for `thesis.md` the chapter its description names."""
    target = target.replace("\\", "/")
    if target in h.vertices:
        return target
    if target.endswith(THESIS_FILE):
        match = _CHAPTER.search(description)
        if match and f"thesis.md#ch{int(match.group(1))}" in h.vertices:
            return f"thesis.md#ch{int(match.group(1))}"
    return None


FAILED = "failed"  # a vertex whose task used up its repairs; what depends on it waits for the re-plan (§XI A)


def _edge_of(h: Hypergraph, vertex: str) -> str | None:
    """The edge whose place in ≺ decides when `vertex` can be worked on: a module's I bag, a chapter's N bag (a
    section's: its chapter's)."""
    v = h.vertices[vertex]
    if v.kind in ("code", "entry"):
        return f"I:{vertex}"
    if v.kind == "chapter":
        return f"N:{vertex}"
    if v.kind == "section":
        return next((e.id for e in h.edges.values() if e.type == "N" and e.members.get(vertex) == "S"), None)
    return None


def _not_done(h: Hypergraph, earlier: str, later: str) -> str | None:
    """Why the edge `earlier` is not yet behind `later` (None: it is). An I bag: its module has an implementation and
    has not failed. The R bag: its results are current (the experiment ran on the code as it is). A chapter is not held
    by a failed module, nor by an experiment one of whose modules failed: it is written around the gap (a module waiting
    on a failed one would run on broken code; a chapter waiting on it would leave the thesis without its introduction)."""
    edge = h.edges.get(earlier)
    if edge is None:
        return None
    chapter = later.startswith("N:")
    if edge.type == "R":
        if chapter and any(h.vertices[m].state == FAILED for m in edge.members if m in h.vertices):
            return None
        stale = [m for m, role in edge.members.items() if role == "O" and m in h.vertices and h.vertices[m].state != "verified"]
        return f"{stale[0]}: the experiment has not produced current results" if stale else None
    producer = h.producer(earlier)
    state = h.vertices[producer].state if producer in h.vertices else None
    if state == FAILED:
        return None if chapter else f"{producer} failed; it waits for its re-plan"
    if state is not None and state not in HAS_CONTENT:
        return f"{producer} has no implementation yet"
    return None


def readiness(h: Hypergraph, vertex: str) -> list[str]:
    """Why `vertex` cannot be worked on yet (empty: it can). The order comes from H (§LXXIII.4): the vertex's edge
    waits for every edge before it in ≺ — a module for the modules it uses (it is written against their σ, but runs on
    their code), a chapter for the code it describes and the results it cites (the plan puts those pairs in ≺,
    `hypergraph.build`). A test waits for its module to be verified (2026-11-18: the tests of a failed qagent.py ran
    and were blamed for it); a chapter also for no code it cites to have failed."""
    v = h.vertices[vertex]
    reasons: list[str] = []
    if (edge := _edge_of(h, vertex)) is not None:
        reasons += [why for a, b in h.order if b == edge and (why := _not_done(h, a, b))]
    if v.kind == "test":
        module = h.tested_module(vertex)
        if module in h.vertices and h.vertices[module].state != "verified":
            reasons.append(f"{module} is not verified yet")
    elif v.kind in ("chapter", "section") and edge in h.edges:
        for member, role in h.edges[edge].members.items():
            source = h.vertices.get(member)
            if role != "C" or source is None:
                continue
            # The results it cites, even when the experiment was given up: no results, nothing to write about.
            if source.kind == "data" and source.state != "verified":
                reasons.append(f"{member}: the experiment has not produced current results")
            elif source.state == FAILED:
                reasons.append(f"{member} failed; it waits for its re-plan")
    return list(dict.fromkeys(reasons))
