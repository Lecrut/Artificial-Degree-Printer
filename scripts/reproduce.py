"""Run a benchmark's experiment again from its code/ alone and check that the reported results come back.

The run's code/ is copied to a temporary folder (as the workspace root, where the harness ran it), the declared
entrypoint is called without arguments the way the harness calls it, and its results.csv is compared with the one
the run reported. Then every SEED constant is shifted and the experiment runs again: a hypothesis whose verdict
flips with the seed was not decided by the method. Last, the run's own tests run on the clean copy.
Nothing is imported from adk/; slow (each experiment up to --timeout seconds), so run it in the background.

Usage (from the repository root):
    .venv/Scripts/python.exe scripts/reproduce.py                       # the workspaces in adk/workspace/benchmarks
    .venv/Scripts/python.exe scripts/reproduce.py --task 02             # one task
    .venv/Scripts/python.exe scripts/reproduce.py --commit bb475ef      # the tasks rerun in that commit
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scorecard import BENCH, ROOT, Commit, Folder, Source, _match, _results  # noqa: E402
from fabrication import code_files  # noqa: E402

PYTHON = sys.executable
# a seed's value, not a count of seeds (`N_SEEDS`, `NUM_SEEDS` stay)
SEED_LINE = re.compile(r"(?m)^(\s*(?!_*N_|_*NUM_|[A-Z_]*OFFSET)[A-Z_]*SEED[A-Z_]*\s*(?::[^=\n]+)?=\s*)(.+)$")
SNIPPET = """
import importlib.util, sys
from pathlib import Path
file_part, _, func = sys.argv[1].rpartition(":")
path = Path(file_part).resolve()
sys.path.insert(0, str(path.parent))
spec = importlib.util.spec_from_file_location(path.stem, path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
getattr(module, func or "main")()
"""


def materialize(src: Source, task: str, dest: Path) -> int:
    files = code_files(src, task)
    for rel, text in files.items():
        p = dest / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return len(files)


def run_experiment(ws: Path, entrypoint: str, timeout: int) -> tuple[str, str | None]:
    """('ok' | 'timeout' | 'error: ...', results.csv text)."""
    for old in ws.rglob("results.csv"):
        old.unlink()
    file_part, _, func = entrypoint.partition(":")
    env_path = [str(ws), str(ws / "code"), str(ws / "src"), str((ws / file_part).parent)]
    try:
        proc = subprocess.run(
            [PYTHON, "-c", SNIPPET, f"{ws / file_part}:{func or 'main'}"],
            cwd=ws, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout,
            env={**_env(), "PYTHONPATH": ";".join(env_path) if sys.platform == "win32" else ":".join(env_path), "MPLBACKEND": "Agg"},
        )
    except subprocess.TimeoutExpired:
        return "timeout", None
    found = sorted(ws.rglob("results.csv"), key=lambda p: p.stat().st_mtime)
    if proc.returncode != 0:
        return "error: " + (proc.stderr.strip().splitlines() or ["?"])[-1][:160], found[-1].read_text(encoding="utf-8") if found else None
    return ("ok" if found else "ok, but no results.csv"), found[-1].read_text(encoding="utf-8") if found else None


def _env() -> dict[str, str]:
    import os

    return {k: v for k, v in os.environ.items() if not k.startswith(("ADK_", "HARNESS_"))}


def shift_seeds(ws: Path, by: int = 1000) -> list[str]:
    """Shift every SEED constant (an int, a list of ints, a range) by `by`; the files changed."""
    changed = []
    for p in ws.rglob("*.py"):
        if "tests" in p.parts:
            continue
        text = p.read_text(encoding="utf-8")

        def bump(m: re.Match[str]) -> str:
            value = re.sub(r"\b\d+\b", lambda n: str(int(n.group(0)) + by), m.group(2)) if re.fullmatch(r"[\s\d,()\[\]range]+", m.group(2).split("#")[0]) else m.group(2)
            return m.group(1) + value

        new = SEED_LINE.sub(bump, text)
        if new != text:
            p.write_text(new, encoding="utf-8")
            changed += [f"{p.relative_to(ws).as_posix()}:{m.group(1).split(':')[0].split('=')[0].strip()}" for m in SEED_LINE.finditer(text)]
    return changed


def compare(reported: dict, again: dict) -> tuple[float | None, list[str]]:
    """Largest relative difference over the (method, metric) pairs both have; the pairs only one has."""
    worst, missing = None, []
    for m, metrics in reported.items():
        for k, v in metrics.items():
            if k in ("std_dev", "n_runs"):
                continue
            w = again.get(m, {}).get(k)
            if w is None:
                missing.append(f"{m}/{k}")
                continue
            d = abs(w - v) / max(abs(v), 1e-9)
            worst = d if worst is None else max(worst, d)
    return worst, missing


def verdict(hyp: dict, table: dict) -> str:
    if not hyp:
        return "-"
    method, _ = _match(str(hyp.get("method", "")), list(table))
    base, _ = _match(str(hyp.get("baseline", "")), list(table))
    metric = str(hyp.get("metric", ""))
    if not (method and base) or metric not in table.get(method, {}) or metric not in table.get(base, {}):
        return "undecidable"
    a, b = table[method][metric], table[base][metric]
    win = a > b if str(hyp.get("better", "higher")) == "higher" else a < b
    return f"{'supported' if win else 'refuted'} ({a:.3g} vs {b:.3g})"


def run_tests(ws: Path, timeout: int) -> str:
    if not (ws / "tests").is_dir():
        return "no tests"
    try:
        proc = subprocess.run(
            [PYTHON, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=ws, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout, env={**_env(), "PYTHONPATH": str(ws), "MPLBACKEND": "Agg"},
        )
    except subprocess.TimeoutExpired:
        return "timeout"
    tail = [line for line in proc.stdout.strip().splitlines() if re.search(r"passed|failed|error", line)]
    return tail[-1].strip("= ") if tail else f"exit {proc.returncode}"


def reproduce(src: Source, task: str, timeout: int) -> dict:
    base = f"{BENCH}/{task}"
    blueprint = json.loads(src.read(f"{base}/academic_blueprint.json") or "{}")
    hyp = blueprint.get("hypothesis") if isinstance(blueprint.get("hypothesis"), dict) else {}
    entry = str(blueprint.get("entrypoint") or "")
    reported_text = src.read(f"{base}/results/results.csv") or src.read(f"{base}/results.csv")
    out: dict = {"run": src.label, "task": task, "entrypoint": entry}
    with tempfile.TemporaryDirectory(prefix="adk_repro_") as tmp:
        ws = Path(tmp)
        if not materialize(src, task, ws) or not entry:
            out["status"] = "no code" if entry else "no entrypoint"
            return out
        out["tests"] = run_tests(ws, timeout)
        status, again_text = run_experiment(ws, entry, timeout)
        out["status"] = status
        reported = _results(reported_text) if reported_text else {}
        again = _results(again_text) if again_text else {}
        out["reported"] = verdict(hyp, reported)
        out["again"] = verdict(hyp, again)
        out["max_rel_diff"], out["missing"] = compare(reported, again) if reported and again else (None, [])
        seeds = shift_seeds(ws)
        out["seed_files"] = seeds
        if seeds and status.startswith("ok"):
            s_status, s_text = run_experiment(ws, entry, timeout)
            reseeded = _results(s_text) if s_text else {}
            out["reseeded"] = verdict(hyp, reseeded) if s_status.startswith("ok") else s_status
            out["reseed_rel_diff"], _ = compare(again, reseeded) if again and reseeded else (None, [])
    return out


def row(r: dict) -> str:
    diff = f"{r['max_rel_diff']:.1%}" if r.get("max_rel_diff") is not None else "-"
    rdiff = f"{r['reseed_rel_diff']:.1%}" if r.get("reseed_rel_diff") is not None else "-"
    flip = ""
    decided = ("supported", "refuted")
    if str(r.get("reseeded")).startswith(decided) and str(r.get("again")).startswith(decided) and r["reseeded"].split()[0] != r["again"].split()[0]:
        flip = "  VERDICT FLIPS WITH THE SEED"
    return (
        f"{r['run']:<14} {r['task'][:2]}  run={r.get('status', '?')[:40]:<40} tests={r.get('tests', '-')[:28]:<28} "
        f"same as reported: max diff {diff:<7} missing={len(r.get('missing', []))}  | hypothesis reported={r.get('reported', '-')} "
        f"again={r.get('again', '-')} reseeded={r.get('reseeded', '-')} (diff {rdiff}){flip}"
        f"  [seeds shifted: {', '.join(r.get('seed_files') or []) or 'none found'}]"
    )


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", help="task prefix, e.g. 02")
    ap.add_argument("--commit", help="a benchmark commit: the tasks rerun in it")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    src: Source = Commit(args.commit, args.commit) if args.commit else Folder(ROOT)
    results = []
    for task in src.tasks():
        if args.task and not task.startswith(args.task):
            continue
        r = reproduce(src, task, args.timeout)
        print(row(r), flush=True)
        results.append(r)
    if args.json:
        args.json.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
