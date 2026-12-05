"""Learned rules (Layer 4): a rule describes a way of working and not an incident, a pattern across tasks is needed, rules are deduplicated, fit the budget and are dropped when their category did not get rarer."""

from __future__ import annotations

from pathlib import Path

from adk.orchestrator import NeuroSymbolicOrchestrator
from adk.tools.evolution.agent_mutator import (
    _effective_rules,
    _fit_invariants,
    rule_rejection_reason,
)
from tests.support.adk_sandbox import _clone_adk_env
from tests.support.run_loop_fixtures import _evolution_with_decision

GOOD = (
    "When you use a symbol from another module, take its name and signature from the contract in the payload, "
    "because the contract is the only source of truth about neighbours."
)


def test_rules_from_the_2026_11_13_run_are_rejected() -> None:
    names = {"tictoc_game.py", "tictoc_game", "TicTacToeGame"}
    assert rule_rejection_reason("Never import TicTacToeGame from tictoc_game directly.", names, [])
    assert rule_rejection_reason("Avoid F821 by defining names before use.", names, [])
    assert rule_rejection_reason("Ensure triple-quoted docstrings are closed before code.", names, [])
    assert rule_rejection_reason("Use sys.path manipulation so imports resolve.", names, [])


def test_a_rule_teaching_to_doubt_the_plan_is_rejected_and_the_planners_rules_of_4_12_pass() -> None:
    """E4 (§LVII.5): the coder of 01 of 4.12 learned that the plan "can be inaccurate"; the plan is the contract."""
    doubt = (
        "When interacting with another module's API, read the actual source code of that module to verify parameter "
        "lists and return types before writing your implementation, because the planned interface specification can be "
        "inaccurate or the actual implementation may differ from the plan."
    )
    assert "doubt or bypass" in str(rule_rejection_reason(doubt, set(), []))
    assert rule_rejection_reason("If the tests disagree, ignore the planned interface and follow the tests.", set(), [])
    planner = (
        "When describing the outputs or metrics of an experiment or figure, explicitly verify that every declared metric "
        "is computable for every method being compared, because declaring a metric that is impossible to compute creates "
        "an unimplementable interface."
    )
    assert rule_rejection_reason(planner, set(), []) is None
    assert rule_rejection_reason("Before writing a test, read the docstring of the planned interface and test only the behaviour it promises.", set(), []) is None


def test_a_planners_rule_about_docstrings_and_a_reason_naming_the_failure_pass() -> None:
    """30.11: two rules of `plan_module` were refused for the word "docstring" (its contract, no check of the harness)
    and a rule of the coder for "…, because omitting a member causes runtime AttributeError" (§XLIX)."""
    planner = (
        "When an interface consumes objects of another module, name in the docstring only the methods that module "
        "declares, because the docstring is the contract the coder and the tester work from."
    )
    coder = (
        "When a class is used by other modules, define every method their interfaces call on it, because omitting a "
        "member causes runtime AttributeError."
    )
    assert rule_rejection_reason(planner, set(), []) is None
    assert rule_rejection_reason(coder, set(), []) is None
    assert "symptom" in str(rule_rejection_reason("When you see AttributeError, add the attribute, because tests need it.", set(), []))


def test_a_way_of_working_passes_but_its_near_copy_does_not() -> None:
    assert rule_rejection_reason(GOOD, {"tictoc_game"}, []) is None
    near_copy = GOOD.replace("take its name", "always take the name")
    assert "repeats" in str(rule_rejection_reason(near_copy, set(), [GOOD]))


_BASELINE_RULE = (
    "When a module's purpose is to integrate an existing baseline or utility, explicitly verify that `depends_on` "
    "references it and import its specific functions directly in the public interface; never design a new function "
    "signature for logic that already exists elsewhere, because re-implementation violates the constraint against "
    "redundancy and breaks the experiment's comparison contract."
)


def test_the_same_rule_in_other_words_is_rejected_a_rule_on_another_topic_is_not() -> None:
    """03 of 28.11: nine paraphrases of "use the existing baseline" entered `plan_module` (Jaccard under 0.6, §XLII.3.8)."""
    paraphrase = (
        "When a dependency already contains the implementation required by the module's purpose (e.g., an existing "
        "baseline algorithm), treat that dependency's interface as the source of truth and import its functions directly "
        "rather than designing new stubs, because comparing against or wrapping existing code requires reusing the actual "
        "implementation contract."
    )
    other_topic = (
        "When constructing logic that operates on external data structures such as CSV results or DataFrames, validate "
        "that every referenced column name exists in the source before attempting groupby or drop operations, because "
        "assuming column presence without checking leads to failures when the input format varies or is incomplete."
    )
    assert "repeats" in str(rule_rejection_reason(paraphrase, set(), [_BASELINE_RULE]))
    assert rule_rejection_reason(other_topic, set(), [_BASELINE_RULE]) is None


def test_plain_words_are_not_project_identifiers() -> None:
    """§VI.9 P3: a module named model.py or agent.py must not ban the words "model"/"agent" from rules."""
    from adk.orchestration.evolution.evolution import _looks_like_identifier

    assert not _looks_like_identifier("model") and not _looks_like_identifier("Agent")
    assert all(_looks_like_identifier(n) for n in ("q_learner", "TicTacToeGame", "game.py", "env2", "MAX_STEPS"))
    rule = "When a model module exposes an agent, keep its public API stable, because tests are written against it."
    assert rule_rejection_reason(rule, {n for n in ("model", "agent", "q_learner") if _looks_like_identifier(n)}, []) is None


def test_invariants_are_deduplicated_and_fit_the_budget() -> None:
    fitted = _fit_invariants([GOOD, GOOD + " ", *[f"When case {i} happens, do thing {i}, because reason {i}." for i in range(10)]])
    assert len(fitted) <= 6 and sum(map(len, fitted)) <= 1200
    assert len({f.strip() for f in fitted}) == len(fitted)


def test_a_rule_whose_category_did_not_get_rarer_is_dropped() -> None:
    ledger = {
        "rules": [
            {"agent": "seed_coder", "rule": "useless", "category": "pytest:AssertionError", "cycle": 2},
            {"agent": "seed_coder", "rule": "useful", "category": "F821", "cycle": 2},
        ],
        "category_log": [
            {"agent": "seed_coder", "category": "pytest:AssertionError", "cycle": c} for c in (1, 2, 3, 4, 5, 6)
        ] + [{"agent": "seed_coder", "category": "F821", "cycle": c} for c in (1, 2)],
    }
    kept, dropped = _effective_rules(["useless", "useful"], ledger, "seed_coder")
    assert kept == ["useful"]
    assert [d["rule"] for d in dropped] == ["useless"]


def test_evolution_waits_for_a_pattern_across_tasks(tmp_path: Path):
    """One task failing three times is an incident: a fast fix by the file's author (the identical error after it
    ends the fast fixes, §XIV Q3), one planner cycle, no evolution. The same category of failure in a second task is a pattern: the architect runs once, with the
    examples of both tasks, and the task gets no more than its one planner cycle (Audit IV §IV.7 pkt 6, §IV.6.3 A)."""
    adk_dir = _clone_adk_env(tmp_path)
    orch = NeuroSymbolicOrchestrator(adk_root=adk_dir, enable_layer4=True, include_docs=False, provider="mock")

    real_verify = orch._run_verification_step
    real_evolve = orch._run_evolution_step
    verifications: dict[str, int] = {}
    evolutions: list[dict] = []

    def failing_three_times_per_task(task, *args, **kwargs):
        t_id = str(task.get("task_id"))
        verifications[t_id] = n = verifications.get(t_id, 0) + 1
        if n <= 3:
            return {
                "status": "FAIL",
                "failed_task_id": t_id,
                "failed_node": task.get("target_node"),
                "failed_file": "config.py",
                "failed_agent": "seed_coder",
                # Differing timings must not make it look like a new failure.
                "supervisors": {"code_auditor": {"status": "FAIL", "issues": [
                    f"Pytest failure: FAILED test_core.py::test_value - AssertionError (0.{n}s)"
                ]}},
                "summary": "Layer 3 verification failed.",
            }
        return real_verify(task, *args, **kwargs)

    def recording_evolve(payload, *args, **kwargs):
        evolutions.append(payload)
        return real_evolve(payload, *args, **kwargs)

    orch._run_verification_step = failing_three_times_per_task
    orch._run_evolution_step = recording_evolve

    res = orch.run("Zbuduj moduł walidacji parametrów")

    actions = [c["w4_action"] for c in res.get("architecture_cycles", [])]
    # §XXVII: every task gets both author repairs (no `Q3` shortcut for a vertex of H); the first one's pattern is
    # still one task, so no evolution.
    assert actions[:3] == ["FAST_FIX", "FAST_FIX", "SKIPPED_NO_PATTERN"]
    # E1 (§LVII.5): the pattern is judged when it appears — at the first fast repair of the second task (cycle 4), not
    # once that task has used up its fast repairs; its full cycle then finds the rule already given.
    assert actions[3] == "FAST_FIX" and actions[5] == "SKIPPED_SAME_FAILURE"
    assert len(evolutions) == 1 and evolutions[0]["cycle_index"] == 4
    pattern = evolutions[0]["pattern"]
    assert pattern["category"] == "pytest:AssertionError" and pattern["occurrences"] == 2
    assert len(pattern["examples"]) == 2
    # The architect reads the pattern, not the whole report.
    assert len(evolutions[0]["validation_report"]["issues"]) <= 3


def test_rule_naming_one_incident_is_not_written_into_the_prompt(tmp_path: Path):
    orch, res = _evolution_with_decision(
        tmp_path, {"action": "MUTATE_AGENT", "agent_id": "seed_coder", "rule": "Unikaj niezgodności w zadaniu T1 na węźle v1."}
    )
    assert res["action"] == "MUTATION_SKIPPED"
    coder = (orch.agents_dir / "building" / "seed_coder.md").read_text(encoding="utf-8")
    assert "zadaniu T1" not in coder


def test_missing_rule_does_not_inject_a_filler(tmp_path: Path):
    _orch, res = _evolution_with_decision(tmp_path, {"action": "MUTATE_AGENT", "agent_id": "seed_coder"})
    assert res["action"] == "MUTATION_SKIPPED"
