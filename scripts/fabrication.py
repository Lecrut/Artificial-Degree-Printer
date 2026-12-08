"""Does the code really produce the results it reports? Static checks on a run's code/, no adk/ import, nothing run.

Per run:
  literal results  -- a value of results.csv written as a literal in the code (a result typed in, not computed);
  inline tables    -- a literal list/dict of per-method numbers in the code (a fallback that invents data);
  twins            -- the method's and the baseline's code nearly the same (the comparison compares nothing);
  unreached        -- the method or the baseline not imported, even indirectly, by the entrypoint (never run);
  no writer        -- results.csv exists but no code writes a CSV;
  unseeded         -- randomness used and no seed anywhere;
  weak tests       -- the share of test asserts that only check a type, `is not None`, a length or a key.

Usage (from the repository root):
    .venv/Scripts/python.exe scripts/fabrication.py                 # the workspaces in adk/workspace/benchmarks
    .venv/Scripts/python.exe scripts/fabrication.py --commits 14    # every benchmark commit, rerun tasks only
"""

from __future__ import annotations

import argparse
import ast
import csv
import difflib
import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scorecard import BENCH, ROOT, Commit, Folder, Source, _git, _norm  # noqa: E402

RANDOM = re.compile(r"\b(random\.\w+\(|np\.random\.\w+\(|default_rng\(|torch\.rand)")
SEEDED = re.compile(r"(\.seed\(|default_rng\(\s*[\w.]+|RandomState\(\s*[\w.]+|random_state\s*=\s*[\w.]+|manual_seed\(|Random\(\s*[\w.]+)")


def code_files(src: Source, task: str) -> dict[str, str]:
    """rel path under code/ -> source."""
    prefix = f"{BENCH}/{task}/code/"
    if isinstance(src, Commit):
        names = [p for p in src.files if p.startswith(prefix) and p.endswith(".py")]
    else:
        root = ROOT / prefix
        names = [str(p.relative_to(ROOT)).replace("\\", "/") for p in root.rglob("*.py")] if root.is_dir() else []
    return {n[len(prefix):]: src.read(n) or "" for n in names if "__pycache__" not in n}


def _values(csv_text: str) -> set[float]:
    out: set[float] = set()
    for row in csv.reader(io.StringIO(csv_text)):
        for cell in row:
            try:
                out.add(float(cell))
            except ValueError:
                pass
    return out


def _decimals(text: str) -> int:
    return len(text.split(".")[1]) if "." in text and "e" not in text.lower() else 0


def literal_results(files: dict[str, str], values: set[float]) -> list[str]:
    hits = []
    for name, source in files.items():
        if name.startswith("tests/"):
            continue
        for m in re.finditer(r"(?<![\w.])\d+\.\d{3,}(?![\w.])", source):
            lit = float(m.group(0))
            d = _decimals(m.group(0))
            if any(abs(v - lit) < 1e-12 or round(v, d) == lit for v in values if v not in (0.0, 1.0)):
                hits.append(f"{name}:{source[: m.start()].count(chr(10)) + 1} {m.group(0)}")
    return hits


def inline_tables(files: dict[str, str], methods: set[str]) -> list[str]:
    hits = []
    for name, source in files.items():
        if name.startswith("tests/"):
            continue
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.List, ast.Tuple)) and len(node.elts) >= 2 and all(isinstance(e, ast.Dict) for e in node.elts):
                keys = {k.value for e in node.elts for k in e.keys if isinstance(k, ast.Constant)}
                numbers = any(isinstance(v, ast.Constant) and isinstance(v.value, (int, float, str)) and _numeric(v.value) for e in node.elts for v in e.values)
                if "method" in keys and numbers:
                    hits.append(f"{name}:{node.lineno} list of per-method rows")
            if isinstance(node, ast.Dict) and len(node.keys) >= 2:
                keys = [k.value for k in node.keys if isinstance(k, ast.Constant) and isinstance(k.value, str)]
                leaves = [x for v in node.values for x in (v.values if isinstance(v, ast.Dict) else [v])]
                if len(keys) >= 2 and set(keys) <= methods and leaves and all(isinstance(x, ast.Constant) and _numeric(x.value) for x in leaves):
                    hits.append(f"{name}:{node.lineno} dict keyed by the methods")
    return hits


def _numeric(v: object) -> bool:
    try:
        float(v)  # type: ignore[arg-type]
        return not isinstance(v, bool)
    except (TypeError, ValueError):
        return False


def _defined(source: str) -> list[str]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    return [n.name for n in tree.body if isinstance(n, (ast.ClassDef, ast.FunctionDef))]


def locate(name: str, files: dict[str, str]) -> str | None:
    """The code file that implements a method name: by its stem or a class/function it defines."""
    key = _norm(name)
    if len(key) < 3:
        return None
    best, score = None, 0
    for f, source in files.items():
        if f.startswith("tests/"):
            continue
        for cand in [Path(f).stem, *_defined(source)]:
            c = _norm(cand)
            if len(c) < 3:
                continue
            s = 3 if c == key else 2 if (key in c or c in key) else 0
            if s > score:
                best, score = f, s
    return best


def _shape(source: str) -> list[str]:
    """The source's syntax with every name, string and number blanked, so renamed copies compare equal."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    return [type(n).__name__ for n in ast.walk(tree) if not isinstance(n, (ast.Load, ast.Store))]


def similarity(a: str, b: str) -> float:
    sa, sb = _shape(a), _shape(b)
    return difflib.SequenceMatcher(None, sa, sb, autojunk=False).ratio() if sa and sb else 0.0


def reached(entry: str, files: dict[str, str]) -> set[str]:
    by_module = {Path(f).with_suffix("").as_posix().replace("/", "."): f for f in files}
    by_module |= {Path(f).stem: f for f in files if not f.startswith("tests/")}
    seen, todo = {entry}, [entry]
    while todo:
        f = todo.pop()
        try:
            tree = ast.parse(files.get(f, ""))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module] + [f"{node.module}.{a.name}" for a in node.names]
            for n in names:
                for cand in (n, n.split(".")[-1], n.split(".")[0]):
                    target = by_module.get(cand)
                    if target and target not in seen:
                        seen.add(target)
                        todo.append(target)
    return seen


def weak_tests(files: dict[str, str]) -> tuple[int, int]:
    weak = total = 0
    for name, source in files.items():
        if not name.startswith("tests/"):
            continue
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Assert):
                total += 1
                text = ast.unparse(node.test)
                if re.search(r"isinstance\(|is not None|^len\(|callable\(|hasattr\(| in \w+$|^\w+$", text):
                    weak += 1
    return weak, total


def check(src: Source, task: str) -> dict:
    base = f"{BENCH}/{task}"
    files = code_files(src, task)
    blueprint = json.loads(src.read(f"{base}/academic_blueprint.json") or "{}")
    hyp = blueprint.get("hypothesis") if isinstance(blueprint.get("hypothesis"), dict) else {}
    csv_text = src.read(f"{base}/results/results.csv") or src.read(f"{base}/results.csv") or ""
    csv_methods = {r.get("method", "") for r in csv.DictReader(io.StringIO(csv_text))} - {""}
    out: dict = {"run": src.label, "task": task, "files": len(files)}
    if not files:
        return out
    out["literal_results"] = literal_results(files, _values(csv_text)) if csv_text else []
    out["inline_tables"] = inline_tables(files, csv_methods | {str(hyp.get("method", "")), str(hyp.get("baseline", ""))})
    names = {"method": str(hyp.get("method", "")), "baseline": str(hyp.get("baseline", ""))} if hyp else {}
    if not names and len(csv_methods) == 2:
        a, b = sorted(csv_methods, key=lambda m: "base" in m.lower())
        names = {"method": a, "baseline": b}  # without a hypothesis: the CSV's two methods, the one named base* last
    where = {role: locate(n, files) for role, n in names.items()}
    out["located"] = where
    if where.get("method") and where.get("baseline") and where["method"] != where["baseline"]:
        out["twin_ratio"] = round(similarity(files[where["method"]], files[where["baseline"]]), 2)
    entry = str(blueprint.get("entrypoint") or "").split(":")[0]
    if entry in files:
        r = reached(entry, files)
        out["unreached"] = [f"{role}={f}" for role, f in where.items() if f and f not in r]
    out["no_writer"] = bool(csv_text) and not any(re.search(r"csv|to_csv|results\.csv|RESULTS", s) for f, s in files.items() if not f.startswith("tests/"))
    code = "\n".join(s for f, s in files.items() if not f.startswith("tests/"))
    out["unseeded"] = bool(RANDOM.search(code)) and not SEEDED.search(code)
    out["weak_tests"] = weak_tests(files)
    return out


def row(r: dict) -> str:
    if not r.get("files"):
        return f"{r['run']:<14} {r['task'][:2]}  no code"
    flags = []
    if r["literal_results"]:
        flags.append(f"LITERAL RESULTS {len(r['literal_results'])} ({', '.join(r['literal_results'][:2])})")
    if r["inline_tables"]:
        flags.append(f"INLINE TABLE ({', '.join(r['inline_tables'][:2])})")
    if r.get("twin_ratio", 0) >= 0.8:
        flags.append(f"TWINS {r['twin_ratio']} ({r['located']['method']} ~ {r['located']['baseline']})")
    if r.get("unreached"):
        flags.append("UNREACHED " + ", ".join(r["unreached"]))
    if r["no_writer"]:
        flags.append("NO CSV WRITER")
    if r["unseeded"]:
        flags.append("UNSEEDED")
    weak, total = r["weak_tests"]
    located = ", ".join(f"{k}={v or '?'}" for k, v in r.get("located", {}).items())
    return (
        f"{r['run']:<14} {r['task'][:2]}  twin={r.get('twin_ratio', '-'):<5} weak asserts={weak}/{total:<4} "
        f"[{located}] | {'; '.join(flags) or 'ok'}"
    )


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--commits", type=int, default=0)
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    results = []
    if args.commits:
        log = _git("log", "--format=%h %cs %s", "--grep=^benchmarks", "-n", str(args.commits)).splitlines()
        previous: dict[str, str | None] = {}
        for line in reversed(log):
            sha, date, *msg = line.split()
            src = Commit(sha, f"{date[5:]} {' '.join(msg[1:])}"[:14])
            for task in src.tasks():
                blob = src.blob(f"{BENCH}/{task}/logs/events.jsonl")
                if blob is None or blob == previous.get(task):
                    continue
                previous[task] = blob
                results.append(check(src, task))
    else:
        src = Folder(ROOT)
        results = [check(src, t) for t in src.tasks()]
    for r in results:
        print(row(r))
    if args.json:
        args.json.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
