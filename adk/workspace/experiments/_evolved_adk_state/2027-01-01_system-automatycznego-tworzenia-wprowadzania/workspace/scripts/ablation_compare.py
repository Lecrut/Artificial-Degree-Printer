"""What the ablation study can say: `h` and `evo` against the runs without them, and what more agents at once saved.

1. Factors. Every measure is compared inside a stratum (same task, same version of the code) and averaged over the
   strata: the ratio of geometric means, with a permutation p-value (labels shuffled inside the strata). Measures per
   call and per task do not depend on where a run ended; whole-run tokens do, so they are also shown for the runs with
   every chapter verified. A run is the unit: its tasks are not independent. Many measures are tested at once, so a
   lone p near 0.05 says little.
2. Agents at once (`--parallel`). The runs did different amounts of work, so their clocks are not compared. The time
   of a call is fitted on the runs with 1 agent (constant + prompt + answer tokens); the calls of a parallel run priced
   with it, against the time the model was really busy, give the speed-up. The error of the fit is printed.

Runs whose plan was rejected are left out: that happens before the variants differ.

    .venv/Scripts/python.exe scripts/ablation_compare.py [folder with the runs]      # adk/workspace/ablation by default
"""

from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import defaultdict
from datetime import datetime
from itertools import combinations, product
from pathlib import Path
from statistics import mean, median
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ablation import ROOT, RUN, _read, _row, _vertices, agents_at_once, read_events  # noqa: E402
from ablation_tokens import calls_of, tokens  # noqa: E402

EXACT = 20_000  # up to this many relabelings all are tried, above it as many are drawn
MEASURES = {
    "first_prompt": "pierwszy prompt kodera i testera w zadaniu",
    "code_prompt": "prompt na wywołanie, kod i testy",
    "writer_prompt": "prompt na wywołanie, pisarz",
    "code_calls": "liczba wywołań kodera i testera",
    "first_pass": "zadania zaliczone za pierwszym razem",
    "ever_pass": "zadania zaliczone w ogóle",
    "fails": "oblane weryfikacje na zadanie",
    "tokens": "tokeny przebiegu (zależą od miejsca końca!)",
}


def _time(e: dict[str, Any]) -> float:
    return datetime.fromisoformat(e["ts"]).timestamp()


def measured(run: Path, events: list[dict[str, Any]]) -> dict[str, Any]:
    task, variant, _ = RUN.fullmatch(run.name).groups()
    calls = calls_of(events)
    code, writing = ([c["in"] for c in calls if c["stage"] == s] for s in ("kod i testy", "pisanie"))
    first: dict[tuple[str, str], int] = {}
    verdicts: dict[str, list[str]] = defaultdict(list)
    for e in events:
        planned = re.match(r"T\d+", str(e.get("task_id")))  # T3 and its fixes T3_FIX1, not the replanned R1_2
        if not planned:
            continue
        if e.get("event") == "LLM_CALL_END" and e.get("agent") in ("seed_coder", "seed_tester") and planned[0] == e["task_id"]:
            first.setdefault((e["task_id"], e["agent"]), int(e.get("prompt_tokens") or 0))
        elif e.get("event") == "VERDICT":
            verdicts[planned[0]].append(str(e.get("status")))
    chapters = [v.get("state") for v in _vertices(json.loads(_read(run / "evolved_adk" / "state" / "hypergraph.json") or "{}")) if v["kind"] == "chapter"]
    passed, ever, n = sum(v[0] == "PASS" for v in verdicts.values()), sum("PASS" in v for v in verdicts.values()), len(verdicts)
    begin = next(_time(e) for e in events if e.get("event") == "TASK_START")
    spans = [(_time(e) - float(e.get("elapsed_s") or 0), _time(e), int(e.get("prompt_tokens") or 0), int(e.get("completion_tokens") or 0))
             for e in events if e.get("event") == "LLM_CALL_END"]
    return {
        "run": run.name, "h": "h" in variant.split("-"), "evo": "evo" in variant, "agents": agents_at_once(events),
        "stratum": (task, next((e.get("code") for e in events if e.get("event") == "ABLATION"), None)),
        "whole": bool(chapters) and all(s == "verified" for s in chapters), "counts": (passed, ever, n),
        "first_prompt": mean(first.values()) if first else None, "code_prompt": mean(code) if code else None,
        "writer_prompt": mean(writing) if writing else None, "code_calls": len(code) or None,
        "first_pass": (passed + 0.5) / (n + 1), "ever_pass": (ever + 0.5) / (n + 1),
        "fails": mean(v.count("FAIL") for v in verdicts.values()) or None if verdicts else None, "tokens": tokens(calls),
        "spans": sorted(s for s in spans if s[0] >= begin and s[3]), "minutes": (_time(events[-1]) - begin) / 60,
    }


def compared(runs: list[dict[str, Any]], factor: str, measure: str) -> tuple[float, float, int] | None:
    """(ratio with / without the factor, p, runs used); None when no stratum has both."""
    strata: dict[Any, list[tuple[bool, float]]] = defaultdict(list)
    for r in runs:
        if r[measure]:
            strata[r["stratum"]].append((r[factor], math.log(r[measure])))
    groups = [g for g in strata.values() if len({f for f, _ in g}) == 2]
    if not groups:
        return None

    def difference(chosen: Any) -> float:
        return mean(mean(v for i, (_, v) in enumerate(g) if i in c) - mean(v for i, (_, v) in enumerate(g) if i not in c)
                    for g, c in zip(groups, chosen, strict=True))

    sizes = [sum(f for f, _ in g) for g in groups]
    seen = difference([{i for i, (f, _) in enumerate(g) if f} for g in groups])
    if math.prod(math.comb(len(g), k) for g, k in zip(groups, sizes, strict=True)) <= EXACT:
        labels: Any = product(*[list(combinations(range(len(g)), k)) for g, k in zip(groups, sizes, strict=True)])
    else:
        draw = random.Random(0)
        labels = ([draw.sample(range(len(g)), k) for g, k in zip(groups, sizes, strict=True)] for _ in range(EXACT))
    hits = [abs(difference(c)) >= abs(seen) - 1e-12 for c in labels]
    return math.exp(seen), sum(hits) / len(hits), sum(len(g) for g in groups)


def busy_minutes(run: dict[str, Any]) -> float:
    """Time in which at least one call was running."""
    total = until = 0.0
    for begin, end, *_ in run["spans"]:
        total += max(0.0, end - max(begin, until))
        until = max(until, end)
    return total / 60


def fitted(runs: list[dict[str, Any]]) -> Any:
    calls = [s for r in runs for s in r["spans"]]
    return np.linalg.lstsq(np.array([[1.0, p, o] for _, _, p, o in calls]), np.array([e - b for b, e, _, _ in calls]), rcond=None)[0]


def priced(run: dict[str, Any], fit: Any) -> float:
    return float(sum(fit[0] + fit[1] * p + fit[2] * o for _, _, p, o in run["spans"])) / 60


def factors(runs: list[dict[str, Any]]) -> None:
    for factor in ("h", "evo"):
        print(f"\nCzynnik {factor}: iloraz z / bez, w obrębie zadania i wersji kodu\n\n" + _row(["miara", "z / bez", "p", "przebiegi"]) + "\n|" + "---|" * 4)
        for measure, name in MEASURES.items():
            if found := compared(runs, factor, measure):
                print(_row([name, round(found[0], 2), round(found[1], 4), found[2]]))
        for with_it in (True, False):
            passed, ever, n = (sum(c) for c in zip(*(r["counts"] for r in runs if r[factor] is with_it), strict=True)) if any(r[factor] is with_it for r in runs) else (0, 0, 0)
            if n:
                print(f"  {'z' if with_it else 'bez'} {factor}: za pierwszym razem {passed}/{n} ({100 * passed / n:.0f}%), w ogóle {ever}/{n} ({100 * ever / n:.0f}%)")
        for with_it in (True, False):
            if whole := [r["tokens"] for r in runs if r["whole"] and r[factor] is with_it]:
                print(f"  {'z' if with_it else 'bez'} {factor}, wszystkie rozdziały zweryfikowane: mediana {median(whole) / 1e6:.1f} mln tokenów (n={len(whole)})")


def agents(runs: list[dict[str, Any]]) -> None:
    single, many = [r for r in runs if r["agents"] == 1], [r for r in runs if r["agents"] > 1]
    if len(single) < 2 or not many:
        print("\nLiczba agentów: za mało przebiegów z 1 agentem albo brak przebiegów z większą liczbą.")
        return
    fit = fitted(single)
    errors = [priced(r, fitted([o for o in single if o is not r])) / busy_minutes(r) for r in single]
    print(f"\nLiczba agentów: szacunek czasu na przebiegach z 1 agentem trafia w {min(errors):.2f}-{max(errors):.2f} czasu faktycznego\n")
    head = ["przebieg", "agenci", "szacunek dla 1 agenta (min)", "faktycznie (min)", "przyspieszenie"]
    print(_row(head) + "\n|" + "---|" * len(head))
    for r in many:
        alone = priced(r, fit) + r["minutes"] - busy_minutes(r)
        print(_row([r["run"], r["agents"], round(alone), round(r["minutes"]), round(alone / r["minutes"], 2)]))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "adk" / "workspace" / "ablation"
    runs, rejected = [], 0
    for path in sorted(p for p in folder.iterdir() if p.is_dir() and RUN.fullmatch(p.name)):
        events = read_events(path / "logs" / "events.jsonl")
        if any(e.get("event") == "TASK_START" for e in events):
            runs.append(measured(path, events))
        else:
            rejected += 1
    if not runs:
        raise SystemExit(f"{folder}: brak przebiegów z zadaniami")
    print(f"Przebiegi z zadaniami: {len(runs)}, bez (odrzucony plan albo przerwane wcześniej): {rejected}")
    if len(versions := {r["stratum"][1] for r in runs}) > 1:
        print(f"Wersje kodu: {', '.join(map(str, versions))}; porównuję tylko w obrębie jednej. Czas i mediany liczę razem.")
    factors(runs)
    agents(runs)


if __name__ == "__main__":
    main()
