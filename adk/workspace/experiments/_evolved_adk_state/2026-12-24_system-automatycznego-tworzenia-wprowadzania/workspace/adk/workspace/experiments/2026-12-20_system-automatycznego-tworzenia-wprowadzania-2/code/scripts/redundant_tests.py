"""Which tests protect nothing another test does not: from per-test coverage (coverage's `dynamic_context =
test_function`) and, optionally, pytest's `--durations=0` output.

    .venv/Scripts/python.exe -m coverage run --rcfile=<rc> -m pytest tests -q -p no:cacheprovider --durations=0 > durations.txt
    .venv/Scripts/python.exe scripts/redundant_tests.py .coverage durations.txt

A test is a candidate when the lines of the harness it runs are a subset of the lines ONE other test of the same kind
runs (an e2e story runs nearly everything, so a unit test is compared with unit tests only). Same lines is not same
assertions: a candidate is read before it is removed. Lines run in a subprocess are not seen.
"""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

from coverage import CoverageData


def _lines_by_test(path: str) -> dict[str, frozenset[tuple[str, int]]]:
    data = CoverageData(basename=path)
    data.read()
    by_test: dict[str, set[tuple[str, int]]] = defaultdict(set)
    for file in data.measured_files():
        rel = Path(file).as_posix().split("/adk/", 1)[-1]
        for line, contexts in (data.contexts_by_lineno(file) or {}).items():
            for ctx in contexts:
                if ctx:
                    by_test[ctx].add((rel, line))
    return {t: frozenset(s) for t, s in by_test.items()}


def _durations(path: str | None) -> dict[str, float]:
    """Seconds of each test function (setup + call + teardown, parametrized cases summed)."""
    out: dict[str, float] = defaultdict(float)
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines() if path else []:
        if m := re.match(r"\s*([\d.]+)s (?:call|setup|teardown)\s+(\S+?)::(\S+?)(?:\[.*\])?$", line):
            module = m.group(2).removesuffix(".py").replace("/", ".")
            out[f"{module}.{m.group(3)}"] += float(m.group(1))
    return out


# coverage names a test `module.function`, without its folder: the folder is found by the module's file name.
_DIR = {p.stem: p.parent.name for p in (Path(__file__).resolve().parents[1] / "tests").rglob("test_*.py")}


def _kind(test: str) -> str:
    return "e2e" if _DIR.get(test.split(".")[0]) == "e2e" else "unit"


def _seconds(test: str, durations: dict[str, float]) -> float:
    return next((s for name, s in durations.items() if name.endswith(test) or test.endswith(name)), 0.0)


def main(cov_path: str, durations_path: str | None = None) -> None:
    lines = _lines_by_test(cov_path)
    durations = _durations(durations_path)
    holders: dict[tuple[str, int], set[str]] = defaultdict(set)
    for test, covered in lines.items():
        for ln in covered:
            holders[ln].add(test)
    candidates: list[tuple[str, str, int, int]] = []
    for test, covered in lines.items():
        if not covered:
            candidates.append((test, "(covers no harness line)", 0, 0))
            continue
        rarest = min(covered, key=lambda ln: len(holders[ln]))
        others = [o for o in holders[rarest] if o != test and _kind(o) == _kind(test) and len(lines[o]) >= len(covered)]
        dominators = [o for o in others if covered <= lines[o]]
        if dominators:
            # Prefer a dominator in the same file, then the smallest one (closest to the test's own purpose).
            same_file = test.rpartition(".")[0]
            best = min(dominators, key=lambda o: (o.rpartition(".")[0] != same_file, len(lines[o])))
            candidates.append((test, best, len(covered), len(lines[best])))
    unique = {t: sum(1 for ln in c if len(holders[ln]) == 1) for t, c in lines.items()}
    print(f"Tests measured: {len(lines)}; harness lines run: {len(holders)}")
    print(f"\nCandidates ({len(candidates)}): lines a subset of one other test of the same kind")
    print(f"{'test':80} {'lines':>5} {'s':>6}  covered by (its lines)")
    total = 0.0
    for test, best, n, m in sorted(candidates, key=lambda c: c[0]):
        s = _seconds(test, durations)
        total += s
        print(f"{test[-80:]:80} {n:5} {s:6.1f}  {best} ({m})")
    print(f"\nTime of the candidates: {total:.0f}s of {sum(durations.values()):.0f}s")
    print("\nSlowest 15 tests and the lines only they run:")
    for test in sorted(lines, key=lambda t: -_seconds(t, durations))[:15]:
        print(f"  {_seconds(test, durations):6.1f}s {unique[test]:5} unique  {test}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
