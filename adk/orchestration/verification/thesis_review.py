"""The final review of the thesis (§XLI.5 C): a reviewer reads the compiled thesis with its values, as a supervisor
would, and its findings send the work back — a section to the writer, a method or an experiment to the planner.

Every chapter passed its own checks, and still the theses of 27.11 read as nonsense: conclusions contradicting the
results, an introduction that did not fit them, no table, no comparison with the literature. Only a reader of the
whole document sees that. The reviewer may find as much as it sees; the loop stops when it accepts, when a round
changed nothing it asked for, or after `MAX_REVIEW_ROUNDS`."""

from __future__ import annotations

import json
import re
from typing import Any

from adk.orchestration.building.plan_facts import plan_setting
from adk.core.workspace_files import RESULTS_FILE
from adk.core.models import read_json_state
from adk.hypergraph import save
from adk.orchestration import agent_texts as texts
from adk.orchestration.building.writer_context import review_view
from adk.orchestration.common import THESIS_FILE, _declared_vs_measured_metrics, _RunState
from adk.orchestration.verification.thesis_checks import SECTION_WORDS, THESIS_SECTION_WORDS, chapter_sections, section_words
from adk.tools.building.literature_engine import current_year, load_papers, planner_view
from adk.orchestration.run.author_requests import GUIDANCE_FILE
from adk.orchestration.run.gate_summary import thesis_summary
from adk.orchestration.verification.review_filter import founded
from adk.tools.building.thesis_layout import ABSTRACT_FILE
from adk.tools.verification.hypothesis import hypothesis_status, non_finite_rows
from adk.tools.verification.ref_compiler import compile_symbolic_references

MAX_REVIEW_ROUNDS = 5
METHOD_CHANGE_ROUNDS = 2  # a new experiment or method only from the first readings; later ones edit text
REVIEW_ROUNDS_WITHOUT_FEWER = 2  # the review stops when two rounds of revision left as many findings as before
REVIEW_PAYLOAD_CHARS = 60_000  # ~18k tokens: room in a 32k window for the instructions and the answer
CONDENSED_CHARS = 1500  # of each chapter's opening and close, for the reading of the whole in parts
FINDING_TYPES = ("edit_section", "missing_literature", "new_experiment", "change_method", "code_bug")
_SECTION_TYPES = ("edit_section", "missing_literature")
# A change of the method only in the first rounds; a defect of the code at any round: results it produced are not
# results (04 of 5.12: FedAvg added whole weights as updates, loss 11.4 ± 1e-30, and the text explained it, §LVIII H4).
_METHOD_TYPES = ("new_experiment", "change_method")
# F5 (§LVII.6): what makes a finding blocking is decided here, not by how many there are. Fewer findings than the round
# before is not a thesis without defects; the loop goes on blocking ones and the review is accepted when none is left.
# `language_error` (12.12): wrong Polish (agreement, inflection, spelling, calques) and prose a supervisor returns
# (the text narrating itself) went back as `minor` and stayed: the thesis of 01 of 11.12 kept "jedną z paradygmatów".
BLOCKING_KINDS = ("contradicts_results", "missing_element", "unsupported_claim", "method_error", "author_request", "language_error")
_CLOSED = ("fixed", "withdrawn")
_CHAPTER = re.compile(r"(?:thesis\.md)?#?ch(?:apter)?\s*(\d+)", re.IGNORECASE)


def review_findings(output: Any, chapters: set[int], modules: set[str]) -> tuple[bool, list[dict[str, str]]]:
    """(accepted, the usable findings): a finding names its type, a place that exists (a chapter, or a module for a
    change of the method), the problem and the fix; anything else is dropped, as with the planning critics."""
    out = output if isinstance(output, dict) else {}
    accepted = str(out.get("verdict") or "").upper() == "ACCEPT"
    usable: list[dict[str, str]] = []
    for raw in out.get("findings") or []:
        if not isinstance(raw, dict):
            continue
        kind, where = str(raw.get("type") or ""), str(raw.get("where") or "").strip()
        problem, fix = str(raw.get("problem") or "").strip(), str(raw.get("fix") or "").strip()
        if kind not in FINDING_TYPES or not problem or not fix:
            continue
        if kind in _SECTION_TYPES:
            m = _CHAPTER.search(where)
            if not m or int(m.group(1)) not in chapters:
                continue
            where = f"{THESIS_FILE}#ch{int(m.group(1))}"
        elif where not in modules:
            where = ""  # the experiment as a whole: its entrypoint
        # A change of the method is blocking by its nature; a text finding only when it says which kind of defect it is.
        blocking = kind not in _SECTION_TYPES or (
            str(raw.get("severity") or "").lower() == "blocking" and str(raw.get("blocking_kind") or "") in BLOCKING_KINDS
        )
        # Its kind is kept for the log: how many findings of each kind a round gives (`scripts/review_findings.py`).
        named = str(raw.get("blocking_kind") or "")
        usable.append({"type": kind, "where": where, "problem": problem, "fix": fix, "blocking": blocking,
                       **({"blocking_kind": named} if named in BLOCKING_KINDS else {})})
    return accepted, usable


class ThesisReviewMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _restore_review_state(self) -> None:
        """The review's rounds and what they settled, from the run's history (`events.jsonl`) on resume. They lived only
        in memory: 02 of 6.12 resumed at round 1, read five times instead of the budget and changed the method twice more."""
        path = self.logger.events_path
        events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] if path.is_file() else []
        reviewed = [e for e in events if e.get("event") == "THESIS_REVIEWED"]
        if not reviewed:
            return
        sent_back = [e.get("findings") or [] for e in reviewed if not e.get("accepted")]
        self._review_rounds = len(reviewed)
        self._review_counts = [len(f) for f in sent_back]
        self._review_open = reviewed[-1].get("findings") or []
        self._review_last_id = max((int(e.get("last_id") or 0) for e in reviewed), default=0)
        if sent_back:
            self._review_signature = sorted(str(f.get("id")) for f in sent_back[-1])
        late = [f for e in events if e.get("event") == "THESIS_REVIEW_METHOD_TOO_LATE" for f in e.get("findings") or []]
        self._review_settled = list(dict.fromkeys(f["problem"] for f in late))

    def _review_thesis(self, state: _RunState) -> bool:
        """One round of the final review. True when it sent work back (the run loop goes on), False when the thesis
        stands: no blocking finding left, the same findings as the round before, or the rounds spent. In the last two
        cases the blocking findings still standing stay in `_review_open` and the run ends with them as gaps (F5)."""
        thesis = self.workspace_dir / THESIS_FILE
        if not self.include_docs or not thesis.is_file():
            return False
        rounds = getattr(self, "_review_rounds", 0)
        # The author's notes at gate 3 (9.12) are read in a round of their own, past the budget: the author asked.
        notes = getattr(self, "_author_notes", [])
        if rounds >= MAX_REVIEW_ROUNDS and not notes:
            self.logger.log_event("THESIS_ACCEPTED_OVER_REVIEW", rounds=rounds)
            return False
        h = self._project_h()
        sections = chapter_sections(thesis.read_text(encoding="utf-8", errors="replace"))
        modules = {v for v, vertex in (h.vertices.items() if h else []) if vertex.kind in ("code", "entry")}
        method_allowed = rounds < METHOD_CHANGE_ROUNDS
        unanswered: list[str] = []
        # The open findings of the last round are judged first, as with the code auditor (§LXVI.6): a reading from zero
        # found as much anew every round and never converged (02 of 9.12). One left without a verdict stays open.
        still = [f for f in getattr(self, "_review_open", []) if isinstance(f, dict) and f.get("id")]
        verdicts: dict[str, str] = {}
        accepted, findings = self._read_thesis(sections, modules, method_allowed, unanswered, notes, still, verdicts)
        # Who gave each finding, for the log (`scripts/review_findings.py`): 02 of 12.12 had 74 and nobody could tell.
        findings = [{**f, "source": "thesis_reviewer"} for f in findings]
        closed = [f["id"] for f in still if verdicts.get(f["id"]) in _CLOSED]
        still = [f for f in still if f["id"] not in closed]
        # The red team reads in the same round (§LX.2 pt 5), its findings take the same routes, rounds and stop
        # (§XLII.3.7: in 02 of 28.11 it said five times "the proposed method scores 0, the thesis calls it better" at the
        # defense, and nobody acted).
        heard = [{**f, "source": "thesis_reviewer"} for f in self._redteam_reading(sections, modules, unanswered, still)]
        if redteam := [{**f, "source": "redteam_critic_guard"} for f in heard if f not in findings]:
            self.logger.log_event("REDTEAM_FINDINGS_HEARD", round=rounds + 1, findings=redteam)
            findings += redteam
        if unanswered:
            # A reading without an answer is no reading: no findings from it is not "nothing found" (02 of 6.12: seven
            # 502s and the thesis was accepted). The review stops here and its absence is a gap of the run.
            self._review_rounds = rounds + 1
            self._review_open = [texts.review_not_held(unanswered)]
            self.logger.log_event("THESIS_REVIEW_UNANSWERED", round=rounds + 1, readings=unanswered)
            return False
        findings = still + findings
        if not method_allowed and (late := [f for f in findings if f["type"] in _METHOD_TYPES]):
            # A late change of the method would rebuild a verified experiment right before the end (§XLI.11).
            self.logger.log_event("THESIS_REVIEW_METHOD_TOO_LATE", round=rounds + 1, findings=late)
            findings = [f for f in findings if f["type"] not in _METHOD_TYPES]
            # The next readings hear them as settled: they came back as `edit_section` every round (§LVI P8).
            settled = getattr(self, "_review_settled", [])
            self._review_settled = settled + [f["problem"] for f in late if f["problem"] not in settled]
        if not self._literature_cards() and (uncitable := [f for f in findings if f["type"] == "missing_literature"]):
            # No papers in the pool: nothing the writer could cite (02 of 4.12 asked five rounds in a row, §LVI P6).
            self.logger.log_event("THESIS_REVIEW_NO_LITERATURE", round=rounds + 1, dropped=len(uncitable))
            findings = [f for f in findings if f["type"] != "missing_literature"]
        self._review_rounds = rounds + 1
        if notes:
            self._author_notes = []
            self._author_notes_unused = not any(f.get("blocking") for f in findings)
            self.logger.log_event("AUTHOR_NOTES_READ", round=rounds + 1, notes=notes, findings=sum(bool(f.get("blocking")) for f in findings))
        # F5: minor findings are the author's report, never a round of revision; the verdict alone accepts nothing.
        if minor := [f for f in findings if not f.get("blocking")]:
            self.logger.log_event("THESIS_REVIEW_MINOR", round=rounds + 1, findings=minor)
        findings = [f for f in findings if f.get("blocking")]
        last_id = getattr(self, "_review_last_id", 0)
        for f in findings:
            if not f.get("id"):
                last_id += 1
                f["id"] = f"R{last_id}"
        self._review_last_id = last_id
        accepted = not findings
        # What stands now: listed as gaps if the review stops before it is gone (no progress, rounds spent).
        self._review_open = findings
        self.logger.log_event("THESIS_REVIEWED", round=rounds + 1, accepted=accepted, findings=findings, closed=closed, last_id=last_id)
        print(f"  [RECENZJA {rounds + 1}/{MAX_REVIEW_ROUNDS}] {'przyjęta' if accepted else f'{len(findings)} uwag blokujących'}", flush=True)
        if accepted:
            return False
        # Converging means fewer findings: 18, 16, 15, 18 in 02 of 4.12 — every round rewrote and found as much anew.
        counts = getattr(self, "_review_counts", []) + [len(findings)]
        self._review_counts = counts
        if not notes and len(counts) > REVIEW_ROUNDS_WITHOUT_FEWER and counts[-1] >= counts[-1 - REVIEW_ROUNDS_WITHOUT_FEWER]:
            self.logger.log_event("THESIS_REVIEW_NO_PROGRESS", round=rounds + 1, counts=counts)
            return False
        # The same open findings as the round before: nothing closed, nothing new. By id, not by place (§LXVI.6): a
        # rephrased finding no longer comes back as a new one, and fewer findings in the same chapter is progress.
        signature = sorted(f["id"] for f in findings)
        if not notes and signature == getattr(self, "_review_signature", None):
            self.logger.log_event("THESIS_REVIEW_NO_PROGRESS", round=rounds + 1)
            return False
        self._review_signature = signature
        self._send_back(state, findings, rounds + 1)
        return True

    def _redteam_reading(
        self, sections: dict[int, str], modules: set[str], unanswered: list[str] | None = None, still_open: list[dict[str, Any]] | None = None,
    ) -> list[dict[str, str]]:
        """The red team's reading: only whether code, results and text agree (§LIX.2 pt 4), told what the code computed
        of the hypothesis, what the review settled and what it already asked for (the reviewer judges those). Its answer
        as review findings with a real place (chapters of thesis.md, code modules of H); another shape gives none."""
        snapshot = self._collect_workspace_snapshot()
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        blueprint = blueprint if isinstance(blueprint, dict) else {}
        declared = [str(m) for m in plan_setting(self._project_h(), blueprint, "metrics")]
        docs = [d for d in (THESIS_FILE, ABSTRACT_FILE) if (self.workspace_dir / d).is_file()]
        compiled = {d: compile_symbolic_references(self.workspace_dir / d, self.workspace_dir, write_compiled=False).get("compiled_text") or "" for d in docs}
        status = hypothesis_status(blueprint.get("hypothesis"), self.workspace_dir / RESULTS_FILE, declared)
        payload = {
            "code_files": snapshot["code_files"],
            "csv_files": snapshot["csv_files"],
            "compiled_docs": compiled,
            # The pre-registration: what the plan said it would measure, and what was measured.
            "declared_metrics": declared,
            "metric_registration_findings": _declared_vs_measured_metrics(declared, self.workspace_dir),
            **({"hypothesis_status": status} if status else {}),
            **({"non_finite_results": odd} if (odd := non_finite_rows(self.workspace_dir / RESULTS_FILE)) else {}),
            **({"settled": settled} if (settled := getattr(self, "_review_settled", [])) else {}),
            **({"already_raised": [f["problem"] for f in still_open]} if still_open else {}),
        }
        parts = [payload]
        if len(json.dumps(payload, ensure_ascii=False)) > REVIEW_PAYLOAD_CHARS:
            # One chapter at a time beside the code and the results: the whole was 119-149k characters in 02 of 6.12,
            # over the 32k window, and the provider cut the start of the prompt (the instructions) in every round.
            others = {d: text for d, text in compiled.items() if d != THESIS_FILE}
            parts = [
                {**payload, "compiled_docs": {THESIS_FILE: f"## Chapter {n}\n{text}", **others}, "part": f"chapter {n}"}
                for n, text in sorted(chapter_sections(compiled.get(THESIS_FILE, "")).items())
            ] or [payload]
        findings: list[dict[str, str]] = []
        redteam = self.agents_dir / "verification" / "redteam_critic_guard.md"
        answers = self._in_parallel(lambda p: self._call_agent(redteam, p, model_tier="SML", provider=self.provider), parts)
        for part, answer in zip(parts, answers):
            if answer.get("status") != "ok" and unanswered is not None:
                unanswered.append(f"redteam ({part.get('part', 'całość')})")
            found = review_findings(answer.get("output") if answer.get("status") == "ok" else None, set(sections), modules)[1]
            findings += [f for f in found if f not in findings]
        return findings

    def _read_thesis(
        self, sections: dict[int, str], modules: set[str], method_allowed: bool, unanswered: list[str], author_notes: list[str] | None = None,
        still_open: list[dict[str, Any]] | None = None, verdicts: dict[str, str] | None = None,
    ) -> tuple[bool, list[dict[str, str]]]:
        """One reading of the whole thesis when it fits the model's context; otherwise every chapter on its own and the
        whole condensed (each chapter's opening and close), merged: accepted only when every part is (§XLI.11: a long
        thesis overflowed the 32k window, and the provider cuts the *start* of the prompt — the reviewer's instructions).
        `still_open`: the open findings to judge, each in the reading that holds its place (a chapter's in that chapter,
        the method's in the whole); their verdicts go to `verdicts`."""
        payload = {**self._review_payload(sections), "can_change_method": method_allowed}
        if settled := getattr(self, "_review_settled", []):
            payload["settled"] = settled
        if author_notes:
            payload["author_notes"] = author_notes
        if (guidance := self.state_dir / GUIDANCE_FILE).is_file():
            payload["author_guidance"] = read_json_state(guidance)
        prompt = self.agents_dir / "verification" / "thesis_reviewer.md"
        still_open = still_open or []
        if len(json.dumps(payload, ensure_ascii=False)) <= REVIEW_PAYLOAD_CHARS:
            parts = [{**payload, "open": still_open}]
        else:
            compiled = chapter_sections(payload["thesis"])
            condensed = "\n\n".join(
                f"## Chapter {n}\n{text[:CONDENSED_CHARS]}\n[…]\n{text[-CONDENSED_CHARS:]}" if len(text) > 2 * CONDENSED_CHARS else f"## Chapter {n}\n{text}"
                for n, text in sorted(compiled.items())
            )
            parts = [
                {**payload, "thesis": text, "part": f"chapter {n}", "open": [f for f in still_open if f["where"] == f"{THESIS_FILE}#ch{n}"]}
                for n, text in sorted(compiled.items())
            ]
            in_chapters = {f["id"] for p in parts for f in p["open"]}
            parts.append({**payload, "thesis": condensed, "part": "whole thesis, each chapter condensed to its opening and close",
                          "open": [f for f in still_open if f["id"] not in in_chapters]})
            self.logger.log_event("THESIS_REVIEW_IN_PARTS", parts=len(parts))
        accepted, findings = True, []
        opened = [part.pop("open") for part in parts]
        parts = [
            {**part, "open_findings": [{k: f[k] for k in ("id", "type", "where", "problem", "fix")} for f in given]} if given else part
            for part, given in zip(parts, opened)
        ]
        answers = self._in_parallel(lambda p: self._call_agent(prompt, p, model_tier="LRM", provider=self.provider), parts)
        for part, given, answer in zip(parts, opened, answers):
            if answer.get("status") != "ok":
                unanswered.append(f"recenzent ({part.get('part', 'całość')})")
            output = answer.get("output") if answer.get("status") == "ok" and isinstance(answer.get("output"), dict) else {}
            ids = {f["id"] for f in given}
            for v in output.get("open_findings_status") or []:
                if isinstance(v, dict) and str(v.get("id")) in ids and verdicts is not None:
                    verdicts[str(v["id"])] = str(v.get("status") or "").lower()
            ok, found = review_findings(output or None, set(sections), modules)
            found, dropped = founded(found, str(part.get("thesis") or ""))
            if dropped:
                self.logger.log_event("LANGUAGE_FINDINGS_DROPPED", part=part.get("part", "całość"), findings=dropped)
            accepted = accepted and ok
            findings += [f for f in found if f not in findings]
        return accepted and not findings, findings

    def _review_payload(self, sections: dict[int, str]) -> dict[str, Any]:
        """The thesis as its reader sees it: the pointers resolved to their values, and what it promised."""
        compiled = compile_symbolic_references(self.workspace_dir / THESIS_FILE, self.workspace_dir, write_compiled=False)
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        blueprint = blueprint if isinstance(blueprint, dict) else {}
        h = self._project_h()
        chapters = [e.spec for e in (h.edges.values() if h else []) if e.type == "N"]
        papers = self._literature_cards()
        return {
            "current_year": current_year(),
            "thesis": compiled.get("compiled_text") or "",
            "chapters": [{k: c[k] for k in ("title", "role") if c.get(k)} for c in chapters],
            "words_per_chapter": {n: len(text.split()) for n, text in sorted(sections.items())},
            "words_per_section": section_words(sections),
            "section_words_guidance": list(SECTION_WORDS.get(str(blueprint.get("thesis_type") or ""), THESIS_SECTION_WORDS)),
            "results": (self.workspace_dir / RESULTS_FILE).read_text(encoding="utf-8") if (self.workspace_dir / RESULTS_FILE).is_file() else "",
            "abstract": (self.workspace_dir / ABSTRACT_FILE).read_text(encoding="utf-8") if (self.workspace_dir / ABSTRACT_FILE).is_file() else "",
            "figures": sorted(p.name for p in (self.workspace_dir / "figures").glob("*")) if (self.workspace_dir / "figures").is_dir() else [],
            **{k: blueprint[k] for k in ("thesis_statement", "baseline_comparison", "baseline_source", "metrics", "thesis_type", "language") if blueprint.get(k)},
            **({"hypothesis_status": st} if (st := hypothesis_status(blueprint.get("hypothesis"), self.workspace_dir / RESULTS_FILE, list(blueprint.get("metrics") or []))) else {}),
            **({"literature": planner_view(papers)} if papers else {}),
            **{k: v for k, v in review_view(self.workspace_dir).items() if k != "research_direction"},
            "modules": sorted(v for v, vertex in (h.vertices.items() if h else []) if vertex.kind in ("code", "entry")),
        }

    def _thesis_gate_summary(self) -> str:
        """What the author reads at gate 3 beside the thesis itself (`gate_summary.thesis_summary`)."""
        thesis = self.workspace_dir / THESIS_FILE
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        status = hypothesis_status(blueprint.get("hypothesis"), self.workspace_dir / RESULTS_FILE, list(blueprint.get("metrics") or [])) if isinstance(blueprint, dict) else None
        chapters = chapter_sections(thesis.read_text(encoding="utf-8", errors="replace")) if thesis.is_file() else {}
        return thesis_summary(chapters, self._planned_chapter_titles(), status and f"{status.get('status')} — {status.get('why', '')}".rstrip(" —"))

    def _literature_cards(self) -> list[dict[str, Any]]:
        return load_papers(self.workspace_dir)

    def _send_back(self, state: _RunState, findings: list[dict[str, str]], round_no: int, by_author: bool = False) -> None:
        """A section's findings become one writer task per chapter; a finding about the method or the experiment
        fails that module with the finding in its history, and the re-plan takes it from there. `by_author`: the
        author's edits and notes of a pause (`run/pause.py`), tasks `P{n}_*` of the author, not a review round."""
        prefix = f"P{round_no}" if by_author else f"V{round_no}"
        by_chapter: dict[str, list[dict[str, str]]] = {}
        for f in findings:
            if f["type"] in _SECTION_TYPES:
                by_chapter.setdefault(f["where"], []).append(f)
        # One request of the author, one task: 02 of 13.12 put three comments, a change and a note on the whole chapter
        # into P1_1; the writer rewrote half the chapter, was cut off at the answer limit, and all of them were lost.
        groups = [(target, [f]) for target, items in sorted(by_chapter.items()) for f in items] if by_author else sorted(by_chapter.items())
        h = self._project_h()
        new_tasks: list[dict[str, Any]] = []
        for i, (target, items) in enumerate(groups, 1):
            notes = [f"{f['problem']} — {f['fix']}" for f in items]
            # The author's edits name their sections exactly; the TeX diff they carry is no place to read numbers from.
            exact = sorted({int(k) for f in items for k in f.get("sections") or []}) if all(f.get("sections") for f in items) else None
            new_tasks.append({
                "task_id": f"{prefix}_{i}", "target_node": target, "assigned_agent": "seed_writer", "status": "TODO",
                "description": (texts.author_section_task if by_author else texts.review_section_task)(target, notes),
                **({"by_author": True} if by_author else {"review_round": round_no}),
                **({"revise_sections": exact} if exact else {}),
                **({"author_changes": changes} if (changes := [c for f in items for c in f.get("author_changes") or []]) else {}),
            })
            if h is not None and target in h.vertices:  # the sections it names are open again (§LVIII.4)
                self._remember_in_sections(h, target, f"{prefix}_{i}", [f["problem"] for f in items] if exact else notes)
        if by_author:
            self._queue_first(state, new_tasks)  # before the run's own work: the author asked for it now
        else:
            state.tasks.extend(new_tasks)
        if h is not None:
            save(h, self.hypergraph_path)
        if by_author:  # a figure's own module is repaired where it stands; the method is the design's (`_redesign_due`)
            drawing = set(h.figures().values()) if h is not None else set()
            asked = [f["problem"] for f in findings if f["type"] in _METHOD_TYPES and f["where"] not in drawing]
            self.__dict__.setdefault("_author_method_requests", []).extend(asked)
        for i, f in enumerate((f for f in findings if f["type"] not in _SECTION_TYPES), 1):
            module = f["where"] or self._entry_file() or ""
            task = {"task_id": f"{prefix}_M{i}", "target_node": module}
            issue = (texts.review_code_bug_issue if f["type"] == "code_bug" else texts.review_method_issue)(f["type"], f["problem"], f["fix"])
            self._remember_verdict(module, task["task_id"], [issue])
            self._mark_failed({"failed_file": module, "issues": [issue]}, task)
        self.logger.log_event("THESIS_SENT_BACK", round=round_no, by_author=by_author, chapters=sorted(by_chapter),
                              modules=sorted({f["where"] or "experiment" for f in findings if f["type"] not in _SECTION_TYPES}))
