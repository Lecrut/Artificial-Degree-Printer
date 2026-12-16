"""Story: benchmarks replayed by simulated agents that answer with the project and the mistakes of the live runs of
27.-29.11 (`adk/mocks/recorded_*.py`): 03 (Weighted A*, the starting code kept) and 02 (anomaly detection, with the
redesign that dropped `inject_anomalies` and sent the old experiment back to its stub). Every mistake has to be
caught by its own check of the harness, at its own place, and repaired; each run still ends with every vertex
verified and a thesis whose numbers are the experiment's.

One run per project serves every test; each mistake is one test, so a failure names the check that let it pass. The
evidence of a project's own mistakes is data in its module (`EVIDENCE`); the mistakes of agents as a whole (critics,
reviewer, red team) are judged here."""

from __future__ import annotations

import csv
import json
import re
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from adk.benchmarks import run_benchmark_suite
from adk.hypergraph import load
from adk.mocks import install_simulated_agents
from adk.mocks.recorded import recorded_project

# project -> (benchmark key, task id, scenario key, recorded module)
PROJECTS = {
    "pathfinding": ("3", "03_graph_pathfinding", "03_graph_pathfinding", "recorded_pathfinding"),
    "anomaly": ("2", "02_ml_anomaly_detection", "recorded:02_ml_anomaly_detection", "recorded_anomaly"),
    "tictactoe": ("1", "01_rl_tictactoe", "recorded:01_rl_tictactoe", "recorded_tictactoe"),
}


class Run:
    def __init__(self, out: Path, task: str, result: dict[str, Any], agents: Any, rp: ModuleType) -> None:
        self.out, self.task, self.result, self.agents, self.rp = out, task, result, agents, rp
        logs = out / task / "logs"
        self.events = [json.loads(line) for line in (logs / "events.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        self.calls = [json.loads(line) for line in (logs / "llm_interactions.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        self.sandbox = out / "_evolved_adk_state" / task

    def of(self, kind: str) -> list[dict[str, Any]]:
        return [e for e in self.events if e["event"] == kind]

    def holds(self, check: tuple[str, ...]) -> bool:
        """One piece of evidence of a project's `EVIDENCE`."""
        kind, *args = check
        if kind == "module_problem":
            module, text = args
            return any(e["module"] == module and any(text in p for p in e["problems"]) for e in self.of("PLAN_MODULE_CHECKED"))
        if kind == "rejected":  # refused at the write gate, before the disk
            return any(args[0] in v for e in self.of("SPEC_WRITE_REJECTED") for v in e["violations"])
        if kind == "answer_rejected":
            return any(args[0] in e["error"] for e in self.of("BUILDER_ANSWER_REJECTED"))
        if kind == "verdict":  # a failed verdict of a task on that node
            node, text = args
            return any(e["status"] == "FAIL" and e["node"] == node and text in json.dumps(e, ensure_ascii=False) for e in self.of("VERDICT"))
        if kind == "failed_file":  # a failed verdict charged to that file
            file, text = args
            return any(e["status"] == "FAIL" and e["failed_file"] == file and text in json.dumps(e, ensure_ascii=False) for e in self.of("VERDICT"))
        if kind in ("no_verdict", "no_failed_file"):  # what is right as it is was never reported there
            place, text = args
            key = "node" if kind == "no_verdict" else "failed_file"
            return not any(e["status"] == "FAIL" and e[key] == place and text in json.dumps(e, ensure_ascii=False) for e in self.of("VERDICT"))
        if kind == "data_failed":
            return any(args[0] in e["error"] for e in self.of("DATA_FAILED"))
        if kind == "event":
            event, text = args
            return any(text in json.dumps(e, ensure_ascii=False) for e in self.of(event))
        if kind == "absent":
            return not (self.sandbox / "workspace" / args[0]).exists()
        if kind == "not_in_thesis":  # the mistake was made (the agents' record) and left no trace in the thesis
            return args[0] not in (self.sandbox / "workspace" / "thesis.md").read_text(encoding="utf-8")
        raise ValueError(f"unknown evidence {kind}")


@pytest.fixture(scope="module")
def runs(tmp_path_factory: pytest.TempPathFactory) -> Callable[[str], Run]:
    done: dict[str, Run] = {}

    def run(project: str) -> Run:
        if project not in done:
            key, task, scenario, module = PROJECTS[project]
            out = tmp_path_factory.mktemp(project) / "bench"
            installed: list[Any] = []

            def simulate(_task_id: str) -> Any:
                installed.append(install_simulated_agents(scenario))
                return installed[-1]

            result = run_benchmark_suite(task_keys=[key], provider="mock", output_root=out, simulate_agents=simulate)
            done[project] = Run(out, task, result, installed[0], recorded_project(module))
        return done[project]

    return run


def _last_chapter(r: Run) -> str:
    return f"thesis.md#ch{len(r.rp.CHAPTERS)}"


# The mistakes of agents as a whole, the same in every project.
WHOLE_RUN: dict[str, Callable[[Run], bool]] = {
    "planner_unrunnable_plan": lambda r: any("[metrics_helpers.py]" in p for p in r.of("PLAN_OUTLINE_CHECKED")[0]["problems"])
    and "metrics_helpers.py" not in r.of("PLAN_OUTLINE_ACCEPTED")[0]["order"],
    "outline_promises_with_keywords": lambda r: not any(
        re.search(r"outline promises (class|def|async|function|const)\b", p) for e in r.of("PLAN_MODULE_CHECKED") for p in e["problems"]
    ),
    "module_misses_promise": lambda r: any(
        e["module"] == r.rp.ENTRYPOINT.partition(":")[0] and any(f"promises {r.rp.ENTRYPOINT.partition(':')[2]}" in p for p in e["problems"])
        for e in r.of("PLAN_MODULE_CHECKED")
    ),
    "module_critic_blocks_once": lambda r: len({e["module"] for e in r.of("PLAN_MODULE_CHECKED") if e["critic"]}) >= 1,
    "second_module_critic_blocks": lambda r: len({e["module"] for e in r.of("PLAN_MODULE_CHECKED") if e["critic"]}) >= 2
    and any(e["details"]["agent"] == "plan_module" for e in r.of("AGENT_MUTATED")),
    "critic_blocks_once": lambda r: any("[academic_blueprint]" in c for c in r.of("PLAN_CHECKED")[0]["blockers"]["critic"])
    and bool(r.of("PLAN_OUTLINE_REVISED")),
    "critic_never_satisfied": lambda r: any(f"[{r.rp.CRITIC_FINDING['where']}]" in c for e in r.of("PLAN_ACCEPTED_OVER_CRITIC") for c in e["critic"]),
    "redteam_flags_once": lambda r: any(f["where"] == r.rp.REDTEAM_FINDING["where"] for e in r.of("REDTEAM_FINDINGS_HEARD") for f in e["findings"]),
    # §LXVI.7 (9.12): the open audit finding is dropped with the interface it was raised on, and the module verified
    "auditor_holds_against_old_plan": lambda r: any(e["file"] == r.rp.AUDIT_FINDING["file"] for e in r.of("CODE_AUDIT_RESET"))
    and any(e["module"] == r.rp.AUDIT_FINDING["file"] for e in r.of("SPEC_AMENDED")),
    "reviewer_finds_code_bug": lambda r: r.rp.REVIEW_CODE_BUG["where"] in r.of("THESIS_SENT_BACK")[0]["modules"],
    # the second reading judges the first one's findings: one still open, the other closed; then accepted
    "reviewer_keeps_one_open": lambda r: len(rev := r.of("THESIS_REVIEWED")) >= 3 and bool(rev[1]["closed"])
    and [f["id"] for f in rev[1]["findings"]] == [rev[0]["findings"][0]["id"]] and rev[-1]["accepted"],
    "reviewer_sends_back": lambda r: [e["accepted"] for e in r.of("THESIS_REVIEWED")][-2:] == [False, True]
    and _last_chapter(r) in r.of("THESIS_SENT_BACK")[0]["chapters"],
}

CASES = [(project, flaw) for project, spec in sorted(PROJECTS.items()) for flaw in recorded_project(spec[3]).RECORDED_FLAWS]


@pytest.mark.parametrize("project", sorted(PROJECTS))
def test_every_recorded_mistake_has_its_evidence(project: str) -> None:
    """A mistake without a check of its evidence tests nothing; evidence without a mistake checks nothing."""
    rp = recorded_project(PROJECTS[project][3])
    judged = set(rp.EVIDENCE) | (set(WHOLE_RUN) & set(rp.RECORDED_FLAWS))
    assert judged == set(rp.RECORDED_FLAWS) and not set(rp.EVIDENCE) & set(WHOLE_RUN)


@pytest.mark.parametrize("project", sorted(PROJECTS))
def test_every_mistake_changes_its_clean_answer(project: str) -> None:
    """A change that does not apply raises (`mistakes._present`); one that applies must change something."""
    rp = recorded_project(PROJECTS[project][3])
    for place, steps in rp.SEQUENCES.items():
        target = place.removeprefix("plan:").removesuffix("@redesigned")
        for flaw in (f for step in steps for f in step):
            if place.startswith("thesis.md#ch"):
                number = int(target.rpartition("#ch")[2])
                clean = {"section_title": rp.CHAPTERS[number - 1][0], "section_content": rp.CHAPTER_TEXT[number], "abstract": dict(rp.ABSTRACT)}
            elif place.startswith("plan:"):
                from adk.mocks.staged import sketch_of
                clean = sketch_of({**rp.INTERFACES, **getattr(rp, "REDESIGNED_INTERFACES", {})}[target] if place.endswith("@redesigned") else rp.INTERFACES[target])
            else:
                sources = {**rp.CODE, **rp.TESTS, **(({**getattr(rp, "REDESIGNED_CODE", {}), **getattr(rp, "REDESIGNED_TESTS", {})}) if place.endswith("@redesigned") else {})}
                clean = sources[target]
            assert rp.MISTAKES[flaw](clean) != clean, (place, flaw)


def test_the_agents_made_every_recorded_mistake(runs: Callable[[str], Run]) -> None:
    for project in sorted(PROJECTS):
        r = runs(project)
        assert r.agents.flaws_left == set() and sorted(r.agents.made) == sorted(r.rp.RECORDED_FLAWS), project


@pytest.mark.parametrize(("project", "flaw"), CASES)
def test_the_harness_caught_the_mistake(runs: Callable[[str], Run], project: str, flaw: str) -> None:
    r = runs(project)
    if flaw in WHOLE_RUN:
        assert WHOLE_RUN[flaw](r), flaw
    else:
        missing = [check for check in r.rp.EVIDENCE[flaw] if not r.holds(check)]
        assert not missing, missing


@pytest.mark.parametrize("project", sorted(PROJECTS))
def test_a_chapter_is_repaired_by_a_writer_as_that_chapters_task(runs: Callable[[str], Run], project: str) -> None:
    """A repair of a chapter targeted thesis.md and lost its chapter; aimed at the chapter, it first went to the coder
    (`_agent_for_path` read `thesis.md#ch1` as no document)."""
    repairs = []
    for call in runs(project).calls:
        payload = call["user_payload"] if isinstance(call["user_payload"], dict) else json.loads(call["user_payload"])
        task = payload.get("task") or {}
        if "_FIX" in str(task.get("task_id")) and str(task.get("target_node", "")).startswith("thesis.md"):
            repairs.append((call["agent"], task["target_node"], isinstance(payload.get("chapter"), dict)))
    assert repairs and all(agent == "seed_writer" and node.startswith("thesis.md#ch") and chapter for agent, node, chapter in repairs), repairs


@pytest.mark.parametrize("project", sorted(PROJECTS))
def test_the_run_ends_with_every_vertex_verified_and_the_real_numbers(runs: Callable[[str], Run], project: str) -> None:
    r = runs(project)
    task = r.result["tasks"][0]
    assert r.result["status"] == "COMPLETED" and task["orchestrator_status"] == "COMPLETED"
    h = load(r.sandbox / "state" / "hypergraph.json")
    assert {v: x.state for v, x in h.vertices.items() if x.state != "verified"} == {}
    with (r.out / r.task / "results" / "results.csv").open(encoding="utf-8", newline="") as handle:
        # The aggregate rows; the rows of each level of the factor (§LXXIII.7) are next to them.
        rows = {(row["method"], row["metric"]): float(row["value"]) for row in csv.DictReader(handle) if not row.get("setting")}
    assert set(rows) == r.rp.EXPECTED_ROWS
    for row, value in r.rp.EXPECTED_VALUES.items():
        assert rows[row] == pytest.approx(value, rel=1e-3), row


@pytest.mark.parametrize("project", sorted(PROJECTS))
def test_the_published_thesis_has_its_chapters_in_order_and_no_mistake_left(runs: Callable[[str], Run], project: str) -> None:
    r = runs(project)
    compiled = (r.out / r.task / "thesis" / "thesis.compiled.md").read_text(encoding="utf-8")
    headings = re.findall(r"^## (.+)$", compiled, re.M)
    assert [h for h in headings if h.startswith("Rozdział")] == [f"Rozdział {i}: {t}" for i, (t, _r) in enumerate(r.rp.CHAPTERS, 1)]
    for leftover in r.rp.LEFTOVERS:
        assert leftover not in compiled, leftover
    assert Path(r.result["tasks"][0]["artifacts"]["pdf_path"]).exists()
