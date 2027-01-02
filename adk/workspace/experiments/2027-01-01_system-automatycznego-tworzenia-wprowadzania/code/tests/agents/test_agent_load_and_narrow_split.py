"""§LXXIII.1: the system splits its agents itself. The architect sees the load of an agent (its calls, how the longer
ones fail, the cost of its rules, its sections and inputs); a split gives each child a shorter prompt and only its
inputs; a child with the role `repair` takes the repairs."""

from __future__ import annotations

import json
from pathlib import Path

from adk.orchestration.evolution.agent_load import agent_load, call_outcomes
from adk.orchestration.run.routing import _active_successor
from adk.orchestrator import NeuroSymbolicOrchestrator
from adk.tools.evolution import split_agent
from adk.tools.evolution.agent_splitter import without_sections
from tests.support.adk_sandbox import _clone_adk_env


def _call(agent: str, chars: int, task_id: str = "T1", **payload_chars: int) -> dict:
    keys = list(payload_chars) or ["task"]
    return {"event": "LLM_CALL_START", "agent": agent, "task_id": task_id, "prompt_chars": chars,
            "payload_keys": keys, "payload_chars": payload_chars or {"task": 10}}


def _rejected(agent: str) -> dict:
    return {"event": "BUILDER_ANSWER_REJECTED", "agent": agent, "error": "x"}


def test_the_load_shows_longer_calls_failing_and_the_cost_of_rules() -> None:
    events = []
    for i in range(4):  # short calls pass
        events.append(_call("seed_coder", 1000 + i, task_id=f"T{i}"))
    for i in range(4):  # long calls fail; a repair is a call answering a refusal
        events.append(_call("seed_coder", 9000 + i, task_id=f"T{i}_FIX1", previous_rejected_answer=5000, task=10))
        events.append(_rejected("seed_coder"))
        events.append(_call("seed_tester", 500))
        events.append(_rejected("seed_tester"))  # another agent's refusal is not the coder's
    prompt = "# ROLE\n## INPUTS\nabc\n## 1. RULES\nxyz\n## LEARNED RULES AND CONSTRAINTS\n- r1\n"

    load = agent_load(events, "seed_coder", prompt, ["When a, b, because c."])

    assert load["calls"] == 8 and load["failed_share"] == 0.5
    assert load["failed_share_shorter_half"] == 0.0 and load["failed_share_longer_half"] == 1.0
    assert load["failed_share_by_mode"] == {"write": 0.0, "repair": 1.0}
    assert load["learned_rules"] == 1 and load["learned_rules_chars"] == len("When a, b, because c.")
    assert [s["heading"] for s in load["instruction_sections"]] == ["INPUTS", "1. RULES"]
    assert next(iter(load["inputs"])) == "previous_rejected_answer"  # the largest input first
    assert [c["failed"] for c in call_outcomes(events, "seed_tester")] == [True] * 4
    assert agent_load([], "seed_coder", prompt, []) == {}


def test_without_sections_keeps_learned_rules_and_the_answer_format() -> None:
    text = "# ROLE\n## A\na\n### A1\na1\n## B\n```json\n{}\n```\n## LEARNED RULES AND CONSTRAINTS\n- r\n"
    cut, dropped = without_sections(text, ["A", "LEARNED RULES AND CONSTRAINTS"])
    assert dropped == ["A"]
    assert "## A\n" not in cut and "a1" not in cut and "## B" in cut and "- r" in cut
    assert "```json" in without_sections(text, ["B"])[0]  # the only answer format is never cut


def test_a_split_child_reads_a_shorter_prompt_and_only_its_inputs(tmp_path: Path) -> None:
    adk_dir = _clone_adk_env(tmp_path)
    reg_path = adk_dir / "state" / "agent_registry.json"
    res = split_agent(
        agent_id="seed_coder", sub_specializations=("module_coder", "repairer"),
        registry_path=reg_path, agents_root=adk_dir / "agents",
        roles={"module_coder": ["module", "experiment"], "repairer": ["repair"]},
        inputs={"module_coder": ["contract"]}, drop_sections={"module_coder": ["1. ENGINEERING & ACADEMIC CODE RULES"]},
    )
    child = "seed_coder_module_coder"
    assert res["children"][child]["prompt_chars"] < res["parent_prompt_chars"]
    agents = json.loads(reg_path.read_text(encoding="utf-8"))["agents"]
    assert agents[child]["inputs"] == ["contract"]

    orch = NeuroSymbolicOrchestrator(adk_root=adk_dir, enable_layer4=False, provider="mock")
    payload = {"task": "t", "target_file": "a.py", "contract": "c", "papers": "p" * 100}
    assert orch._inputs_of(child, payload) == {"task": "t", "target_file": "a.py", "contract": "c"}
    assert orch._inputs_of("seed_coder_repairer", payload) == payload  # a child that names no inputs reads all

    # a write goes to the writing child, a repair (of either) to the repair child
    assert _active_successor(agents, "seed_coder", "module") == child
    assert _active_successor(agents, "seed_coder", "module", mode="repair") == "seed_coder_repairer"
    assert _active_successor(agents, child, "module", mode="repair") == "seed_coder_repairer"
    assert _active_successor(agents, "seed_coder", "test") == child  # never the repair-only child for a write


def test_the_architect_gets_the_load_and_a_loaded_agent_is_split(tmp_path: Path) -> None:
    from adk.mocks.agents import SimulatedAgents
    from adk.mocks.scenarios import SCENARIOS

    adk_dir = _clone_adk_env(tmp_path)
    orch = NeuroSymbolicOrchestrator(adk_root=adk_dir, provider="mock")
    events = [_call("seed_coder", 1000 + i) for i in range(3)]
    for i in range(3):
        events += [_call("seed_coder", 9000 + i, contract=900, papers=4000), _rejected("seed_coder")]
    orch.logger.events_path.parent.mkdir(parents=True, exist_ok=True)
    orch.logger.events_path.write_text("".join(json.dumps(e) + "\n" for e in events), encoding="utf-8")

    seen: dict = {}

    def architect(*args, **_kwargs):
        seen.update(args[1])
        return {"status": "ok", "output": SimulatedAgents(SCENARIOS["default"])._architect(args[1])}

    orch._call_agent = architect
    result = orch._run_evolution_step({"failed_agent": "seed_coder", "pattern": {"category": "harness", "role_record": {"module": {}}}})

    assert seen["load"]["failed_share_longer_half"] == 1.0
    children = result["details"]["created_agents"]
    agents = json.loads(orch.registry_path.read_text(encoding="utf-8"))["agents"]
    assert sorted(agents[c]["roles"] for c in children) == [["module"], ["repair"]]
    assert orch._resolve_active_agent("seed_coder", role="module", mode="repair") == "seed_coder_repairer"
