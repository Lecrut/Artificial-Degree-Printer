"""Run the workspace experiment so results come from the experiment entrypoint, not from pasted text."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from adk.core.workspace_files import RESULTS_FILE
from adk.tools.building import figure_watch
from adk.tools.verification.results_format import normalize_results

# The entrypoint is called WITHOUT arguments: every parameter (seed, number of runs, output path) is a symbol of
# the workspace configuration and the function reads it itself. The harness runs the experiment, it does not
# configure it.
_SNIPPET = """
import faulthandler
import importlib
import importlib.util
import inspect
import os
import sys
import traceback
from pathlib import Path

log_dir = Path("logs")
log_dir.mkdir(parents=True, exist_ok=True)
notes = []
code = 0
faulthandler.dump_traceback_later(int(os.environ["ADK_DUMP_S"]), file=sys.stderr)
try:
    fn = None
    declared = os.environ.get("ADK_ENTRYPOINT", "")
    if os.environ.get("ADK_ONLY_PLOTS"):
        pass  # the experiment already ran and its results were checked; only the figures now
    elif declared:
        # A smoke run (§LXXIII.7): the parameters module's `SMOKE_OVERRIDES` replace its constants before any module
        # imports them, so the same code runs a smaller workload.
        if os.environ.get("ADK_SMOKE_PARAMETERS"):
            params = importlib.import_module(os.environ["ADK_SMOKE_PARAMETERS"])
            for name, value in dict(getattr(params, "SMOKE_OVERRIDES", None) or {}).items():
                setattr(params, name, value)
        file_part, _, func_name = declared.rpartition(":") if declared.count(":") > 1 else declared.partition(":")
        entry_path = Path(file_part)
        sys.path.insert(0, str(entry_path.parent))
        spec = importlib.util.spec_from_file_location(entry_path.stem, entry_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        fn = getattr(module, func_name or "main", None)
        if not callable(fn):
            notes.append(f"The declared entrypoint '{declared}' does not name a function.")
            code = 1
    else:
        notes.append("The plan declares no entrypoint.")
        code = 1

    if callable(fn):
        required = [
            p.name
            for p in inspect.signature(fn).parameters.values()
            if p.default is p.empty and p.kind not in (p.VAR_POSITIONAL, p.VAR_KEYWORD)
        ]
        if required:
            notes.append(
                f"The entrypoint {fn.__name__} requires the arguments {required}. Declare them as configuration "
                "symbols and read them in the function; the harness calls the entrypoint without arguments."
            )
            code = 1
        else:
            fn()
except Exception:
    code = 1
    notes.append(traceback.format_exc())

# The plan's declared figures function (academic_blueprint.plots), called without arguments after the experiment.
plots = os.environ.get("ADK_PLOTS", "")
if plots and code == 0:
    try:
        # Every figure is judged as it is saved (`figure_watch`), by path: the workspace may hold an `adk` of its own.
        watch_spec = importlib.util.spec_from_file_location("figure_watch", os.environ["ADK_FIGURE_WATCH"])
        watch = importlib.util.module_from_spec(watch_spec)
        watch_spec.loader.exec_module(watch)
        watch.install((log_dir / watch.REPORT).resolve())
    except ImportError:
        pass  # a project without matplotlib draws in its own way
    try:
        plots_file, _, plots_func = plots.rpartition(":")
        plots_path = Path(plots_file)
        sys.path.insert(0, str(plots_path.parent))
        plots_spec = importlib.util.spec_from_file_location(plots_path.stem, plots_path)
        plots_module = importlib.util.module_from_spec(plots_spec)
        plots_spec.loader.exec_module(plots_module)
        getattr(plots_module, plots_func)()
    except Exception:
        code = 1
        notes.append(traceback.format_exc())

faulthandler.cancel_dump_traceback_later()
log_body = "\\n".join(notes) if notes else "EXPERIMENT_SUCCESS\\n"
(log_dir / "experiment.log").write_text(log_body, encoding="utf-8")
raise SystemExit(code)
"""

# The limit of the full run (entrypoint + plots), the one that produces the thesis's results; the planner is told.
# One number to tune: `scripts/experiment_times.py` shows how close the runs come to it (§LXXIII.7).
EXPERIMENT_TIMEOUT_S = 300
# The run after every change of the code, with the parameters module's `SMOKE_OVERRIDES` applied; the coder is told.
SMOKE_TIMEOUT_S = EXPERIMENT_TIMEOUT_S // 5
TIMES_LOG = "experiment_times.jsonl"  # in the workspace's logs/: one line per run (mode, seconds, limit, outcome)
OUTPUT_LOG = "experiment_output.log"  # in the workspace's logs/: what the run prints, written while it runs
# The head of the error of a run over the limit: the verdict sends it to the parameters module, where the workload is set.
EXPERIMENT_TIMED_OUT = "The experiment exceeded"


def execute_workspace_experiment(
    workspace_dir: str | Path,
    timeout: int | None = None,
    entrypoint: str | None = None,
    plots: str | None = None,
    only_plots: bool = False,
    smoke: str | None = None,
) -> dict[str, Any]:
    """Run the experiment. `entrypoint` is the plan's declaration `path/to/file.py:function` (function defaults to
    `main`); without it there is nothing to run (no guessing by file name, §XIII F5). `plots` (`path.py:function`, optional) is the
    plan's figures function, called without arguments after a successful experiment (§XIII F2). `only_plots`: the
    experiment already ran (its results.csv was checked); run the figures function alone on it. `smoke`: the import
    path of the parameters module whose `SMOKE_OVERRIDES` this run applies (limit `SMOKE_TIMEOUT_S`); without it
    the full run (limit `EXPERIMENT_TIMEOUT_S`)."""
    timeout = timeout or (SMOKE_TIMEOUT_S if smoke else EXPERIMENT_TIMEOUT_S)
    workspace = Path(workspace_dir).resolve()
    if plots and entrypoint and not only_plots:
        # The figures read results.csv as the harness left it (§LXXII: normalized), so they run after it, apart.
        result = execute_workspace_experiment(workspace, timeout, entrypoint, smoke=smoke)
        if not result.get("ok"):
            return result
        drawn = execute_workspace_experiment(workspace, timeout, entrypoint, plots, only_plots=True, smoke=smoke)
        return {**drawn, **({"normalized": result["normalized"]} if result.get("normalized") else {})}
    env = os.environ.copy()
    env.pop("ADK_PLOTS", None)
    env.pop("ADK_ONLY_PLOTS", None)
    if only_plots:
        env["ADK_ONLY_PLOTS"] = "1"
    if plots:
        plots_file, _, plots_func = plots.partition(":")
        plots_path = (workspace / plots_file).resolve()
        if not plots_path.is_file() or workspace not in plots_path.parents or not plots_func:
            return {"ok": False, "skipped": False, "error": f"The declared plots '{plots}' do not exist in the workspace."}
        env["ADK_PLOTS"] = f"{plots_path}:{plots_func}"
        env["ADK_FIGURE_WATCH"] = str(Path(figure_watch.__file__).resolve())
        (workspace / "logs" / figure_watch.REPORT).unlink(missing_ok=True)
    if not entrypoint:
        return {"ok": True, "skipped": True, "error": ""}
    file_part, _, func_name = entrypoint.partition(":")
    entry_file = (workspace / file_part).resolve()
    if not entry_file.is_file() or workspace not in entry_file.parents:
        return {
            "ok": False,
            "skipped": False,
            "error": f"The declared entrypoint '{entrypoint}' does not exist in the workspace.",
        }
    env["ADK_ENTRYPOINT"] = f"{entry_file}:{func_name or 'main'}"
    env["ADK_DUMP_S"] = str(max(1, timeout - 10))  # where the run stands just before the limit
    env.pop("ADK_SMOKE_PARAMETERS", None)
    if smoke:
        env["ADK_SMOKE_PARAMETERS"] = smoke

    env["PYTHONPATH"] = os.pathsep.join(
        [str(workspace), str(workspace / "code"), str(workspace / "src"), str(entry_file.parent), env.get("PYTHONPATH", "")]
    )
    pasted = workspace / RESULTS_FILE
    if pasted.exists() and not only_plots:
        pasted.unlink()
    # What the run prints goes to a file while it runs, so a long run can be watched (`tail -f logs/experiment_output.log`).
    logs = workspace / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    with open(logs / OUTPUT_LOG, "w", encoding="utf-8") as output:
        try:
            proc = subprocess.run(
                [sys.executable, "-u", "-c", _SNIPPET],
                cwd=str(workspace), env=env, check=False, stdout=output, stderr=subprocess.STDOUT, text=True, timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            proc = None
    printed = (logs / OUTPUT_LOG).read_text(encoding="utf-8", errors="replace")
    _log_time(logs, "plots" if only_plots else ("smoke" if smoke else "full"), time.monotonic() - started, timeout, proc)
    if proc is None:
        # Not the harness script: the coder needs where the run was stuck (§XXVII).
        where = printed.strip()[-1500:]
        advice = (
            "Cut `SMOKE_OVERRIDES` in the parameters module (fewer runs, episodes, samples; never fewer levels of a factor)"
            if smoke else
            "Cut the workload settings (runs, samples, estimators) by about 10x where they are declared, in the parameters "
            "module, so it finishes in a fraction of the limit; a cap written next to a loop hides the setting the thesis reports"
        )
        return {
            "ok": False,
            "skipped": False,
            "error": f"{EXPERIMENT_TIMED_OUT} {timeout}s ({'smoke run' if smoke else 'full run'}). {advice}. The run was "
            f"here when the limit came:\n{where}",
        }
    log_path = logs / "experiment.log"
    logged = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
    error = "\n".join(part for part in (logged, printed) if part and part.strip())
    # The harness puts the file into its contract where the rows say how (repetitions averaged, aggregates added, §LXXII):
    # here, so every run of the experiment (the build's, the publication's) leaves the same shape.
    normalized = normalize_results(pasted) if proc.returncode == 0 and not only_plots else []
    return {"ok": proc.returncode == 0, "skipped": False, "error": error.strip(), **({"normalized": normalized} if normalized else {})}


def figure_problems(workspace: Path, smoke: bool) -> dict[str, list[dict[str, str]]]:
    """`{file: problems}` of the figures the last run saved (`figure_watch`). A `smoke` run measures too little to judge
    what a chart shows, only how it is drawn."""
    report = workspace / "logs" / figure_watch.REPORT
    try:
        seen = json.loads(report.read_text(encoding="utf-8")) if report.is_file() else {}
    except (OSError, ValueError):
        return {}
    kept = {name: [p for p in problems if not (smoke and p["kind"] == "empty")] for name, problems in seen.items()}
    return {name: problems for name, problems in kept.items() if problems}


def _log_time(logs: Path, mode: str, seconds: float, limit: int, proc: Any) -> None:
    """One line per run in `logs/experiment_times.jsonl`, read by `scripts/experiment_times.py` to tune the limits."""
    line = {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "mode": mode, "seconds": round(seconds, 2), "limit_s": limit,
            "outcome": "timeout" if proc is None else ("ok" if proc.returncode == 0 else "error")}
    with open(logs / TIMES_LOG, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(line) + "\n")
