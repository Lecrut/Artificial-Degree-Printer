from __future__ import annotations

import os
import shutil
import tempfile
import time
from pathlib import Path
from collections.abc import Callable
from typing import Any

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "adk_mpl_cache"))

import matplotlib  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402

from adk.core.workspace_files import THESIS_FILE, RESULTS_FILE, BLUEPRINT_FILE, read_json_or  # noqa: E402
from adk.benchmarks.ablation import ABLATIONS, WithoutHypergraph, ablation_spec, base_task, code_version  # noqa: E402
from adk.benchmarks.llm_logging import export_task_llm_interactions  # noqa: E402
from adk.benchmarks.experiment import DEFINITION_FILE, INPUT_DIR, interview  # noqa: E402
from adk.benchmarks.resume import discard_staged, restore_run_state, stage_source  # noqa: E402
from adk.orchestration.run.snapshots import kept_in_snapshots  # noqa: E402
from adk.benchmarks.tasks import BENCHMARK_TASKS, BenchmarkTaskSpec, get_benchmark_task  # noqa: E402
from adk.core.connection import LLMConnectionManager  # noqa: E402
from adk.core.human import author_channel  # noqa: E402
from adk.core.llm import ProviderUnavailable  # noqa: E402
from adk.core.llm_trace import continue_llm_steps_after, get_llm_telemetry, reset_llm_telemetry  # noqa: E402
from adk.core.resources import RESOURCES_FILE, read_events, resources_of, resources_text  # noqa: E402
from adk.core.logger import set_process_log_dir  # noqa: E402
from adk.core.models import read_json_state, reset_runtime_state, write_json_state  # noqa: E402
from adk.orchestrator import NeuroSymbolicOrchestrator  # noqa: E402
from adk.tools.building.template_manager import (  # noqa: E402
    parse_template_flag,
    prompt_user_for_template,
)
from adk.tools.building.output_bundle import publish_workspace_thesis_bundle  # noqa: E402
from adk.tools.verification.test_runner import BUILTIN_VERIFICATION_MODULES  # noqa: E402

matplotlib.use("Agg")




def _declared_entrypoint(blueprint_path: Path, key: str = "entrypoint") -> str | None:
    """The plan's `path.py:function` under `key` (`entrypoint`, `plots`), or None when the run stopped before a plan
    was written or the plan declares none."""
    blueprint = read_json_state(blueprint_path) if blueprint_path.exists() else {}
    return str(blueprint.get(key) or "") or None if isinstance(blueprint, dict) else None


def _prepare_evolved_adk_sandbox(base_adk_root: Path, sandbox_root: Path, reset: bool = False) -> Path:
    """Create an isolated ADK root (state, agents, tools, workspace) for one benchmark task."""
    if reset and sandbox_root.exists():
        shutil.rmtree(sandbox_root)

    sandbox_root.mkdir(parents=True, exist_ok=True)
    if not (sandbox_root / "state").exists():
        shutil.copytree(base_adk_root / "state", sandbox_root / "state")
        # Run logs start empty: the repository copies of these files carry entries from earlier runs and tests.
        reset_runtime_state(sandbox_root / "state")
    if not (sandbox_root / "agents").exists():
        shutil.copytree(base_adk_root / "agents", sandbox_root / "agents")
    
    # Always refresh tools from base_adk_root so fixes in publishers/templates are never stale
    # Over the existing folder, not instead of it: a validator the run promoted (CREATE_TOOL) lives there (§XXXVIII.6).
    shutil.copytree(base_adk_root / "tools", sandbox_root / "tools", dirs_exist_ok=True)
    (sandbox_root / "workspace").mkdir(parents=True, exist_ok=True)
    return sandbox_root


def _render_master_benchmark_summary_pdf(summary_data: dict[str, Any], output_pdf: Path) -> Path:
    """Render a visual PDF report comparing execution speed, code/thesis metrics, and ADK self-evolution across tasks."""
    tasks_res = summary_data.get("tasks", [])
    with PdfPages(output_pdf) as pdf:
        fig = plt.figure(figsize=(8.27, 11.69), dpi=150)
        fig.patch.set_facecolor("white")
        ax = fig.add_axes([0, 0, 1, 1])
        ax.axis("off")

        ax.add_patch(plt.Rectangle((0.06, 0.925), 0.88, 0.045, color="#0f172a"))
        ax.text(
            0.50,
            0.947,
            f"RAPORT BENCHMARKOWY ADK — PROVIDER: {summary_data.get('provider', 'auto').upper()} "
            f"(LRM: {summary_data.get('lrm_model', '')}, SML: {summary_data.get('sml_model', '')})",
            color="white",
            fontsize=9.2,
            fontweight="bold",
            ha="center",
            va="center",
        )

        ax.text(
            0.50,
            0.895,
            f"Całkowity czas ({len(tasks_res)} zadań): {summary_data['total_elapsed_ms']:.1f} ms "
            f"({summary_data['total_elapsed_seconds']:.2f} s)   |   "
            f"Zapytania do LLM: {summary_data.get('total_llm_calls', 0)} (Sieciowe: {summary_data.get('total_live_network_calls', 0)})",
            fontsize=9.5,
            fontweight="bold",
            color="#1e3a8a",
            ha="center",
        )

        # Summary Table
        if tasks_res:
            tbl_ax = fig.add_axes([0.06, 0.64, 0.88, 0.22])
            tbl_ax.axis("off")
            rows_data = []
            for r in tasks_res:
                rows_data.append(
                    [
                        r["task_id"],
                        f"{r['timings_ms']['adk_orchestrator_ms']:.0f} ms",
                        f"{r['timings_ms']['code_and_pdf_publish_ms']:.0f} ms",
                        f"{r['timings_ms']['total_task_ms']:.0f} ms",
                        ", ".join(r["evolution"]["new_events_in_task"]),
                        str(r["evolution"]["total_registered_agents"]),
                        (
                            "publikacja nieudana"
                            if r["artifacts"].get("publish_error")
                            else f"{r['artifacts'].get('resolved_references_count', 0)} refs / PASS"
                        ),
                    ]
                )
            tbl = tbl_ax.table(
                cellText=rows_data,
                colLabels=[
                    "Zadanie",
                    "ADK Loop",
                    "Kod+PDF",
                    "Łącznie",
                    "Rozbudowa ADK (W4)",
                    "Agenci",
                    "Walidacja W3",
                ],
                loc="center",
                cellLoc="center",
            )
            tbl.auto_set_font_size(False)
            tbl.set_fontsize(7.6)
            tbl.scale(1.0, 1.55)
            for (r_idx, _c_idx), cell in tbl.get_celld().items():
                if r_idx == 0:
                    cell.set_facecolor("#1e3a8a")
                    cell.set_text_props(color="white", fontweight="bold")
                else:
                    cell.set_facecolor("#f8fafc" if r_idx % 2 == 1 else "#eff6ff")

            # Bar chart of timings & agent expansion
            chart_ax1 = fig.add_axes([0.10, 0.34, 0.36, 0.24])
            labels = [r["task_id"].split("_", 1)[1] for r in tasks_res]
            adk_times = [r["timings_ms"]["adk_orchestrator_ms"] for r in tasks_res]
            pub_times = [r["timings_ms"]["code_and_pdf_publish_ms"] for r in tasks_res]
            chart_ax1.bar(labels, adk_times, label="ADK Orchestrator (ms)", color="#2563eb", width=0.45)
            chart_ax1.bar(labels, pub_times, bottom=adk_times, label="Wykonanie Kodu + PDF (ms)", color="#10b981", width=0.45)
            chart_ax1.set_title("Czas generowania kodu i pracy (ms)", fontsize=9, fontweight="bold")
            chart_ax1.set_ylabel("Czas (ms)", fontsize=8)
            chart_ax1.tick_params(axis="x", labelsize=7.5, rotation=10)
            chart_ax1.legend(fontsize=7)
            chart_ax1.grid(axis="y", linestyle="--", alpha=0.4)

            chart_ax2 = fig.add_axes([0.56, 0.34, 0.36, 0.24])
            tot_agents = [r["evolution"]["total_registered_agents"] for r in tasks_res]
            tot_events = [r["evolution"]["cumulative_evolution_events"] for r in tasks_res]
            x_pos = range(len(labels))
            chart_ax2.plot(list(x_pos), tot_agents, marker="o", linewidth=2.2, color="#7c3aed", label="Agenci w rejestrze")
            chart_ax2.plot(list(x_pos), tot_events, marker="s", linewidth=2.2, color="#ea580c", label="Zdarzenia ewolucji W4")
            chart_ax2.set_xticks(list(x_pos))
            chart_ax2.set_xticklabels(labels, fontsize=7.5, rotation=10)
            chart_ax2.set_title("Rozbudowa zasobów ADK w kolejnych zadaniach", fontsize=9, fontweight="bold")
            chart_ax2.legend(fontsize=7)
            chart_ax2.grid(True, linestyle="--", alpha=0.4)

        # Instructions box at bottom
        ax.add_patch(plt.Rectangle((0.06, 0.05), 0.88, 0.23, facecolor="#f1f5f9", edgecolor="#94a3b8", linewidth=1.0))
        ax.text(
            0.08,
            0.265,
            "Jak uruchomić wygenerowany kod i podejrzeć PDF dla każdego zadania:",
            fontsize=9.5,
            fontweight="bold",
            color="#0f172a",
            ha="left",
            va="top",
        )
        cmd_lines = [
            f"• [{r['task_id']}]:\n"
            f"    Kod + testy:  python {r['artifacts'].get('runner_script', '(brak — publikacja nieudana)')}\n"
            f"    Plik PDF:     {r['artifacts'].get('pdf_path', '(brak — publikacja nieudana)')}"
            for r in tasks_res
        ]
        ax.text(0.08, 0.235, "\n".join(cmd_lines), fontsize=7.0, family="monospace", color="#1e293b", ha="left", va="top")

        pdf.savefig(fig)
        plt.close(fig)

    return output_pdf


def seed_large_data(workspace: Path, copies: dict[str, str]) -> None:
    """The author's large data (`intake.large_data_files`), copied whole for the code; a `.gitignore` beside them keeps
    them out of the sandbox and the result folder in git (the author's project in `input/` is the copy kept). A resume
    from a commit has no copy of them, so a missing one is copied then too."""
    for rel, source in copies.items():
        if not (workspace / rel).is_file():
            (workspace / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, workspace / rel)
    if copies:
        (workspace / ".gitignore").write_text("".join(f"/{rel}\n" for rel in sorted(copies)), encoding="utf-8")


def _replace_results(sandbox_ws: Path, dest: Path) -> None:
    """The result folder with the files of this run. An experiment's definition and the author's project live there too
    (`benchmarks/experiment`) and outlast it: a resume copies the data a snapshot does not hold from the project (27.12:
    the project was deleted with the old results, the resumed run had no log to analyse and every metric was 0)."""
    definition = dest / DEFINITION_FILE
    kept_definition = definition.read_bytes() if definition.exists() else None
    for old in dest.iterdir() if dest.exists() else []:
        if old.is_dir() and old.name != INPUT_DIR:
            shutil.rmtree(old)
        elif old.is_file():
            old.unlink()
    shutil.copytree(sandbox_ws, dest, dirs_exist_ok=True)
    if kept_definition is not None:
        definition.write_bytes(kept_definition)


def _earlier_tasks(summary_path: Path) -> list[dict[str, Any]]:
    """The tasks of the summary already on disk: a run of one task (a resume) wrote a summary of that task alone, and
    the other tasks of the benchmark vanished from it (7.12: 01 was gone after 02 was resumed)."""
    summary = read_json_or(summary_path, {})
    tasks = summary.get("tasks") if isinstance(summary, dict) else None
    tasks = [t for t in tasks or [] if isinstance(t, dict) and t.get("task_id")]
    for t in tasks:  # summaries written before 21.12 still carry every prompt (see _telemetry_counts)
        (t.get("llm_telemetry") or {}).pop("interactions", None)
    return tasks


def _telemetry_counts(llm_stats: dict[str, Any]) -> dict[str, Any]:
    """The task's LLM telemetry without the prompts and answers: those are in its `logs/llm_interactions.jsonl`. With
    them the summary of all experiments reached 109 MB and GitHub refused the save (21.12)."""
    return {k: v for k, v in llm_stats.items() if k != "interactions"}


def run_benchmark_suite(
    task_keys: list[str] | None = None,
    provider: str = "auto",
    adk_root: str | Path | None = None,
    output_root: str | Path | None = None,
    template_override: str | None = None,
    simulate_agents: Callable[[str], Any] | None = None,
    resume_from: str | Path | None = None,
    specs: list[BenchmarkTaskSpec] | None = None,
    ask_human: bool = False,
    author_feedback: str | Path | None = None,
    ablation: str | None = None,
) -> dict[str, Any]:
    """Run the self-expanding ADK benchmark suite, producing runnable code, LaTeX, HTML, and PDFs per task.

    `simulate_agents(task_id)` (e.g. `adk.mocks.install_simulated_agents`) installs simulated agents before each task;
    without it the provider's model answers. The suite itself never knows which.

    `resume_from` (one task only): a sandbox or result folder of an earlier run (`adk.benchmarks.resume`); the task
    continues from its state instead of planning from scratch. `author_feedback` (with `resume_from`): a folder with the
    author's edited LaTeX and notes (`run/pause.FEEDBACK_*`), taken in as the run resumes.

    `specs` replaces `task_keys` with tasks that are not in the suite (an experiment, `benchmarks/experiment`).
    `ask_human`: the author answers in the viewer: the interviewer's questions before planning, the research direction,
    a contradiction the evolution architect finds, and the promotor gates.
    `ablation`: a variant of the ablation study (`adk.benchmarks.ablation`); the runs are kept in
    `workspace/ablation`, each under a name of its own."""
    base_adk = Path(adk_root).resolve() if adk_root else Path(__file__).resolve().parent.parent
    bench_out_root = (
        Path(output_root).resolve()
        if output_root
        else (base_adk / "workspace" / ("ablation" if ablation else "benchmarks"))
    )
    bench_out_root.mkdir(parents=True, exist_ok=True)

    conn = LLMConnectionManager(provider=provider)
    resolved_provider = conn.resolve_provider()
    sml_model = conn.resolve_model_name(resolved_provider, "SML")
    lrm_model = conn.resolve_model_name(resolved_provider, "LRM")

    sandbox_parent = bench_out_root / "_evolved_adk_state"
    staged_resume: Path | None = None
    if resume_from is not None:
        if len(specs or task_keys or []) != 1:
            raise ValueError("resume_from needs exactly one task (a benchmark task or an experiment)")
        staged_resume = stage_source(resume_from)  # the sandbox is wiped below, and the source may be it

    selected_specs: list[BenchmarkTaskSpec] = specs or (
        [get_benchmark_task(k) for k in task_keys]
        if task_keys
        else list(BENCHMARK_TASKS.values())
    )

    if ablation is not None:
        if ablation not in ABLATIONS or resume_from is not None or ask_human:
            raise ValueError(f"an ablation run is one of {', '.join(ABLATIONS)}, from its start and without the author")
        selected_specs = [ablation_spec(spec, ablation, bench_out_root, sandbox_parent) for spec in selected_specs]
    use_h, evolve = ABLATIONS[ablation or "h-evo"]

    suite_start = time.perf_counter()
    results_per_task: list[dict[str, Any]] = []
    earlier = _earlier_tasks(bench_out_root / "benchmark_summary.json")

    def summary_tasks() -> list[dict[str, Any]]:
        ran = {t["task_id"] for t in results_per_task}
        return [t for t in earlier if t["task_id"] not in ran] + results_per_task
    override_tpl, override_type = parse_template_flag(template_override)
    interrupted = False

    try:
        for spec in selected_specs:
            t_start = time.perf_counter()
            reset_llm_telemetry()

            if override_tpl == "ask":
                effective_template, effective_thesis_type = prompt_user_for_template(
                    context_label=f"{spec.task_id} ({spec.title_pl})",
                    default_template=spec.template_name,
                    default_thesis_type=spec.thesis_type,
                )
            elif override_tpl:
                effective_template = override_tpl
                effective_thesis_type = override_type or spec.thesis_type
            else:
                effective_template = spec.template_name
                effective_thesis_type = spec.thesis_type

            print("=" * 80, flush=True)
            print(
                f">>> START ZADANIA: [{spec.task_id}] {spec.title_pl}\n"
                f"    Provider: {resolved_provider.upper()} | LRM: {lrm_model} | SML: {sml_model} | "
                f"Szablon: {effective_template} ({effective_thesis_type})",
                flush=True,
            )
            print("=" * 80, flush=True)

            # A fresh, isolated sandbox per task: workspace, hypergraph, agents, failure ledger and evolution history.
            evolved_adk_dir = _prepare_evolved_adk_sandbox(
                base_adk_root=base_adk,
                sandbox_root=sandbox_parent / spec.task_id,
                reset=True,
            )
            if staged_resume is not None:
                restored = restore_run_state(staged_resume, evolved_adk_dir)
                continue_llm_steps_after(int(restored["last_step"]))
                print(f"    WZNOWIENIE ze stanu ({restored['kind']}): {restored['files']} plików w przestrzeni roboczej", flush=True)
            # Who runs this sandbox, before the interview: a run waiting on the author's answer writes nothing for
            # minutes, and without its PID the viewer took it for dead (`runEndMarker.markDeadRun`) once it lost the
            # process (a viewer restart) and wrote it a false RUN_END STOPPED.
            (evolved_adk_dir / "state").mkdir(parents=True, exist_ok=True)
            (evolved_adk_dir / "state" / "harness.pid").write_text(str(os.getpid()), encoding="utf-8")
            sandbox_ws = evolved_adk_dir / "workspace"
            # Live per-task logs (harness_process.log, agent_trace.jsonl) in the task's own logs/ folder; it is
            # copied to benchmarks/<slug>/logs/ with the workspace and survives a run that dies mid-task.
            task_logger = set_process_log_dir(sandbox_ws / "logs")
            print(f"    Logi zadania (na żywo): {task_logger.text_log_path}", flush=True)

            # Seed brownfield initial workspace files
            # On a resume only the author's files a snapshot cannot hold (`kept_in_snapshots`: their .yaml, .toml, what lies in a `logs/`) and
            # the restored state lacks: what it holds is the run's own version of them.
            for rel_f, init_content in (spec.initial_workspace_files or {}).items():
                init_p = sandbox_ws / rel_f
                if staged_resume is not None and (init_p.exists() or kept_in_snapshots(Path(rel_f))):
                    continue
                init_p.parent.mkdir(parents=True, exist_ok=True)
                init_p.write_text(init_content, encoding="utf-8")
            seed_large_data(sandbox_ws, spec.initial_workspace_copies or {})

            if simulate_agents is not None:
                simulate_agents(base_task(spec.task_id))

            orch = (NeuroSymbolicOrchestrator if use_h else WithoutHypergraph)(
                adk_root=evolved_adk_dir,
                enable_layer4=evolve,
                include_docs=True,
                provider=resolved_provider,
                interactive_gates=False,
                ask_author=author_channel(evolved_adk_dir / "state") if ask_human else None,
            )

            if ablation is not None:
                orch.logger.log_event("ABLATION", task=spec.task_id, variant=ablation, hypergraph=use_h, evolution=evolve, code=code_version())

            adk_t0 = time.perf_counter()
            try:
                user_prompt = (
                    interview(spec, evolved_adk_dir, resolved_provider)
                    if ask_human and staged_resume is None
                    else spec.prompt
                )
                orch_res = orch.run(
                    user_prompt=user_prompt,
                    multi_cycle_waves=True,
                    template_name=effective_template,
                    thesis_type=effective_thesis_type,
                    language=spec.language or None,
                    resume=Path(resume_from).name if staged_resume is not None else None,
                    author_feedback=Path(author_feedback) if author_feedback and staged_resume is not None else None,
                )
            except Exception as exc:  # noqa: BLE001 - a crashed run must still leave a status and its artifacts
                import traceback

                crash = traceback.format_exc()
                orch.logger.log_step("ORCHESTRATOR_CRASHED", f"Przebieg przerwany wyjątkiem: {exc}", {"traceback": crash})
                print(f"  [PRZEBIEG PRZERWANY] {type(exc).__name__}: {exc}", flush=True)
                orch_res = {"status": "CRASHED", "error": f"{type(exc).__name__}: {exc}", "traceback": crash}
            except ProviderUnavailable as exc:
                # The model's provider is down: the run stops where it is, with its state, to be resumed later; the
                # remaining tasks would only wait for the same provider.
                orch.logger.log_step("ORCHESTRATOR_STOPPED", f"Dostawca modelu niedostępny: {exc}", {})
                print(f"  [PRZEBIEG WSTRZYMANY] {exc}. Wznów go z tego stanu, gdy dostawca wróci.", flush=True)
                orch_res = {"status": "STOPPED", "error": f"ProviderUnavailable: {exc}"}
                interrupted = True
            except KeyboardInterrupt:
                # Ctrl+C is not an Exception: the 2026-11-13 run ended this way with no status and no summary.
                orch.logger.log_step("ORCHESTRATOR_INTERRUPTED", "Przebieg przerwany przez użytkownika (Ctrl+C)", {})
                print("  [PRZEBIEG PRZERWANY PRZEZ UŻYTKOWNIKA] Zapisuję status i artefakty tego zadania...", flush=True)
                orch_res = {"status": "INTERRUPTED", "error": "KeyboardInterrupt"}
                interrupted = True

            resources = resources_of(read_events(orch.logger.events_path))  # the whole run, a resumed one with its past
            write_json_state(orch.logger.events_path.with_name(RESOURCES_FILE), resources)
            orch.logger.log_step("RESOURCES", resources_text(resources), {})
            print(resources_text(resources), flush=True)
            orch.logger.log_event("RESOURCES", task=spec.task_id, **resources["total"])
            orch.logger.log_event("RUN_END", task=spec.task_id, status=orch_res.get("status"))
            adk_elapsed_ms = (time.perf_counter() - adk_t0) * 1000.0
            llm_stats = get_llm_telemetry()

            # Export task-specific LLM prompts and decisions to Markdown and JSONL directly in workspace before copying
            task_interactions = llm_stats.get("interactions", [])
            export_task_llm_interactions(
                output_dir=sandbox_ws,
                interactions=task_interactions,
                task_id=spec.task_id,
                title_pl=spec.title_pl,
                domain=spec.domain,
                provider=resolved_provider,
                lrm_model=lrm_model,
                sml_model=sml_model,
            )

            # Copy academic_blueprint.json (with literature_recon and table_of_contents) into workspace
            blueprint_src = evolved_adk_dir / "state" / BLUEPRINT_FILE
            if blueprint_src.exists():
                shutil.copy2(blueprint_src, sandbox_ws / BLUEPRINT_FILE)

            # Copy materialized workspace to its dedicated permanent directory: benchmarks/<slug>/
            task_dest_dir = bench_out_root / spec.slug
            _replace_results(sandbox_ws, task_dest_dir)

            # Snapshot the exact evolved ADK state (agents + state) for THIS specific benchmark
            task_adk_dest = task_dest_dir / "evolved_adk"
            task_adk_dest.mkdir(parents=True, exist_ok=True)
            shutil.copytree(evolved_adk_dir / "agents", task_adk_dest / "agents", dirs_exist_ok=True)
            shutil.copytree(evolved_adk_dir / "state", task_adk_dest / "state", dirs_exist_ok=True)

            # Inspect ADK evolution state after this task
            evo_hist = read_json_state(evolved_adk_dir / "state" / "evolution_history.json").get("events", [])
            new_events = [e.get("type", "UNKNOWN") for e in evo_hist]

            reg_agents = read_json_state(evolved_adk_dir / "state" / "agent_registry.json").get("agents", {})
            active_agents = [k for k, v in reg_agents.items() if v.get("active", True)]
            ver_scripts = [
                p.name
                for p in (evolved_adk_dir / "tools" / "verification").glob("*.py")
                if p.name not in BUILTIN_VERIFICATION_MODULES
            ]
            arch_cycles = orch_res.get("architecture_cycles", [])

            pub_t0 = time.perf_counter()
            try:
                pub_res = publish_workspace_thesis_bundle(
                    spec=spec,
                    workspace_dir=task_dest_dir,
                    evolution_summary={
                        "events_triggered": new_events,
                        "active_agents_count": len(active_agents),
                        "elapsed_seconds": (time.perf_counter() - t_start),
                        "architecture_cycles": arch_cycles,
                    },
                    template_name=effective_template,
                    thesis_type=effective_thesis_type,
                    entrypoint=_declared_entrypoint(evolved_adk_dir / "state" / BLUEPRINT_FILE),
                    plots=_declared_entrypoint(evolved_adk_dir / "state" / BLUEPRINT_FILE, "plots"),
                )
            except Exception as exc:  # noqa: BLE001 - one task's publishing must not end the whole suite
                # 2026-11-15: a malformed thesis pointer crashed publishing and took the whole suite with it,
                # without a summary. The task gets the error in its result; the next task still runs.
                import traceback

                pub_res = {"publish_error": f"{type(exc).__name__}: {exc}", "publish_traceback": traceback.format_exc()}
                print(f"  [PUBLIKACJA NIEUDANA] {type(exc).__name__}: {exc}", flush=True)
                if orch_res.get("status") == "COMPLETED":
                    orch_res["status"] = "COMPLETED_WITH_GAPS"
            pub_res.setdefault("llm_interactions_md", str(task_dest_dir / "logs" / "llm_interactions.md"))
            pub_res.setdefault("llm_interactions_jsonl", str(task_dest_dir / "logs" / "llm_interactions.jsonl"))
            pub_res["evolved_adk_dir"] = str(task_adk_dest)
            pub_elapsed_ms = (time.perf_counter() - pub_t0) * 1000.0
            total_task_ms = (time.perf_counter() - t_start) * 1000.0

            results_per_task.append(
                {
                    "task_id": spec.task_id,
                    "title_pl": spec.title_pl,
                    "title_en": spec.title_en,
                    "domain": spec.domain,
                    "orchestrator_status": orch_res["status"],
                    "orchestrator_error": orch_res.get("error"),
                    "finished_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                    # A resumed task's numbers cover this run only: the run it continued was not counted here.
                    "resumed_from": str(resume_from) if staged_resume is not None else None,
                    "replan_count": orch_res.get("replan_count", 0),
                    "architecture_cycles": arch_cycles,
                    "llm_telemetry": _telemetry_counts(llm_stats),
                    "decisions": [i.get("decision_summary", "") for i in task_interactions],
                    "timings_ms": {
                        "adk_orchestrator_ms": round(adk_elapsed_ms, 2),
                        "llm_inference_ms": llm_stats["total_inference_ms"],
                        "code_and_pdf_publish_ms": round(pub_elapsed_ms, 2),
                        "total_task_ms": round(total_task_ms, 2),
                    },
                    "evolution": {
                        "new_events_in_task": new_events,
                        "cumulative_evolution_events": len(evo_hist),
                        "total_registered_agents": len(reg_agents),
                        "active_agents": active_agents,
                        "promoted_validators": ver_scripts,
                    },
                    "artifacts": pub_res,
                    "artifact_metrics": {
                        "py_lines": sum(
                            len(p.read_text(encoding="utf-8", errors="ignore").splitlines())
                            for p in sandbox_ws.rglob("*.py")
                            if not {"__pycache__", "logs"} & set(p.relative_to(sandbox_ws).parts)
                        ),
                        "csv_rows": max(
                            0,
                            len((sandbox_ws / RESULTS_FILE).read_text(encoding="utf-8", errors="ignore").splitlines()) - 1
                        ) if (sandbox_ws / RESULTS_FILE).exists() else 0,
                        "doc_words": len(
                            (sandbox_ws / THESIS_FILE).read_text(encoding="utf-8", errors="ignore").split()
                        ) if (sandbox_ws / THESIS_FILE).exists() else 0,
                    },
                }
            )
            # A partial summary after every task: on 2026-11-14 the third task hung, the process was ended and the
            # finished results of the first two were lost because the summary was written only at the very end.
            write_json_state(
                bench_out_root / "benchmark_summary.json",
                {"status": "IN_PROGRESS", "provider": resolved_provider, "sml_model": sml_model,
                 "lrm_model": lrm_model, "tasks": summary_tasks()},
            )
            if interrupted:
                break
    finally:
        set_process_log_dir(None)
        if staged_resume is not None:
            discard_staged(staged_resume)

    tasks = summary_tasks()
    suite_elapsed_ms = sum(float((t.get("timings_ms") or {}).get("total_task_ms") or 0) for t in tasks) or (time.perf_counter() - suite_start) * 1000.0
    all_completed = all(t.get("orchestrator_status") == "COMPLETED" for t in tasks)
    suite_status = "INTERRUPTED" if interrupted else ("COMPLETED" if all_completed else "COMPLETED_WITH_FAILURES")
    summary_payload = {
        "status": suite_status,
        "provider": resolved_provider,
        "sml_model": sml_model,
        "lrm_model": lrm_model,
        "total_llm_calls": sum(t.get("llm_telemetry", {}).get("calls_count", 0) for t in tasks),
        "total_live_network_calls": sum(t.get("llm_telemetry", {}).get("live_network_calls", 0) for t in tasks),
        "total_prompt_tokens": sum(t.get("llm_telemetry", {}).get("prompt_tokens", 0) for t in tasks),
        "total_completion_tokens": sum(t.get("llm_telemetry", {}).get("completion_tokens", 0) for t in tasks),
        "total_tokens": sum(t.get("llm_telemetry", {}).get("total_tokens", 0) for t in tasks),
        "total_elapsed_ms": round(suite_elapsed_ms, 2),
        "total_elapsed_seconds": round(suite_elapsed_ms / 1000.0, 3),
        "evolved_adk_state_dir": str(sandbox_parent),
        "tasks": tasks,
    }

    summary_json_path = bench_out_root / "benchmark_summary.json"
    write_json_state(summary_json_path, summary_payload)

    master_pdf_path = _render_master_benchmark_summary_pdf(
        summary_payload,
        bench_out_root / "adk_benchmark_summary.pdf",
    )
    summary_payload["master_summary_pdf"] = str(master_pdf_path)
    summary_payload["summary_json"] = str(summary_json_path)
    write_json_state(summary_json_path, summary_payload)
    return summary_payload
