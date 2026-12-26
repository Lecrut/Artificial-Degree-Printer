from __future__ import annotations

import os
import threading
from pathlib import Path
from typing import Any, Callable

from adk.core.workspace_files import BLUEPRINT_FILE
from adk.orchestration import agent_texts as texts
from adk.core.connection import LLMConnectionManager
from adk.core.human import AuthorChannel
from adk.core.llm import call_agent
from adk.core.logger import get_process_logger
from adk.core.models import read_json_state, write_json_state
from adk.core.queue_edits import clear_edits
from adk.tools.evolution.agent_splitter import ESSENTIAL_INPUTS
from adk.tools.planning import (
    select_model_tier,
)
from adk.orchestration.common import (
    _fit_items,
    THESIS_FILE,
    _declared_vs_measured_metrics,
    _RunState,
    MaterializationError,
)
from adk.orchestration.verification.failure_kinds import _issue_signature, _collect_report_issues
from adk.orchestration.run.gates import GatesMixin
from adk.orchestration.run.routing import RoutingMixin
from adk.orchestration.building.builder import BuildingMixin
from adk.orchestration.building.context import ContextMixin
from adk.orchestration.building.experiment_design import ExperimentDesignMixin
from adk.orchestration.planning.change import PlanChangeMixin
from adk.orchestration.building.write_gate import WriteGateMixin
from adk.orchestration.verification.step import VerificationMixin
from adk.orchestration.verification.factual_audit import FactualAuditMixin
from adk.orchestration.recovery.replan import FragmentReplanMixin
from adk.orchestration.recovery.implementation_audit import ImplementationAuditMixin
from adk.orchestration.planning.author_code import AuthorCodeMixin
from adk.orchestration.planning.author_files import AuthorFilesMixin
from adk.orchestration.recovery.redesign import RedesignMixin
from adk.orchestration.evolution.evolution import EvolutionMixin
from adk.orchestration.planning.literature import LiteratureStageMixin
from adk.orchestration.planning.phase import PlanningMixin
from adk.orchestration.planning.spec import PlanSpecMixin
from adk.orchestration.evolution.critic_evolution import PlanEvolutionMixin
from adk.orchestration.planning.stages import PlanStagesMixin
from adk.orchestration.run.schedule import SchedulerMixin
from adk.orchestration.run.author_edits import AuthorEditsMixin
from adk.orchestration.run.author_requests import GUIDANCE_FILE, AuthorRequestsMixin
from adk.orchestration.run.parallel import ParallelMixin, parallel_limit
from adk.orchestration.run.pause import PauseMixin, clear_pause
from adk.orchestration.building.spec_gate import SpecGateMixin
from adk.orchestration.recovery.generations import RecoveryMixin
from adk.orchestration.run.resume import ResumeMixin
from adk.orchestration.run.snapshots import PROMPT_FILE, SnapshotMixin
from adk.orchestration.recovery.repair import RepairMixin
from adk.orchestration.verification.thesis_review import ThesisReviewMixin

__all__ = [
    "NeuroSymbolicOrchestrator",
    "_issue_signature",
    "_collect_report_issues",
    "_fit_items",
    "_declared_vs_measured_metrics",
    "MaterializationError",
]


class NeuroSymbolicOrchestrator(
    PlanningMixin,
    BuildingMixin,
    ContextMixin,
    WriteGateMixin,
    VerificationMixin,
    FactualAuditMixin,
    RepairMixin,
    EvolutionMixin,
    RecoveryMixin,
    FragmentReplanMixin,
    ImplementationAuditMixin,
    AuthorCodeMixin,
    AuthorFilesMixin,
    RedesignMixin,
    RoutingMixin,
    ParallelMixin,
    PauseMixin,
    GatesMixin,
    PlanSpecMixin,
    PlanStagesMixin,
    LiteratureStageMixin,
    PlanEvolutionMixin,
    PlanChangeMixin,
    SpecGateMixin,
    ExperimentDesignMixin,
    SchedulerMixin,
    AuthorEditsMixin,
    AuthorRequestsMixin,
    ResumeMixin,
    SnapshotMixin,
    ThesisReviewMixin,
):
    """Main control loop for the Python-only Neuro-Symbolic Harness.

    The run loop lives here; each layer is a mixin in adk/orchestration/."""

    def __init__(
        self,
        adk_root: str | Path | None = None,
        enable_layer4: bool = True,
        include_docs: bool = True,
        provider: str | None = None,
        max_replan_retries: int = 5,
        interactive_gates: bool = False,
        gate_approval_callback: Callable[[str, dict[str, Any]], bool] | None = None,
        ask_author: AuthorChannel | None = None,
    ) -> None:
        self.adk_root = Path(adk_root) if adk_root else Path(__file__).resolve().parent
        self.state_dir = self.adk_root / "state"
        self.agents_dir = self.adk_root / "agents"
        self.workspace_dir = self.adk_root / "workspace"
        self.enable_layer4 = enable_layer4
        self.include_docs = include_docs
        conn = LLMConnectionManager(provider=provider)
        self.provider = conn.resolve_provider()
        self.max_replan_retries = max_replan_retries
        self.interactive_gates = interactive_gates
        self.gate_approval_callback = gate_approval_callback
        # Who answers the author's questions during a run (the research direction, a contradiction the architect finds):
        # `(question, options, asked_by, context) -> option`; None when nobody does (a benchmark without the viewer).
        self.ask_author = ask_author
        self.current_user_prompt: str = ""
        self.logger = get_process_logger()

        self.task_queue_path = self.state_dir / "task_queue.json"
        self.registry_path = self.state_dir / "agent_registry.json"
        self.validation_report_path = self.state_dir / "validation_report.json"
        self.failure_ledger_path = self.state_dir / "failure_ledger.json"
        self.evolution_history_path = self.state_dir / "evolution_history.json"
        self.hitl_flag_path = self.state_dir / "hitl_flag.json"
        self.blueprint_path = self.state_dir / BLUEPRINT_FILE
        # The project hypergraph (Audit VI §VII.12): the specification every task builds on, set by the plan.
        self.hypergraph = None
        self._last_experiment_error = ""
        # Files written since the last verification: together with the task's node they are its verification scope.
        self._written_since_verification: set[str] = set()
        # Blocking findings of the planning critics and the planners already evolved from them (plan_evolution).
        self._critic_log: list[dict[str, Any]] = []
        self._critic_cursor: dict[str, int] = {}  # per planner: where in `_critic_log` its unlearned findings start

        # At most `HARNESS_PARALLEL` model calls, and as many tasks written ahead, at once (§LXXXII).
        self._call_slots, self._lanes = (threading.Semaphore(parallel_limit()) for _ in range(2))

    def _call_agent(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        """The single seam through which every part of the orchestrator calls a model (tests patch `call_agent`). An
        agent made by a split reads only the inputs it was given (`inputs` in the registry, §LXXIII)."""
        if len(args) < 4:
            kwargs.setdefault("provider", self.provider)
        if len(args) >= 2 and isinstance(args[1], dict):
            args = (args[0], self._inputs_of(Path(args[0]).stem, args[1]), *args[2:])
        return self._answered(*args[:2], kwargs.get("model_tier"), lambda: call_agent(*args, **kwargs))

    def _inputs_of(self, agent: str, payload: dict[str, Any]) -> dict[str, Any]:
        """`payload` narrowed to the agent's declared `inputs`, plus what no task can do without."""
        if not self.registry_path.exists():
            return payload
        inputs = (read_json_state(self.registry_path).get("agents", {}).get(agent) or {}).get("inputs")
        if not inputs:
            return payload
        return {k: v for k, v in payload.items() if k in inputs or k in ESSENTIAL_INPUTS}

    def _set_user_prompt(self, prompt: str) -> None:
        """The topic every later agent reads, kept in `state/` so a resumed run has the author's answers too."""
        self.current_user_prompt = prompt
        (self.state_dir / PROMPT_FILE).write_text(prompt, encoding="utf-8")

    def run(
        self,
        user_prompt: str,
        missing_agent_specialization: str | None = None,
        max_replan_retries: int | None = None,
        interactive_gates: bool | None = None,
        gate_approval_callback: Callable[[str, dict[str, Any]], bool] | None = None,
        multi_cycle_waves: bool = False,
        template_name: str | None = None,
        thesis_type: str | None = None,
        language: str | None = None,
        resume: str | None = None,
        author_feedback: Path | None = None,
    ) -> dict[str, Any]:
        """Execute the full Neuro-Symbolic Harness pipeline: plan, build and verify each task, defend, deliver.
        `resume`: the state of an earlier run (named by this label) is already in place (`adk.benchmarks.resume`); skip
        planning and go on."""
        self.multi_cycle_waves = multi_cycle_waves
        clear_edits(self.state_dir)
        clear_pause(self.state_dir)
        if resume is None:  # a new topic: the author's guidance of an earlier run is not its own
            (self.state_dir / GUIDANCE_FILE).unlink(missing_ok=True)
        # Who runs this sandbox: the viewer tells a run killed without its RUN_END from one still thinking.
        self.state_dir.mkdir(parents=True, exist_ok=True)
        if resume is not None and (self.state_dir / PROMPT_FILE).is_file():
            user_prompt = (self.state_dir / PROMPT_FILE).read_text(encoding="utf-8")
        self._set_user_prompt(user_prompt)
        (self.state_dir / "harness.pid").write_text(str(os.getpid()), encoding="utf-8")
        self.logger.log_step(
            "ORCHESTRATOR_START",
            f"Start scenariusza: enable_layer4={self.enable_layer4}, include_docs={self.include_docs}, multi_cycle_waves={multi_cycle_waves}",
            {"user_prompt": user_prompt, "multi_cycle_waves": multi_cycle_waves},
        )

        planned = self._resume_phase(resume) if resume is not None else self._plan_phase(
            user_prompt,
            missing_agent_specialization=missing_agent_specialization,
            interactive_gates=interactive_gates,
            gate_approval_callback=gate_approval_callback,
            template_name=template_name,
            thesis_type=thesis_type,
            language=language,
        )
        if "stop" in planned:
            return planned["stop"]

        state = _RunState(
            user_prompt=user_prompt,
            max_retries=self.max_replan_retries if max_replan_retries is None else int(max_replan_retries),
            multi_cycle_waves=multi_cycle_waves,
            tasks=planned["tasks"],
        )
        # The author's edited LaTeX and notes on a finished (or stopped) run, resumed to take them in (§LXIII.4).
        if author_feedback is not None:
            self._take_feedback_folder(state, author_feedback)
        self._print_queue(state.tasks)

        while True:
            # Layers 2 -> 3 -> [4] -> 1 -> 2 -> 3 for every task of the current queue generation.
            for idx, task in self._task_order(state):  # pauses between tasks when the author asks (§LXIII)
                stop = self._execute_task(state, idx, task)
                if stop is not None:
                    return stop

            # What failed is re-planned with what was learned (§XI A); its dependents waited meanwhile.
            replanned = self._replan_failed(state)
            if replanned is not None:
                if "stop" in replanned:
                    return replanned["stop"]
                continue

            # A task that failed for another vertex's fault runs once more when that vertex has been repaired (§XXXII P1).
            if self._requeue_blamed(state):
                continue

            # A pause asked for while the last task ran: what the author sends back makes tasks, which run first.
            if self._pause_if_requested(state):
                continue

            # Final defense (Gate 3): code, results and every chapter at once, then the PDF. What fails is routed like
            # any other finding (§LX): a module's fault to the re-plan, a chapter's to its writer, and the loop goes on.
            # No health check before it: it checked a part of the same and led to the same routes (§LX.2 pt 4).
            defense_task = state.tasks[-1] if state.tasks else {"target_node": THESIS_FILE, "task_id": "FINAL_DEFENSE"}
            print("\n  [WARSTWA 3: BRAMKA KONCOWA OBRONY PRACY (GATE_3_DEFENSE_APPROVAL)] Pelna walidacja kodu, CSV i rozdzialow pracy...", flush=True)
            final_report = self._run_verification_step(defense_task, include_docs=self.include_docs, is_final_gate=True)
            failure = final_report if final_report.get("status") != "PASS" else self._pdf_failure_report()
            if failure is not None:
                # 2026-11-18: the defense failed on qagent.py and the writer of chapter 6 was sent to repair it 21 times.
                if failure is final_report and self._code_vertex_of(final_report) is not None and self._mark_failed(final_report, defense_task):
                    continue
                print(f"  [OBRONA NIE PRZESZLA] {'; '.join(_fit_items(_collect_report_issues(failure)))[:600]}", flush=True)
                stop = self._next_generation(state, failure)
                if stop is not None:
                    return stop
                continue
            if self._chapters_to_send_back():  # the defense may have run the experiment again (Φ_R) and changed a conclusion
                continue

            # The whole thesis read with its values (§XLI.5 C): its findings send sections or the method back.
            if self._review_thesis(state):
                continue
            if open_findings := getattr(self, "_review_open", []):
                # F5 (§LVII.6): a review that stopped with blocking findings is no accepted thesis; they are its gaps.
                closing = self._finalize_with_gaps({"review_blocking": open_findings}, final_report)
                return state.outcome(status="COMPLETED_WITH_GAPS", reason="REVIEW_BLOCKING_LEFT", gaps=closing["gaps"], validation_report=final_report)

            # The author reads the thesis the reviewer accepted; their notes go to the reviewer and back into the work.
            unused = getattr(self, "_author_notes_unused", False)
            if notes := self._author_review("GATE_3_DEFENSE_APPROVAL", self._thesis_gate_summary(), unused):
                self._author_notes = notes
                continue
            if not self._check_hitl_gate(
                gate_name="GATE_3_DEFENSE_APPROVAL",
                context_payload={"validation_status": "PASS", "replan_count": state.replan_count},
                interactive_gates=interactive_gates,
                gate_approval_callback=gate_approval_callback,
            ):
                return state.outcome(
                    status="HITL_PAUSED",
                    gate="GATE_3_DEFENSE_APPROVAL",
                    hitl=read_json_state(self.hitl_flag_path),
                    validation_report=final_report,
                )

            self.logger.log_step(
                "ORCHESTRATOR_DONE",
                f"Zakończono scenariusz ze statusem COMPLETED (replan_count={state.replan_count}, cycles={len(state.architecture_cycles)}).",
            )
            return state.outcome(
                status="COMPLETED",
                mode={
                    "enable_layer4": self.enable_layer4,
                    "include_docs": self.include_docs,
                    "multi_cycle_waves": multi_cycle_waves,
                },
                validation_report=final_report,
                log_files={
                    "process_log": str(self.logger.text_log_path),
                    "agent_trace_jsonl": str(self.logger.trace_jsonl_path),
                },
            )

    def _print_queue(self, tasks: list[dict[str, Any]]) -> None:
        print("\n" + "=" * 80, flush=True)
        print(f"[KOLEJKA ZADAN ZATWIERDZONA] Laczna liczba zadan do wykonania: {len(tasks)}", flush=True)
        for i, t in enumerate(tasks, 1):
            n_file = str(t.get("target_node", ""))
            print(
                f"  * Zadanie {t.get('task_id', f'T{i}')} ({i}/{len(tasks)}): "
                f"[{n_file}] {t.get('description', 'Brak opisu')} -> Agent: {t.get('assigned_agent', 'seed_coder')}",
                flush=True,
            )
        print("=" * 80 + "\n", flush=True)

    def _execute_task(self, state: _RunState, idx: int, task: dict[str, Any]) -> dict[str, Any] | None:
        """Build one task, verify it, repair it within budget. Returns a terminal payload only for a promotor pause."""
        task["status"] = "IN_PROGRESS"
        write_json_state(self.task_queue_path, state.tasks)

        node_id, node_file = self._resolve_target_node(str(task.get("target_node") or THESIS_FILE), task=task, fallback=THESIS_FILE)
        task["target_node"] = node_id
        tier = select_model_tier(failures=self._vertex_failures(node_file), kind=self._vertex_kind(node_file))  # a re-planned vertex keeps its count
        t_id = str(task.get("task_id", f"T{idx + 1}"))
        t_agent = str(task.get("assigned_agent", "seed_coder"))
        print(
            f"\n>>> [ZADANIE {t_id}] ({idx + 1}/{len(state.tasks)}): {task.get('description', 'Brak opisu')}\n"
            f"    Plik/Wezel: {node_file} ({node_id}) | Agent: {t_agent} | Model Tier: {tier}",
            flush=True,
        )
        print(f"  [WARSTWA 2: BUDOWANIE] Generowanie implementacji przez agenta '{t_agent}'...", flush=True)
        self.logger.log_event("TASK_START", task_id=t_id, node=node_file, agent=t_agent, tier=tier)

        builder_error_msg: str | None = None
        try:
            with self._with_answers_ahead(task):
                self._execute_builder_step(task, model_tier=tier)
            self._refresh_experiment_after_code(node_id)
        except Exception as exc:
            builder_error_msg = texts.task_exception(t_id, node_id, node_file, exc)
            print(f"  [OSTRZEŻENIE: BŁĄD BUDOWANIA] {builder_error_msg}", flush=True)

        print(f"  [WARSTWA 3: WERYFIKACJA] Audyt zadania {t_id} (pytest + ruff + kompilator symboliczny)...", flush=True)
        report = self._run_verification_step(
            task, include_docs=self.include_docs, is_final_gate=False
        )
        if builder_error_msg:
            report["status"] = "FAIL"
            report["failed_agent"] = report.get("failed_agent") or t_agent
            report.setdefault("issues", []).append(builder_error_msg)
            report.setdefault("errors", []).append(builder_error_msg)

        report = self._repair_task(state, task, report, node_id, node_file)

        if report["status"] == "PASS":
            task["status"] = "DONE"
            write_json_state(self.task_queue_path, state.tasks)
            self.logger.log_event("TASK_DONE", task_id=t_id, node=node_file, repair_attempts=task.get("repair_attempts", 0))
            self._on_task_result(task, passed=True)
            self._full_experiment_run()  # the results the thesis reports, once the code they come from is verified
            self._save_snapshot(t_id)
            print(f"  [ZADANIE {t_id} ZATWIERDZONE] Status: DONE (Weryfikacja zakonczona sukcesem)", flush=True)
            return None

        # Nothing is blocked by file: what depends on the failed vertex waits through readiness (Audit VI A7;
        # X1: the entrypoint blocked behind a failed skeleton).
        task["status"] = "FAILED"
        self._on_task_result(task, passed=False, findings=[str(i) for i in report.get("issues") or []])
        blamed = self._mark_failed(report, task)  # what depends on it waits; it comes back in the re-plan (§XI A)
        if blamed is not None and blamed != self._task_vertex(task) and self._waits_on_failed(task):
            # Failed for another vertex's fault: the task runs again once that vertex is repaired.
            task["status"] = "WAITING"
            write_json_state(self.task_queue_path, state.tasks)
            self.logger.log_event("TASK_DEFERRED", task_id=t_id, node=node_file, blamed=blamed)
            print(f"  [ZADANIE {t_id} ODŁOŻONE] czeka na naprawę {blamed}.", flush=True)
            return None
        if blamed is not None and blamed != self._task_vertex(task):
            task["blamed"] = blamed  # the task is run again once that vertex is verified (`_requeue_blamed`)
        self._author_task_failed(state, task, report)  # an author's request runs once more before it is given up
        write_json_state(self.task_queue_path, state.tasks)
        self.logger.log_event(
            "TASK_FAILED", task_id=t_id, node=node_file, repair_attempts=task.get("repair_attempts", 0),
            failed_file=report.get("failed_file"), failed_agent=report.get("failed_agent"),
        )
        print(
            f"  [ZADANIE {t_id} NIENAPRAWIONE] po {task.get('repair_attempts', 0)} próbach; pozostałe zadania kolejki idą dalej.",
            flush=True,
        )
        return None
