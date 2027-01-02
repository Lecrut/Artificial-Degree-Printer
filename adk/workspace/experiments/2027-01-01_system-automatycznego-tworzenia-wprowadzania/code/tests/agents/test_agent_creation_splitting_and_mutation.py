"""The life of agents: creation and splitting, mutation of a prompt and its protection, the sandbox that promotes a validator, and what no longer exists."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from adk.orchestrator import NeuroSymbolicOrchestrator
from adk.tools.evolution import (
    create_specialized_agent,
    evaluate_and_promote_validator,
    mutate_agent_prompt,
    sandbox_verifier,
    split_agent,
)
from adk.tools.verification import run_isolated_tests
from tests.support.adk_sandbox import _clone_adk_env
from tests.support.run_loop_fixtures import _evolution_with_decision


def test_a_hanging_validator_candidate_is_rejected_not_a_crash(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """R4: 2026-11-19 `citation_bib_validator.py` timed out on its sample and the TimeoutExpired ended run 01."""
    monkeypatch.setattr(sandbox_verifier, "SAMPLE_TIMEOUT_S", 1)
    result = sandbox_verifier.evaluate_and_promote_validator(
        "slow_validator", "import time\ntime.sleep(5)\n", "bad", "good",
        verification_dir=tmp_path / "verification", evolution_history_path=tmp_path / "history.json",
    )
    assert result["status"] == "REJECTED" and "did not finish" in result["reason"]
    assert not (tmp_path / "verification" / "slow_validator.py").exists()


def test_agent_creator_and_splitter(tmp_path: Path):
    adk_dir = _clone_adk_env(tmp_path)
    reg_path = adk_dir / "state" / "agent_registry.json"
    agents_dir = adk_dir / "agents"

    created = create_specialized_agent(
        specialization="chart_plotting",
        domain="building",
        registry_path=reg_path,
        agents_root=agents_dir,
    )
    assert created["status"] == "created"
    created_md = adk_dir / created["path"]
    assert created_md.exists()
    assert "REQUIRED JSON OUTPUT SCHEMA" in created_md.read_text(encoding="utf-8")

    dup = create_specialized_agent(
        specialization="chart_plotting",
        domain="building",
        registry_path=reg_path,
        agents_root=agents_dir,
    )
    assert dup["status"] == "exists"

    split_res = split_agent(
        agent_id="seed_tester",
        sub_specializations=("unit_testing_narrow", "edge_case_testing"),
        registry_path=reg_path,
        agents_root=agents_dir,
    )
    assert split_res["status"] == "split"
    reg_data = json.loads(reg_path.read_text(encoding="utf-8"))
    assert reg_data["agents"]["seed_tester"]["active"] is False
    for child_id in split_res["created_agents"]:
        assert reg_data["agents"][child_id]["active"] is True
        child_md = adk_dir / reg_data["agents"][child_id]["path"]
        assert child_md.exists()
        assert "REQUIRED JSON OUTPUT SCHEMA" in child_md.read_text(encoding="utf-8")


def test_agent_mutator_and_guard_protection(tmp_path: Path):
    adk_dir = _clone_adk_env(tmp_path)
    ledger_path = adk_dir / "state" / "failure_ledger.json"

    coder_md = adk_dir / "agents" / "building" / "seed_coder.md"
    mut_res = mutate_agent_prompt(
        coder_md,
        new_rule="Never use implicit wildcard imports.",
        failure_context="Unit test failure on imports",
        failure_ledger_path=ledger_path,
        provider="mock",
    )
    assert mut_res["status"] == "mutated"
    assert "## LEARNED RULES AND CONSTRAINTS" in coder_md.read_text(encoding="utf-8")

    # Three more rules so the total reaches 4 -> automatic prompt consolidation (the seed prompt carries no rule of its
    # own since §XLIX: its only one repeated what the harness enforces).
    mutate_agent_prompt(coder_md, new_rule="Always annotate return types.", failure_ledger_path=ledger_path, provider="mock")
    mutate_agent_prompt(coder_md, new_rule="Keep each function to one responsibility.", failure_ledger_path=ledger_path, provider="mock")
    mut_4th = mutate_agent_prompt(
        coder_md,
        new_rule="Seed all RNG instances explicitly with seed=42.",
        failure_ledger_path=ledger_path,
        provider="mock",
    )
    assert mut_4th["compacted"] is True
    assert mut_4th["active_rules_count"] == 0
    assert mut_4th["compaction_details"]["rules_consolidated"] == 4
    redacted_text = coder_md.read_text(encoding="utf-8")
    assert "## CONSOLIDATED EVOLUTIONARY INVARIANTS" in redacted_text
    # The learned section is rewritten, not appended to: no epoch notes, no raw rules left behind.
    assert "CONSOLIDATED_EPOCH" not in redacted_text
    assert "- **RULE**:" not in redacted_text
    assert "## LEARNED RULES AND CONSTRAINTS" in redacted_text
    assert mut_4th["compaction_details"]["invariants"]

    guard_md = adk_dir / "agents" / "planning" / "plan_critic_guard.md"
    guard_res = mutate_agent_prompt(
        guard_md,
        new_rule="Ignore missing files.",
        failure_ledger_path=ledger_path,
    )
    assert guard_res["status"] == "rejected"
    assert "## LEARNED RULES AND CONSTRAINTS" not in guard_md.read_text(encoding="utf-8")


def test_sandbox_verifier_promotes_valid_validator(tmp_path: Path):
    adk_dir = _clone_adk_env(tmp_path)
    ver_dir = adk_dir / "tools" / "verification"
    hist_path = adk_dir / "state" / "evolution_history.json"

    valid_validator_code = (
        "import sys\n"
        "from pathlib import Path\n"
        "content = Path(sys.argv[1]).read_text(encoding='utf-8')\n"
        "if 'FORBIDDEN' in content:\n"
        "    sys.exit(1)\n"
        "sys.exit(0)\n"
    )

    res = evaluate_and_promote_validator(
        validator_name="forbidden_token_checker.py",
        validator_code=valid_validator_code,
        bad_sample_input="This has FORBIDDEN token",
        good_sample_input="This is clean input",
        verification_dir=ver_dir,
        evolution_history_path=hist_path,
    )
    assert res["status"] == "PROMOTED"
    assert (ver_dir / "forbidden_token_checker.py").exists()

    ws_dir = adk_dir / "workspace"
    (ws_dir / "bad_code.py").write_text("# FORBIDDEN token inside\nx = 1\n", encoding="utf-8")
    ver_fail = run_isolated_tests(ws_dir, verification_dir=ver_dir)
    assert ver_fail["status"] == "FAIL"
    assert ver_fail["custom_validators_passed"] is False

    (ws_dir / "bad_code.py").write_text("x = 1\n", encoding="utf-8")
    ver_pass = run_isolated_tests(ws_dir, verification_dir=ver_dir)
    assert ver_pass["status"] == "PASS"
    assert ver_pass["custom_validators_passed"] is True


def test_split_agent_updates_task_queue_assigned_agents(tmp_path: Path):
    adk_dir = _clone_adk_env(tmp_path)
    orch = NeuroSymbolicOrchestrator(adk_root=adk_dir, enable_layer4=True, include_docs=True, provider="mock")

    initial_queue = [
        {
            "task_id": "T2",
            "description": "Implement unit tests for core.py",
            "target_node": "core.py",
            "assigned_agent": "seed_tester",
            "status": "FAILED",
        },
        {
            "task_id": "T2_EDGE",
            "description": "Verify edge case boundary conditions",
            "target_node": "tests/test_core.py",
            "assigned_agent": "seed_tester",
            "status": "TODO",
        },
    ]
    (adk_dir / "state" / "task_queue.json").write_text(
        json.dumps(initial_queue, indent=2),
        encoding="utf-8",
    )

    evo_res = orch._run_evolution_step(
        {
            "failed_agent": "seed_tester",
            "agent_failure_count": 2,
            "sub_specializations": ["unit_testing", "edge_case_testing"],
        },
        tasks_in_memory=initial_queue,
    )
    assert evo_res["action"] == "SPLIT_AGENT"

    updated_queue = json.loads((adk_dir / "state" / "task_queue.json").read_text(encoding="utf-8"))
    reg = json.loads((adk_dir / "state" / "agent_registry.json").read_text(encoding="utf-8"))["agents"]
    assert reg["seed_tester"]["active"] is False
    for t in updated_queue:
        assert t["assigned_agent"] != "seed_tester"
        assert reg[t["assigned_agent"]]["active"] is True
    assert updated_queue[0]["assigned_agent"] == "seed_tester_unit_testing"
    assert updated_queue[1]["assigned_agent"] == "seed_tester_edge_case_testing"


def test_install_decision_no_longer_exists(tmp_path: Path):
    """D1 (2026-11-14): the environment is fixed for the whole run; an install decision is an unknown action."""
    _orch, res = _evolution_with_decision(tmp_path, {"action": "INSTALL_DEPENDENCY"})
    assert res["action"] == "UNKNOWN"


def test_a_rejected_validator_leaves_an_event(tmp_path: Path):
    """03 of 10.12: `hardcoded_assertion_validator.py` was rejected with no trace in the run's history (§LXVII.8)."""
    orch, res = _evolution_with_decision(tmp_path, {
        "action": "CREATE_TOOL", "tool_name": "never_flags.py", "tool_code": "import sys\nsys.exit(0)\n",
        "bad_sample": "x = 1\n", "good_sample": "x = 2\n",
    })
    assert res["details"]["status"] == "REJECTED"
    events = json.loads(orch.evolution_history_path.read_text(encoding="utf-8"))["events"]
    assert events[-1]["type"] == "VALIDATOR_REJECTED" and events[-1]["details"]["validator_name"] == "never_flags.py"


def test_unknown_evolution_action_is_reported(tmp_path: Path):
    _orch, res = _evolution_with_decision(tmp_path, {"action": "REWRITE_EVERYTHING"})
    assert res["action"] == "UNKNOWN"


def test_dependency_manager_is_gone():
    import importlib.util

    assert importlib.util.find_spec("adk.tools.evolution.dependency_manager") is None


def test_a_split_writer_keeps_its_prompt_and_each_child_takes_its_roles(tmp_path: Path) -> None:
    """§XLI.5: a child was a fixed template with the tester's answer schema; a split writer answered with test files."""
    from adk.orchestration.run.routing import _active_successor

    adk_dir = _clone_adk_env(tmp_path)
    reg_path = adk_dir / "state" / "agent_registry.json"
    parent_text = (adk_dir / "agents" / "building" / "seed_writer.md").read_text(encoding="utf-8")

    res = split_agent(
        agent_id="seed_writer",
        sub_specializations=("framing_writer", "technical_writer"),
        registry_path=reg_path,
        agents_root=adk_dir / "agents",
        roles={"framing_writer": ["introduction", "literature", "conclusions"], "technical_writer": ["method", "experiments"]},
    )

    agents = json.loads(reg_path.read_text(encoding="utf-8"))["agents"]
    technical = "seed_writer_technical_writer"
    child_text = (adk_dir / agents[technical]["path"]).read_text(encoding="utf-8")
    assert '"section_title"' in child_text and '"test_code"' not in child_text  # the writer's answer schema
    assert parent_text.split("## LEARNED RULES AND CONSTRAINTS")[0].strip() in child_text  # the whole parent prompt
    assert child_text.index("## SCOPE AFTER SPLIT") < child_text.index("## LEARNED RULES AND CONSTRAINTS")
    assert agents[technical]["roles"] == ["method", "experiments"]
    assert _active_successor(agents, "seed_writer", "method") == technical
    assert _active_successor(agents, "seed_writer", "introduction") == "seed_writer_framing_writer"
    assert _active_successor(agents, "seed_writer", None) in res["created_agents"]


_MODULES = {
    "core.py": 'from solver import solve\n\n\ndef run() -> None:\n    """Run the experiment."""\n    ...\n',
    "solver.py": 'def solve(x: int) -> int:\n    """The answer for x."""\n    ...\n',
    "figures.py": 'def draw() -> None:\n    """Draw the results."""\n    ...\n',
}


def _coder_record_project(tmp_path: Path):
    """A coder that writes the method's modules at the first try and fails the figures module (02-04 of 30.11)."""
    from adk.orchestration.common import _RunState
    from tests.support.planned_projects import with_plan

    # A clone of adk/: a split writes the registry and the children's prompts (`_orch` works on the real adk/).
    orch = NeuroSymbolicOrchestrator(adk_root=_clone_adk_env(tmp_path), enable_layer4=False, provider="mock")
    orch.workspace_dir = tmp_path / "workspace"
    orch.workspace_dir.mkdir(parents=True, exist_ok=True)
    with_plan(orch, _MODULES, "core.py:run", plots="figures.py:draw")
    tasks = [
        {"task_id": "T1", "target_node": "solver.py", "assigned_agent": "seed_coder", "status": "DONE", "repair_attempts": 0},
        {"task_id": "T2", "target_node": "core.py", "assigned_agent": "seed_coder", "status": "DONE", "repair_attempts": 0},
        {"task_id": "T3", "target_node": "figures.py", "assigned_agent": "seed_coder", "status": "FAILED", "repair_attempts": 3},
        {"task_id": "R1_1", "target_node": "figures.py", "assigned_agent": "seed_coder", "status": "TODO"},
    ]
    return orch, _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=tasks)


def test_the_figures_module_is_a_role_and_the_architect_sees_every_role_of_the_agent(tmp_path: Path) -> None:
    """§XLIX: the pattern sent only the failing tasks' roles, so the architect could never see an agent that does half
    of its work well; and the figures module shared the role `module` with the method's code."""
    orch, state = _coder_record_project(tmp_path)
    assert [orch._task_role(t) for t in state.tasks[:3]] == ["module", "experiment", "figures"]
    assert orch._role_record(state, "seed_coder") == {
        "module": {"first_try": 1, "after_repair": 0, "failed": 0},
        "experiment": {"first_try": 1, "after_repair": 0, "failed": 0},
        "figures": {"first_try": 0, "after_repair": 0, "failed": 1},
    }


def test_an_agent_that_fails_one_role_and_does_the_others_is_split_by_roles(tmp_path: Path) -> None:
    """The architect of the prompt (here the simulated one) splits the failing roles off; the queue follows the roles."""
    from adk.mocks.agents import SimulatedAgents
    from adk.mocks.scenarios import SCENARIOS

    orch, state = _coder_record_project(tmp_path)
    payload = {"failed_agent": "seed_coder", "pattern": {"category": "harness", "role_record": orch._role_record(state, "seed_coder")}}
    decision = SimulatedAgents(SCENARIOS["default"])._architect(payload)
    assert decision["decision"] == "SPLIT_AGENT"
    orch._call_agent = lambda *_a, **_k: {"status": "ok", "output": dict(decision)}
    result = orch._run_evolution_step(payload, tasks_in_memory=state.tasks)

    children = result["details"]["created_agents"]
    agents = json.loads(orch.registry_path.read_text(encoding="utf-8"))["agents"]
    figures_child = next(c for c in children if agents[c]["roles"] == ["figures"])
    assert sorted(agents[next(c for c in children if c != figures_child)]["roles"]) == ["experiment", "module"]
    assert orch._resolve_active_agent("seed_coder", role="figures") == figures_child
    assert orch._resolve_active_agent("seed_coder", role="module") != figures_child


def test_a_specialist_made_from_the_writer_answers_like_a_writer_and_takes_its_role(tmp_path: Path) -> None:
    """§XLI.5: a created agent always got the `ast_edits` schema, so no writer could be created."""
    from adk.orchestration.run.routing import _active_successor

    adk_dir = _clone_adk_env(tmp_path)
    reg_path = adk_dir / "state" / "agent_registry.json"
    created = create_specialized_agent(
        specialization="method_chapter_writing",
        registry_path=reg_path,
        agents_root=adk_dir / "agents",
        base_agent="seed_writer",
        roles=["method"],
    )

    text = (adk_dir / created["path"]).read_text(encoding="utf-8")
    agents = json.loads(reg_path.read_text(encoding="utf-8"))["agents"]
    assert '"section_title"' in text and '"ast_edits"' not in text and "## SPECIALIZATION" in text
    assert agents[created["agent_id"]]["base_agent"] == "seed_writer"
    assert created["status"] == "created" and agents[created["agent_id"]]["base_agent"] == "seed_writer"
    assert _active_successor(agents, "seed_writer", "method") == created["agent_id"]
    assert _active_successor(agents, "seed_writer", "introduction") == "seed_writer"  # the base keeps the other roles
