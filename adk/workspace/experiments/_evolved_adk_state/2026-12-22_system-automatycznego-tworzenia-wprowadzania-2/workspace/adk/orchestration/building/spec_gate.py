"""Writes and verification judged against σ, the specification in the project hypergraph (Audit VI §VII.12.7,
A5): what the plan declares is the contract, not whatever the first writer happened to produce (X4)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import re

from adk.core.workspace_files import THESIS_FILE, is_test_file
from adk.hypergraph import Hypergraph, Vertex, Violation, diff, load, observe, save
from adk.hypergraph.build import spec_from_stub
from adk.hypergraph.observe import absorbable, drawn_figures
from adk.hypergraph.oracles import run_fingerprint, static_defects, stub_functions, vacuous_tests, validate_test_on_stubs
from adk.orchestration import agent_texts as texts
from adk.orchestration.verification.thesis_checks import chapter_sections
from adk.orchestration.common import MaterializationError
from adk.orchestration.verification.failure_kinds import _PYTEST_E_LINE
from adk.hypergraph.model import module_import_path
from adk.tools.verification import compile_symbolic_references
from adk.tools.verification.contract_check import stub_source
from adk.core.models import read_json_state, write_json_state


_ISSUE_LIMIT = 900
_NOISE_LINE = re.compile(r"^\s*(=+.*=+|-{5,}|[.FEsx\s]*\[\s*\d+%\])\s*$")  # pytest banners and progress bars
_REJECTED_RULE = re.compile(r"^- ([A-Z][A-Z_]+) \[", re.MULTILINE)  # `- API_SIGNATURE [ttt_environment.py]: …`


def _essence(text: str) -> str:
    """What a remembered issue is about: the head of a pytest report (progress bar, banners) took the whole
    limit and left no assertion in the history (2026-11-22, 01 and 02); a refusal's fixed preamble likewise."""
    lines = [re.sub(r" ?[.FEsx]+ \[ ?\d+%\]", "", re.sub(r"[ \t]+", " ", line)).strip() for line in text.splitlines()]
    lines = [line for line in lines if line and not _NOISE_LINE.match(line)]
    if len(lines) > 1 and len(lines[0]) > 120 and "REJECTED" in lines[0]:
        lines[0] = lines[0][:120] + "..."
    return "\n".join(lines)[:_ISSUE_LIMIT]


_CITED = re.compile(r"\\ref_(ast|csv)\{([^:}\n{]+):([^}\n{]+)\}")  # the pointers whose values a chapter cites


class SpecGateMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _project_h(self) -> Hypergraph | None:
        if self.hypergraph is None and self.hypergraph_path.exists():
            self.hypergraph = load(self.hypergraph_path)
        return self.hypergraph

    def _specification_symbols(self) -> dict[str, Any]:
        """σ of every planned module: module path -> its declared symbols (what the plan agreed on)."""
        h = self._project_h()
        return {e.id.removeprefix("I:"): e.spec.get("symbols", {}) for e in (h.edges.values() if h else []) if e.type == "I"}

    def _spec_violations(self, paths: set[str] | None = None) -> list[Violation]:
        """H_obs − H, limited to violations whose culprit is in `paths` (None: the whole workspace)."""
        h = self._project_h()
        if h is None or not self.workspace_dir.exists():
            return []
        return [v for v in diff(h, observe(self.workspace_dir)) if paths is None or v.culprit in paths]

    def _without_stub_failures(self, errors: list[Any]) -> list[Any]:
        """With H, a test that fails only with NotImplementedError ran into a module that is not implemented yet:
        that is the producer's open work (its own task is judged by `_unimplemented`), not a failure of whoever
        ran the tests (the test itself was validated on the stubs)."""
        if self._project_h() is None:
            return errors
        return [e for e in errors if set(_PYTEST_E_LINE.findall(str(e))) != {"NotImplementedError"}]

    def _unimplemented(self, paths: set[str] | None) -> list[Violation]:
        """Planned modules in `paths` (None: all) that are still stubs."""
        h = self._project_h()
        found: list[Violation] = []
        for rel, v in (h.vertices.items() if h else []):
            path = self.workspace_dir / rel
            stubs = stub_functions(path.read_text(encoding="utf-8")) if v.kind in ("code", "entry") and (paths is None or rel in paths) and path.is_file() else []
            if stubs:  # named: "a function" left the coder guessing for three repairs (2026-11-21, 01 game_env)
                found.append(Violation("NOT_IMPLEMENTED", f"still without an implementation (only a stub body): {', '.join(stubs)}", rel, rel))
        return found

    def _remember_verdict(self, vertex: str | None, task_id: Any, issues: list[Any]) -> None:
        """Keep the last verdicts on the vertex that has to change: the next attempt sees what was already tried
        and why it failed (X5: every repair saw only the latest error and repeated the previous attempt)."""
        h = self._project_h()
        if h is None or vertex not in h.vertices:
            return
        history = h.vertices[vertex].history
        # Workspace paths relative: the absolute sandbox prefix took a third of every remembered issue.
        prefixes = sorted({str(self.workspace_dir) + sep for sep in ("\\", "/")} | {str(self.workspace_dir.resolve()) + "\\"}, key=len, reverse=True)

        def _short(issue: Any) -> str:
            text = str(issue)
            for prefix in prefixes:
                text = text.replace(prefix, "")
            return _essence(text)

        source = self.workspace_dir / vertex
        version = hashlib.sha1(source.read_bytes()).hexdigest()[:12] if source.is_file() else ""
        history.append({"task_id": task_id, "issues": [_short(i) for i in issues[:3]], "version": version})
        del history[:-4]
        h.vertices[vertex].failures += 1
        self._remember_in_sections(h, vertex, task_id, [_short(i) for i in issues])
        save(h, self.hypergraph_path)

    def _remember_in_sections(self, h: Hypergraph, chapter: str, task_id: Any, issues: list[str]) -> list[str]:
        """The sections of `chapter` a finding names (`4.2`, "section 4.2") get it in their history and are open again;
        the chapter's other sections keep their state (§LVIII.4). Returns the sections named. The caller saves H."""
        from adk.orchestration.building.builder import sections_named

        sections = h.sections_of(chapter)
        named: list[str] = []
        for issue in issues if sections else []:
            for k in sections_named(issue, chapter.rpartition("#ch")[2], len(sections)):
                section = h.vertices[sections[k - 1]]
                section.history.append({"task_id": task_id, "issues": [issue]})
                del section.history[:-4]
                section.state = "drafted" if section.state == "verified" else section.state
                named.append(section.id)
        return sorted(set(named))

    def _count_rejected_write(self, rel: str, message: str) -> None:
        """Count a refused answer on its vertex, per rule, with one example (F1, §LVII.6): the verdicts the redesign
        reads ended with "the file is still a stub", and the 15 refusals of `step(self, action)` that made it one were
        never in front of the designer (01 of 4.12)."""
        h = self._project_h()
        vertex = h.owner_of(rel) if h is not None else None
        if vertex is None:
            return
        rules = _REJECTED_RULE.findall(message) or [message.splitlines()[0][:60]]
        counts = self.__dict__.setdefault("_refusals_by_vertex", {}).setdefault(vertex, {})
        for rule in dict.fromkeys(rules):
            entry = counts.setdefault(rule, {"rule": rule, "times": 0, "example": ""})
            entry["times"] += 1
            entry["example"] = _essence(message)[:600]

    def _rejected_writes(self, vertex: str) -> list[dict[str, Any]]:
        """The refused answers of `vertex` by rule, most frequent first."""
        counts = self.__dict__.get("_refusals_by_vertex", {}).get(vertex, {})
        return sorted(counts.values(), key=lambda e: -e["times"])

    def _vertex_failures(self, rel: str) -> int:
        h = self._project_h()
        owner = h.owner_of(rel) if h is not None else None
        return h.vertices[owner].failures if owner is not None else 0

    def _vertex_kind(self, rel: str) -> str | None:
        """The kind in H (code, test, chapter, ...) of the vertex that owns `rel`; the model tier depends on it."""
        h = self._project_h()
        owner = h.owner_of(rel) if h is not None else None
        return h.vertices[owner].kind if owner is not None else None

    def _absorb(self, h: Hypergraph, paths: set[str]) -> None:
        """Record in H what an accepted write added: helper files (owned by the module importing them), tests of
        planned modules (T members), imports of planned modules the plan did not foresee (C members and ≺).
        H stays the truth about the workspace instead of a list of refusals."""
        added = absorbable(h, observe(self.workspace_dir), paths)
        for rel, owner in added["helpers"]:
            h.vertices[owner].files.append(rel)
        for rel, module in added["tests"]:
            h.vertices[rel] = Vertex(rel, "test", "tester", "written")
            h.edges[f"I:{module}"].members[rel] = "T"
            h.edges[f"I:{module}"].observed.append(rel)
        for rel, producer in added["uses"]:
            edge = h.edges[f"I:{producer}"]
            edge.members[rel] = "C"
            edge.observed.append(rel)
            h.order = sorted(set(h.order) | {(edge.id, f"I:{rel}")})
            run = h.edges.get("R:run")
            # A module the experiment runs now runs this one too: it joins R (its change makes the results stale).
            if run is not None and run.members.get(rel) in ("P", "C") and producer not in run.members:
                run.members[producer] = "C"
                run.observed.append(producer)
                h.order = sorted(set(h.order) | {(edge.id, "R:run")})
        if any(added.values()):
            save(h, self.hypergraph_path)
            self.logger.log_event("H_EXTENDED", **{k: [list(p) for p in v] for k, v in added.items() if v})

    def _record_citations(self) -> None:
        """The pointers of each chapter are observed C members of its N bag: a chapter that cites `game.py` is
        re-checked when `game.py` changes. Recomputed on every write of the thesis; planned members never removed."""
        from adk.tools.building.doc_editor import _extract_canonical_chapter_num

        h = self._project_h()
        thesis = self.workspace_dir / THESIS_FILE
        if h is None or not thesis.is_file():
            return
        text = thesis.read_text(encoding="utf-8", errors="replace")
        heads = list(re.finditer(r"^##\s+([^\n]+)$", text, flags=re.MULTILINE))
        cited: dict[str, set[str]] = {}
        for i, head in enumerate(heads):
            number = _extract_canonical_chapter_num(head.group(1))
            if number is None or f"N:thesis.md#ch{number}" not in h.edges:
                continue
            body = text[head.end() : heads[i + 1].start() if i + 1 < len(heads) else len(text)]
            for match in re.finditer(r"\\ref_(?:ast|csv|fig)\{([^}:]+)", body):
                vertex = h.owner_of(match.group(1).strip()) or h.output_producer(match.group(1).strip())
                if vertex is not None:
                    cited.setdefault(f"N:thesis.md#ch{number}", set()).add(vertex)
        changed = False
        for edge in (e for e in h.edges.values() if e.type == "N"):
            now = cited.get(edge.id, set()) - {m for m in edge.members if m not in edge.observed}
            if set(edge.observed) != now:
                for gone in set(edge.observed) - now:
                    edge.members.pop(gone, None)
                for new in now - set(edge.observed):
                    edge.members[new] = "C"
                edge.observed = sorted(now)
                changed = True
        if changed:
            save(h, self.hypergraph_path)

    def _record_data_produced(self, full: bool = True) -> None:
        """The experiment just wrote its results: remember which code produced them (Φ_R freshness). A smoke run's are
        `impl`: what cites results waits in ≺ for the full run, no chapter goes back for their values (§LXXIII.7)."""
        h = self._project_h()
        if h is None or "R:run" not in h.edges:
            return
        h.edges["R:run"].fingerprint = run_fingerprint(self.workspace_dir, h)
        save(h, self.hypergraph_path)
        self.logger.log_event("DATA_PRODUCED", fingerprint=h.edges["R:run"].fingerprint, mode="full" if full else "smoke")
        if not full:
            self._mark_results("impl", "SMOKE_RUN")
            return
        if (plots := h.plots()) and h.set_figures(plots, drawn_figures(self.workspace_dir)):
            save(h, self.hypergraph_path)  # the figures the plots module drew, its outputs in H (§LXX)
        for vertex, role in h.edges["R:run"].members.items():
            if role == "O":
                self._set_vertex_state(vertex, "verified", by="DATA_PRODUCED")
        self._stale_chapters_on_new_values(h)
        self._stale_chapters_on_broken_pointers(h)

    def _stale_chapters_on_broken_pointers(self, h: Hypergraph) -> None:
        """New results: every verified chapter whose pointers no longer resolve goes back to its writer with the
        rows the results have now (`_send_back_chapters_with`, the scheduler requeues it). 03 of 30.11: a re-plan
        renamed every method in results.csv after the chapters were verified; the defense found 8 dead pointers and
        failed nine times before the run stopped (§LI)."""
        thesis = self.workspace_dir / THESIS_FILE
        if not thesis.is_file() or not any(x.kind == "chapter" and x.state in ("verified", "stale") for x in h.vertices.values()):
            return
        errors = compile_symbolic_references(thesis, self.workspace_dir, write_compiled=False).get("errors") or []
        self._send_back_chapters_with([str(e) for e in errors], h)

    def _cited_values(self) -> dict[str, dict[str, str | None]]:
        """Per chapter vertex: every pointer of its text -> the value it resolves to now (None: not yet). This is what
        a chapter was written against (D, audit of 7.12): the comparison of methods it used to be (`f1: a > b`) kept
        02 of 6.12 verified while its AUC went from 0.047 to 0.95 and the text still explained the failure."""
        thesis = self.workspace_dir / THESIS_FILE
        if not thesis.is_file():
            return {}
        resolved = compile_symbolic_references(thesis, self.workspace_dir, write_compiled=False).get("resolved_references") or {}
        cited: dict[str, dict[str, str | None]] = {}
        for number, text in chapter_sections(thesis.read_text(encoding="utf-8", errors="replace")).items():
            keys = sorted({f"\\ref_{kind}{{{a.strip()}:{b.strip()}}}" for kind, a, b in _CITED.findall(text)})
            cited[f"{THESIS_FILE}#ch{number}"] = {k: str(resolved[k]) if k in resolved else None for k in keys}
        return cited

    def _record_cited_values(self, h: Hypergraph, vertex: str) -> None:
        """A chapter just verified: remember the values it cites (in its N edge), unresolved ones too: a chapter
        verified before the experiment ran is checked against its results when they come (§LI)."""
        if h.vertices[vertex].kind == "chapter" and f"N:{vertex}" in h.edges:
            h.edges[f"N:{vertex}"].fingerprint = json.dumps(self._cited_values().get(vertex, {}), sort_keys=True, ensure_ascii=False)

    def _stale_chapters_on_new_values(self, h: Hypergraph) -> None:
        """New results: every verified chapter one of whose cited values changed is stale; the scheduler sends its task
        back with the changes (`_requeue_stale_chapters`). A pointer that no longer resolves is the broken-pointer path's."""
        now = self._cited_values()
        for vertex in [v for v, x in h.vertices.items() if x.kind == "chapter" and x.state == "verified" and f"N:{v}" in h.edges]:
            try:
                was = json.loads(h.edges[f"N:{vertex}"].fingerprint or "null")
            except ValueError:
                was = None  # a fingerprint of the old kind (a run resumed from before 7.12): nothing to compare with
            if not isinstance(was, dict):
                continue
            changes = [
                texts.cited_value_change(key, was[key], value)
                for key, value in now.get(vertex, {}).items() if key in was and value is not None and value != was[key]
            ]
            if changes:
                self._send_chapter_back(vertex, "CITED_VALUES_CHANGED", changes)

    def _mark_results(self, state: str, by: str, only: str | None = None) -> None:
        """The results the experiment writes (`O` of `R:run`) go to `state` (all, or only those in state `only`):
        `verified` after a run only says it ran."""
        h = self._project_h()
        run = h.edges.get("R:run") if h else None
        for vertex, role in (run.members.items() if run else []):
            if role == "O" and (only is None or h.vertices[vertex].state == only):
                self._set_vertex_state(vertex, state, by=by)

    def _ensure_fresh_results(self) -> None:
        """Φ_R freshness before the thesis is judged: results produced by code that has changed since are run
        again by the harness (running the experiment is not an edit — D3)."""
        h = self._project_h()
        run = h.edges.get("R:run") if h else None
        if run is None or run.fingerprint is None:
            return
        if run.fingerprint != run_fingerprint(self.workspace_dir, h):
            self.logger.log_event("DATA_STALE", produced_by=run.fingerprint)
            self._mark_results("stale", "DATA_STALE")
            self._refresh_experiment_after_code(str(h.producer("R:run")), full=True)
            return
        self._full_experiment_run(when_code_verified=False)  # results of a smoke run are not the thesis's either

    def _set_interface(self, h: Hypergraph, rel: str, source: str, blueprint: dict[str, Any] | None = None) -> dict[str, Any]:
        """The one way a module's planned interface changes once H exists (§LXVI H1): its text in H, σ computed from
        it, the modules it now uses, and the blueprint's copy (`blueprint`, else the one on disk). The caller saves H.
        Before, `_change_spec` changed σ alone: 01 of 9.12 showed agents an interface without the `WINDOW_SIZE` σ had."""
        modules = {module_import_path(e.id.removeprefix("I:")): e.id.removeprefix("I:") for e in h.edges.values() if e.type == "I"}
        edge = h.edges[f"I:{rel}"]
        new = {**spec_from_stub(rel, source, modules), "interface": source}
        for producer in set(new["uses"]) - set(edge.spec.get("uses", {})):
            if f"I:{producer}" in h.edges and not h.would_cycle(f"I:{producer}", edge.id):
                h.edges[f"I:{producer}"].members.setdefault(rel, "C")
                h.order = sorted(set(h.order) | {(f"I:{producer}", edge.id)})
        edge.spec = new
        copy = blueprint if blueprint is not None else (read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {})
        if isinstance(copy, dict):
            copy["interfaces"] = {**(copy.get("interfaces") or {}), rel: source}
            write_json_state(self.blueprint_path, copy)
        return new

    def _change_spec(self, h: Hypergraph, rels: list[str], reason: str) -> list[str]:
        """Explicit change of σ (§VII.12.11): the module's interface becomes the one its file now declares (its stub,
        through `_set_interface`). A symbol other planned modules use cannot be removed this way — they were built
        against it. Returns the refusals; with any, nothing changes."""
        modules = {module_import_path(e.id.removeprefix("I:")): e.id.removeprefix("I:") for e in h.edges.values() if e.type == "I"}
        refusals: list[str] = []
        changes: list[dict[str, Any]] = []
        sources: dict[str, str] = {}
        for rel in rels:
            edge = h.edges.get(f"I:{rel}")
            if edge is None:
                continue
            text = (self.workspace_dir / rel).read_text(encoding="utf-8")
            sources[rel] = stub_source(text) or text
            new = spec_from_stub(rel, sources[rel], modules)
            removed = sorted(set(edge.spec.get("symbols", {})) - set(new["symbols"]))
            users = {
                other.id.removeprefix("I:"): [n for n in other.spec.get("uses", {}).get(rel, []) if n in removed]
                for other in h.edges.values()
                if other.type == "I" and other.id != edge.id
            }
            blocked = {user: names for user, names in users.items() if names}
            if blocked:
                refusals += [texts.spec_change_refused(rel, user, names) for user, names in blocked.items()]
                continue
            changes.append({"edge": edge.id, "removed": removed, "added": sorted(set(new["symbols"]) - set(edge.spec.get("symbols", {})))})
        if changes and not refusals:
            for change in changes:
                self._set_interface(h, change["edge"].removeprefix("I:"), sources[change["edge"].removeprefix("I:")])
            save(h, self.hypergraph_path)
            self.logger.log_event("SPEC_CHANGED", reason=reason, changes=changes)
        return refusals

    def _enforce_spec_on_write(self, originals: dict[Path, str | None], llm_output: dict[str, Any]) -> None:
        """Judge the files an answer touched against σ (nothing to judge before the plan built H). A breach raises
        MaterializationError with the exact violations for the author."""
        h = self._project_h()
        if h is None:
            return
        ws_root = self.workspace_dir.resolve()
        touched = {
            dest.resolve().relative_to(ws_root).as_posix()
            for dest in originals
            if dest.suffix == ".py" and dest.exists() and ws_root in dest.resolve().parents
        }
        violations = self._spec_violations(touched)
        change = llm_output.get("contract_change")
        reason = str(change.get("reason") if isinstance(change, dict) else change or "").strip()
        refusals: list[str] = []
        if reason:
            # An explicit change of the interface: σ of every planned module the answer touched becomes what the file
            # declares (additions too, so other modules may import them); names others use cannot go.
            api_rels = sorted(
                {v.culprit for v in violations if v.rule.startswith("API_") and v.culprit}
                | {rel for rel in touched if f"I:{rel}" in h.edges}
            )
            refusals = self._change_spec(h, api_rels, reason)
            violations = self._spec_violations(touched)
        if not violations:
            for rel in sorted(touched):
                violations += static_defects(self.workspace_dir, rel, h)
        if not violations:
            # Φ_I.4: a new or changed test must be a valid test of the stubs before it may judge any implementation.
            for rel in sorted(r for r in touched if is_test_file(r)):
                violations += validate_test_on_stubs(self.workspace_dir, rel, h)
        if not violations:
            # §XLII.3.2: and it must tell the implementation from one that does nothing.
            for rel in sorted(r for r in touched if is_test_file(r)):
                violations += vacuous_tests(self.workspace_dir, rel, h)
        if not violations and not refusals:
            self._absorb(h, touched)
            return
        # The write gate restores every touched file on MaterializationError (the answer applies whole or not at all).
        self.logger.log_event("SPEC_WRITE_REJECTED", violations=[str(v) for v in violations], refusals=refusals)
        raise MaterializationError(texts.spec_breach([str(v) for v in violations], refusals))
