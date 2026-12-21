"""Resuming a run from the state of an earlier one: what is verified is not built again."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from adk.benchmarks.resume import ResumeSourceError, restore_run_state, stage_source
from adk.core.models import read_json_state
from adk.orchestrator import NeuroSymbolicOrchestrator
from tests.support.resume_sandbox import _sandbox, small_result_folder

# The result folder is built by `small_result_folder` (code/, thesis/, evolved_adk/): the committed ones are replaced by every benchmark run.


def test_a_result_folder_is_unbundled_into_the_flat_workspace(tmp_path: Path):
    root = _sandbox(tmp_path)
    restored = restore_run_state(stage_source(small_result_folder(tmp_path)), root)
    ws = root / "workspace"
    assert restored["kind"] == "result"
    assert (ws / "src" / "mod_a.py").is_file() and (ws / "tests" / "test_mod_a.py").is_file()
    assert (ws / "thesis.md").is_file()
    assert not (ws / "thesis.pdf").exists() and not (ws / "logs").exists()  # rendered or per-run: not restored
    assert read_json_state(root / "state" / "task_queue.json")  # the queue came with it
    assert read_json_state(root / "state" / "hitl_flag.json")["active"] is False  # the flag of the run did not


def test_the_papers_and_the_abstract_left_at_the_top_of_a_result_folder_come_back(tmp_path: Path):
    """§LVI P6, 02 of 4.12: `literature.json` stayed behind, the resumed run had no citation keys, and the review asked
    for citations five rounds in a row."""
    source = small_result_folder(tmp_path)
    (source / "literature.json").write_text('[{"key": "smith2020", "title": "T"}]', encoding="utf-8")
    (source / "abstract.json").write_text('{"pl": "Streszczenie."}', encoding="utf-8")
    root = _sandbox(tmp_path)

    restore_run_state(stage_source(source), root)

    assert "smith2020" in (root / "workspace" / "literature.json").read_text(encoding="utf-8")
    assert (root / "workspace" / "abstract.json").is_file()


def test_every_restored_entry_of_the_bundle_manifest_survives_packing_and_unbundling(tmp_path: Path):
    """F8 (§LVII.6): packing and resuming read one table, so a workspace file is either restored or knowingly left."""
    from adk.benchmarks.resume import _unbundle
    from adk.tools.building.output_bundle import BUNDLE_MANIFEST, organize_benchmark_output_bundle

    run = tmp_path / "run"
    files = {"src/mod.py": "X = 1\n", "thesis_plodz.cls": "% class\n"}
    for workspace_rel, _bundle_rel, _restored in BUNDLE_MANIFEST:
        files[f"{workspace_rel}/fig.png" if workspace_rel == "figures" else workspace_rel] = f"{workspace_rel}\n"
    for rel, text in files.items():
        (run / rel).parent.mkdir(parents=True, exist_ok=True)
        (run / rel).write_text(text, encoding="utf-8")
    organize_benchmark_output_bundle(run)
    back = tmp_path / "back"
    back.mkdir()
    _unbundle(run, back)

    left = {w for w, _b, restored in BUNDLE_MANIFEST if not restored}
    expected = {rel for rel in files if rel not in left}
    assert {p.relative_to(back).as_posix() for p in back.rglob("*") if p.is_file()} == expected
    assert all((back / rel).read_text(encoding="utf-8") == files[rel] for rel in expected)


def test_a_sandbox_is_staged_before_it_can_be_wiped(tmp_path: Path):
    root = _sandbox(tmp_path)
    restore_run_state(stage_source(small_result_folder(tmp_path)), root)
    (root / "workspace" / "logs").mkdir()
    (root / "workspace" / "logs" / "events.jsonl").write_text("x", encoding="utf-8")
    staged = stage_source(root)
    shutil.rmtree(root)  # what `_prepare_evolved_adk_sandbox(reset=True)` does to it
    assert (staged / "workspace" / "src" / "mod_a.py").is_file()
    assert not (staged / "workspace" / "logs").exists()
    assert (staged / "history" / "events.jsonl").read_text(encoding="utf-8") == "x"  # the whole history, apart


def test_the_whole_history_of_a_finished_run_comes_along(tmp_path: Path):
    from adk.core.llm_trace import continue_llm_steps_after, get_llm_telemetry, reset_llm_telemetry, start_call

    source = small_result_folder(tmp_path)
    (source / "logs" / "snapshots").mkdir(parents=True)
    (source / "logs" / "snapshots" / "001_T1.zip").write_bytes(b"")
    (source / "logs" / "events.jsonl").write_text(
        '{"event": "LLM_CALL_START", "step": 7}\n{"event": "RUN_END", "status": "STOPPED"}\n', encoding="utf-8")
    root = _sandbox(tmp_path)
    restored = restore_run_state(stage_source(source), root)
    logs = root / "workspace" / "logs"
    assert restored["last_step"] == 7 and (logs / "snapshots" / "001_T1.zip").is_file()
    assert (logs / "events.jsonl").read_text(encoding="utf-8").endswith('"STOPPED"}\n')
    reset_llm_telemetry()
    continue_llm_steps_after(restored["last_step"])
    call = start_call(agent_md="a.md", agent="a", provider="mock", model_name="m", model_tier="SML", system_prompt="",
                      user_payload={}, combined_prompt="")
    assert call.step == 8 and get_llm_telemetry()["calls_count"] == 1
    reset_llm_telemetry()


def test_a_folder_without_state_is_not_a_run(tmp_path: Path):
    with pytest.raises(ResumeSourceError):
        stage_source(tmp_path)


def test_resume_keeps_verified_work_and_reopens_the_rest(tmp_path: Path):
    root = _sandbox(tmp_path)
    restore_run_state(stage_source(small_result_folder(tmp_path)), root)
    orch = NeuroSymbolicOrchestrator(adk_root=root, provider="mock")
    before = {t["task_id"]: t["status"] for t in read_json_state(root / "state" / "task_queue.json")}
    planned = orch._resume_phase()
    tasks = {t["task_id"]: t for t in planned["tasks"]}
    h = orch._project_h()
    assert not any(t["status"] == "IN_PROGRESS" for t in tasks.values())
    for task_id, status in before.items():
        vertex = orch._task_vertex(tasks[task_id])
        if status == "DONE" and vertex and h.vertices[vertex].state == "verified":
            assert tasks[task_id]["status"] == "DONE"  # not built twice
    assert all(v.attempts == 0 for v in h.vertices.values() if v.state != "verified")


def test_a_resume_puts_the_authors_code_and_files_its_source_lacks_into_h(tmp_path: Path):
    """21.12: the author's files left the files tab and the graph after resumes. A resume skips planning, which adds
    them, and the auditor's record was in no snapshot, so a source without them in H never got them back."""
    from adk.orchestration.planning.author_files import AUTHOR_FILES
    from adk.orchestration.run.snapshots import STATE_FILES

    root = _sandbox(tmp_path)
    restore_run_state(stage_source(small_result_folder(tmp_path)), root)
    (root / "workspace" / "legacy").mkdir()
    (root / "workspace" / "legacy" / "tool.py").write_text("def run() -> int:\n    return 1\n", encoding="utf-8")
    (root / "state" / AUTHOR_FILES).write_text('{"items": {"config.yaml": {"role": "parameters", "summary": "S."}}}', encoding="utf-8")
    orch = NeuroSymbolicOrchestrator(adk_root=root, provider="mock")

    orch._resume_phase()

    edges = orch._project_h().edges
    assert edges["I:legacy/tool.py"].spec["existing"] is True
    assert edges["I:config.yaml"].spec["existing"] is True
    assert AUTHOR_FILES in STATE_FILES  # kept by every snapshot and restored with the state


def test_resume_without_state_stops_instead_of_planning(tmp_path: Path):
    root = _sandbox(tmp_path)
    orch = NeuroSymbolicOrchestrator(adk_root=root, provider="mock")
    assert orch._resume_phase()["stop"]["status"] == "RESUME_FAILED"


def test_rounds_of_a_resumed_run_go_on_past_the_tasks_in_its_queue():
    from adk.orchestration.recovery.replan import next_round

    queue = [{"task_id": "T1"}, {"task_id": "R1_3"}, {"task_id": "R5_1"}, {"task_id": "D2_1"}, {"task_id": "R12_2_FIX1"}]
    assert next_round(queue, "R") == 13  # not R1 again after the resume
    assert next_round(queue, "D") == 3
    assert next_round([{"task_id": "T1"}], "R") == 1
