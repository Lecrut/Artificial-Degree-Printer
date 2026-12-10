"""Simulated agents that answer from a recorded project (`recorded_*.py`): the plan, code, tests and chapters the
agents of a live run wrote, and the mistakes they made on the way, each at its place and in its order
(`SEQUENCES`), made by the change `MISTAKES` names (`mistakes.py`). A project may also record a redesign: a module
that fails until the design changes (`FAILS_UNTIL_REDESIGN`) and what the designer changes (`REDESIGNED_*`).
The rest of the agents' behaviour (critics, evolution, re-plan, research) is that of `agents.py`. The harness
never sees this module."""

from __future__ import annotations

import importlib
import re
from pathlib import Path
from types import ModuleType
from typing import Any

from adk.mocks.agents import MOCK_SECTIONS, SimulatedAgents, later_section, with_method_diagram
from adk.mocks.staged import outline_from_plan, staged_answer

_CHAPTER = re.compile(r"(?:chapter|rozdzia[lł])\s*(\d+)", re.I)


def recorded_project(name: str) -> ModuleType:
    return importlib.import_module(f"adk.mocks.{name}")


class RecordedProjectAgents(SimulatedAgents):
    """Every answer for a place is the recorded one; the first ones there carry the mistakes of `SEQUENCES` (each
    made once, in order); `made` lists them as they happen."""

    def __init__(self, scenario: Any) -> None:
        super().__init__(scenario)
        self.rp = recorded_project(scenario.recorded)
        self.sequences = {place: [step for step in steps if set(step) & self.flaws_left] for place, steps in self.rp.SEQUENCES.items()}
        self.made: list[str] = []
        self.plan_critic_calls = 0
        self.redesigned = False
        self.held_against: str | None = None  # the planned interface `AUDIT_FINDING` was raised on
        self.amended = False
        self.keeping_open = False

    def _flaw(self, name: str) -> bool:
        made = super()._flaw(name)
        if made:
            self.made.append(name)
        return made

    def _next(self, place: str) -> list[str]:
        """The mistakes of the next answer for `place` (none once its sequence is spent)."""
        # After a redesign a place may have its own sequence (`<place>@redesigned`): the mistakes of the new design.
        queue = self.sequences.get(f"{place}@redesigned") if self.redesigned and f"{place}@redesigned" in self.sequences else self.sequences.get(place) or []
        return [name for name in queue.pop(0) if self._flaw(name)] if queue else []

    def _view(self, name: str) -> dict[str, str]:
        """INTERFACES, CODE or TESTS of the project as the design stands (after a redesign, with what it changed)."""
        base = dict(getattr(self.rp, name))
        return {**base, **getattr(self.rp, f"REDESIGNED_{name}", {})} if self.redesigned else base

    def __call__(self, agent: str, system_prompt: str, payload: dict[str, Any], tier: str) -> dict[str, Any]:
        if agent == "plan_critic_guard":
            self.calls[agent] = self.calls.get(agent, 0) + 1
            return self._plan_critic()
        finding = getattr(self.rp, "REDTEAM_FINDING", None)
        if agent == "redteam_critic_guard" and finding and self._flaw("redteam_flags_once"):
            self.calls[agent] = self.calls.get(agent, 0) + 1
            return {"verdict": "REVISE", "summary": "One chapter claims more than the results show.", "findings": [dict(finding)]}
        if agent == "code_auditor":
            self.calls[agent] = self.calls.get(agent, 0) + 1
            return self._audit(payload)
        if agent == "thesis_reviewer":
            return self._review(super().__call__(agent, system_prompt, payload, tier), payload)
        if agent == "task_planner":
            return self._amend_in_replan(super().__call__(agent, system_prompt, payload, tier), payload.get("repair_dossier") or {})
        return super().__call__(agent, system_prompt, payload, tier)

    # --- 9.12: the auditor, the re-plan and the reviewer (§LXVI.7) --------------------------------------------------

    def _audit(self, payload: dict[str, Any]) -> dict[str, Any]:
        """The code auditor. A test carrying `FITTED_MARKER` is `test_fits_code` until the tester rewrites it (01 of
        9.12: the finding went to the coder while the test waited for the module). `AUDIT_FINDING` is raised once and
        held while the planned interface is the one it was raised on (01 of 9.12: "the plan says ..." kept open through
        redesigns). Every other open finding is fixed."""
        module, planned = str(payload.get("file")), str(payload.get("planned_interface") or "")
        tests = payload.get("tests") or {}
        held, marker = getattr(self.rp, "AUDIT_FINDING", None), getattr(self.rp, "FITTED_MARKER", None)
        statuses, still = [], set()
        for f in payload.get("open_findings") or []:
            if f["type"] == "test_fits_code":
                keeps = bool(marker) and marker in str(tests.get(f["file"], ""))
            else:
                keeps = bool(held) and f["file"] == held["file"] and planned == self.held_against
            statuses.append({"id": f["id"], "status": "still_open" if keeps else "fixed", "reason": "simulated"})
            if keeps:
                still.add(f["file"])
        findings = []
        for test, source in tests.items():
            if marker and marker in source and test not in still:
                function = re.findall(r"^def (test_\w+)", source.split(marker)[0], re.M)[-1]
                findings.append({
                    "type": "test_fits_code", "file": test, "function": function,
                    "problem": "The test asserts what the code returns now, not what the interface promises.",
                    "fix": "Assert the value the planned interface states.",
                })
        if held and module == held["file"] and self._flaw("auditor_holds_against_old_plan"):
            self.held_against = planned
            findings.append(dict(held))
        return {"findings": findings, "open_findings_status": statuses}

    def _amend_in_replan(self, answer: dict[str, Any], dossier: dict[str, Any]) -> dict[str, Any]:
        """The re-plan of the module the auditor held: a new interface (`AMENDED_INTERFACE`), once."""
        held = getattr(self.rp, "AUDIT_FINDING", None)
        if held and "auditor_holds_against_old_plan" in self.made and not self.amended:
            if any(e.get("vertex") == held["file"] for e in dossier.get("failed") or []):
                self.amended = True
                return {**answer, "interfaces": {held["file"]: self.rp.AMENDED_INTERFACE}}
        return answer

    def _review(self, answer: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        """The reviewer of `agents.py`, and: a defect of the code the results show (`REVIEW_CODE_BUG`, with the first
        findings); a second finding in the first round of which the first stays open one round more (02 of 9.12)."""
        findings = list(answer.get("findings") or [])
        if findings and (bug := getattr(self.rp, "REVIEW_CODE_BUG", None)) and self._flaw("reviewer_finds_code_bug"):
            findings.append(dict(bug))
        if self.keeping_open and payload.get("open_findings"):
            self.keeping_open = False
            first, *rest = payload["open_findings"]
            statuses = [{"id": first["id"], "status": "still_open", "reason": "The section still says the same."}]
            return {**answer, "open_findings_status": statuses + [{"id": f["id"], "status": "fixed", "reason": "Revised."} for f in rest]}
        if findings and self._flaw("reviewer_keeps_one_open"):
            self.keeping_open = True
            findings.append({
                "type": "edit_section", "where": "thesis.md#ch1", "problem": "1.1 does not state the research question.",
                "fix": "State the research question the experiment answers.", "severity": "blocking", "blocking_kind": "missing_element",
            })
        return {**answer, "findings": findings}

    # --- planning ---------------------------------------------------------------------------------------------

    def _plan(self, payload: dict[str, Any]) -> dict[str, Any]:
        rp = self.rp
        return {
            "thesis_type": str((payload.get("detected_template") or {}).get("thesis_type") or "paper"),
            "interfaces": self._view("INTERFACES"), "entrypoint": rp.ENTRYPOINT, "plots": rp.PLOTS,
            "academic_blueprint": {
                "thesis_title": str(payload.get("user_prompt", ""))[:80], "thesis_statement": rp.THESIS_STATEMENT,
                "baseline_comparison": rp.BASELINE_COMPARISON, "parameters": rp.PARAMETERS, "metrics": list(rp.METRICS),
                "baseline_source": rp.BASELINE_SOURCE,
                "planned_chapters": [
                    {"index": i, "title": t, "focus": t, "role": r, "sections": MOCK_SECTIONS} for i, (t, r) in enumerate(rp.CHAPTERS, 1)
                ],
            },
            "missing_agent_specialization": self.scenario.missing_specialization,
        }

    def _module(self, payload: dict[str, Any]) -> dict[str, Any]:
        rel = str((payload.get("module") or {}).get("file") or "")
        answer = staged_answer(self._plan(payload), "plan_module", payload) or {}
        for mistake in self._next(f"plan:{rel}"):
            answer = self.rp.MISTAKES[mistake](answer)
        return answer

    def _plan_critic(self) -> dict[str, Any]:
        """The main critic: the success criterion once (the outline), then the same module in every round of the
        first planning (29.11: three plans accepted over the critic)."""
        self.plan_critic_calls += 1
        if self._flaw("critic_blocks_once"):
            return {"status": "FAIL", "issues": [{
                "blocking": True, "where": "academic_blueprint", "problem": "the success criterion is not stated",
                "fix": "state the criterion in thesis_statement",
            }]}
        finding = getattr(self.rp, "CRITIC_FINDING", None)
        if finding and self.plan_critic_calls <= 3 and ("critic_never_satisfied" in self.flaws_left or "critic_never_satisfied" in self.made):
            self._flaw("critic_never_satisfied")
            return {"status": "FAIL", "issues": [{"blocking": True, **finding}]}
        return {"status": "PASS", "issues": []}

    def _revision(self, payload: dict[str, Any]) -> dict[str, Any]:
        """The designer after a failed queue: the recorded redesign (`REDESIGNED_INTERFACES`) for what failed and what
        it changes, every other module kept."""
        current = payload["current_outline"]
        failed = {str(v) for v in payload["revision"].get("failed") or []}
        self.redesigned = True
        changed = set(getattr(self.rp, "REDESIGNED_INTERFACES", {}))
        new_modules = {m["file"]: m for m in outline_from_plan(self._plan(payload))["modules"]}
        modules, statuses = [], {}
        for module in current.get("modules") or []:
            rel = str(module["file"])
            rebuilt = rel in changed or rel in failed or f"tests/test_{Path(rel).stem}.py" in failed
            modules.append({**module, "provides": new_modules.get(rel, module)["provides"], "depends_on": new_modules.get(rel, module)["depends_on"]} if rebuilt else module)
            statuses[rel] = {"status": "change" if rebuilt else "keep", "why": getattr(self.rp, "REDESIGN_WHY", "its implementation failed") if rebuilt else "it works"}
        kept = [rel for rel, s in statuses.items() if s["status"] == "keep"]
        if kept and self._flaw("designer_keeps_with_work"):
            # 01 of 1.12: `experiment.py` kept with "Update the experiment loop to alternate turns" (§LIII S8).
            statuses[kept[0]]["why"] = "Update it to read the labels the redesigned data generator returns."
        return {**current, "modules": modules, "revision": {"modules": statuses, "diagnosis": {}}}

    # --- building ---------------------------------------------------------------------------------------------

    def _builds_on(self, _first_key: str) -> str:
        """The recorded plan's baseline source, so the outline builds on the direction (§LIX)."""
        return self.rp.BASELINE_SOURCE

    def _builder(self, payload: dict[str, Any]) -> dict[str, Any] | str:
        target = str(payload.get("target_file") or "").replace("\\", "/")
        if target.startswith("tests/") or Path(target).name.startswith("test_"):
            return self._tester(target)
        if target.endswith(".py"):
            return self._coder(target)
        return self._writer(payload, True)

    def _coder(self, target: str) -> dict[str, Any]:
        failing = getattr(self.rp, "FAILS_UNTIL_REDESIGN", {})
        if target in failing and not self.redesigned:
            self._flaw("module_fails_until_redesign")
            return {"source_code": failing[target], "summary": f"Implemented {target}."}
        code, extra = self._view("CODE").get(target, ""), {}
        for mistake in self._next(target):
            changed = self.rp.MISTAKES[mistake](code)
            if isinstance(changed, dict) and "answer" in changed:  # an answer of another shape (symbol edits)
                return changed["answer"]
            code, extra = (changed["code"], {**extra, **changed["extra_files"]}) if isinstance(changed, dict) else (changed, extra)
        if extra:
            files = [{"filename": target, "content": code}, *({"filename": p, "content": c} for p, c in extra.items())]
            return {"files": files, "summary": f"Implemented {target}."}
        return {"source_code": code, "summary": f"Implemented {target}."}

    def _tester(self, target: str) -> dict[str, Any]:
        code = self._view("TESTS").get(target) or self.scenario.test_code
        for mistake in self._next(target):
            code = self.rp.MISTAKES[mistake](code)
        return {"test_file": target, "test_code": code, "summary": "Unit tests through the declared API."}

    def _writer(self, payload: dict[str, Any], _first: bool) -> dict[str, Any] | str:
        if section := later_section(payload):
            return section
        rp = self.rp
        task = payload.get("task") if isinstance(payload.get("task"), dict) else {}
        target = str(task.get("target_node") or "")
        # The chapter of the task (`thesis.md#chN`), else the one its context names.
        description = f"{target.replace('#ch', ' chapter ')} {task.get('task_context', '')} {task.get('description', '')}"
        keys = [str(k) for k in payload.get("available_citation_keys") or []][:2]
        cite = f"\\cite{{{','.join(keys)}}}" if keys else ""
        match = _CHAPTER.search(description)
        if not match or not 1 <= int(match.group(1)) <= len(rp.CHAPTERS):
            return {
                "sections": [{"section_title": t, "section_content": rp.CHAPTER_TEXT[i].replace("{cite}", cite)} for i, (t, _r) in enumerate(rp.CHAPTERS, 1)],
                "summary": f"Wrote {len(rp.CHAPTERS)} chapters.",
            }
        number = int(match.group(1))
        answer: dict[str, Any] = {"section_title": rp.CHAPTERS[number - 1][0], "section_content": rp.CHAPTER_TEXT[number], "summary": f"Wrote chapter {number}."}
        if rp.CHAPTERS[number - 1][1] == "conclusions":
            answer["abstract"] = dict(rp.ABSTRACT)
        for mistake in self._next(f"thesis.md#ch{number}"):
            answer = rp.MISTAKES[mistake](answer)
        if not isinstance(answer, dict) or "section_content" not in answer:  # raw text, or another shape (`files`)
            return answer
        return with_method_diagram({**answer, "section_content": answer["section_content"].replace("{cite}", cite)}, payload)
