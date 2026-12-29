"""Where the tokens of the ablation study go: by stage, by agent and by variant, and what they come to per unit of work
(a call, a planned task, a verified vertex, 1000 words of the thesis). Runs whose plan was rejected are left out.

Stages: planning (before the first task), replanning (the planning layer after it), code and tests, writing,
verification, evolution. A builder's call is a first attempt until the first verdict of a task of the original plan
(`T<n>`); every later one, and all work of replanned tasks, is a repair.

    .venv/Scripts/python.exe scripts/ablation_tokens.py [folder with the runs]      # adk/workspace/ablation by default
"""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path
from statistics import median
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ablation import ROOT, RUN, VARIANTS, _read, _row, _vertices, read_events, resources_of  # noqa: E402

BUILDERS = ("seed_coder", "seed_tester", "seed_writer")


def role_of(agent: str) -> str:
    """A specialist split off from a builder (`seed_writer_seed_writer_method`) counts as that builder."""
    return next((b for b in BUILDERS if agent.startswith(b)), agent)


def calls_of(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Every finished call with its tokens, role, stage and, for a builder, whether it is a first attempt."""
    layers = {e.get("step"): e.get("layer") for e in events if e.get("event") == "LLM_CALL_START"}
    building, judged, found = False, set(), []
    for e in events:
        if e.get("event") == "TASK_START":
            building = True
        elif e.get("event") == "VERDICT":
            judged.add(str(e.get("task_id")))
        elif e.get("event") == "LLM_CALL_END":
            role, layer, task = role_of(str(e.get("agent"))), layers.get(e.get("step")), str(e.get("task_id"))
            stage = "planowanie" if not building else "przeplanowanie" if layer == "planning" else "pisanie" if role == "seed_writer" else {
                "building": "kod i testy", "verification": "weryfikacja", "evolution": "ewolucja"}.get(str(layer), str(layer))
            found.append({
                "role": role, "stage": stage, "in": int(e.get("prompt_tokens") or 0), "out": int(e.get("completion_tokens") or 0),
                "first": re.fullmatch(r"T\d+", task) is not None and task not in judged if role in BUILDERS else None,
            })
    return found


def tokens(calls: list[dict[str, Any]]) -> int:
    return sum(c["in"] + c["out"] for c in calls)


def shares(title: str, calls: list[dict[str, Any]], key: Callable[[dict[str, Any]], str]) -> None:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for c in calls:
        groups[key(c)].append(c)
    print(f"\n{title}\n\n" + _row([title.split(":")[0], "wywołania", "% wywołań", "tokeny", "% tokenów", "prompt/wyw.", "odpowiedź/wyw."]) + "\n|" + "---|" * 7)
    for name, g in sorted(groups.items(), key=lambda kv: -tokens(kv[1])):
        print(_row([name, len(g), round(100 * len(g) / len(calls), 1), tokens(g), round(100 * tokens(g) / tokens(calls), 1),
                    round(sum(c["in"] for c in g) / len(g)), round(sum(c["out"] for c in g) / len(g))]))


def units(run: Path, events: list[dict[str, Any]], calls: list[dict[str, Any]]) -> dict[str, float | None]:
    states = [(v["kind"], v.get("state")) for v in _vertices(json.loads(_read(run / "evolved_adk" / "state" / "hypergraph.json") or "{}"))]
    planned = {str(e["task_id"]) for e in events if e.get("event") == "TASK_START" and re.fullmatch(r"T\d+", str(e.get("task_id")))}
    verified = sum(s == "verified" for k, s in states if k in ("code", "entry", "test", "chapter"))
    words = len(_read(run / "thesis" / "thesis.compiled.md").split())
    code = [c for c in calls if c["stage"] == "kod i testy"]
    files = sum(k in ("code", "entry", "test") for k, _ in states)
    whole = tokens(calls)
    return {
        "tokeny": whole, "wywołania": len(calls), "tok./wywołanie": whole / len(calls),
        "tok./zadanie planu": whole / len(planned) if planned else None, "wyw./zadanie planu": len(calls) / len(planned) if planned else None,
        "tok./zweryf. część": whole / verified if verified else None, "tok. kodu i testów/plik": tokens(code) / files if files else None,
        "tok. pisania/1000 słów": 1000 * tokens([c for c in calls if c["stage"] == "pisanie"]) / words if words else None,
    }


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "adk" / "workspace" / "ablation"
    everything: list[dict[str, Any]] = []
    rows: list[tuple[str, str, dict[str, float | None]]] = []
    fields: dict[str, float] = defaultdict(float)
    for run in sorted(p for p in folder.iterdir() if p.is_dir() and RUN.fullmatch(p.name)):
        events = read_events(run / "logs" / "events.jsonl")
        if not any(e.get("event") == "TASK_START" for e in events):
            continue
        variant = RUN.fullmatch(run.name).group(2)
        calls = calls_of(events)
        everything += [{**c, "variant": variant} for c in calls]
        rows.append((run.name, variant, units(run, events, calls)))
        writer = [e for e in events if e.get("event") in ("LLM_CALL_START", "LLM_CALL_END") and role_of(str(e.get("agent"))) == "seed_writer"]
        for name, n in resources_of(writer)["prompt_fields"].items():
            fields[name] += n
    if not rows:
        raise SystemExit(f"{folder}: brak przebiegów z zadaniami")
    print(f"Przebiegi: {len(rows)}, wywołania: {len(everything)}, tokeny: {tokens(everything):,}".replace(",", " "))
    print(f"Bez liczby tokenów w logu: {sum(not c['in'] for c in everything)} wywołań")
    print(f"Prompty to {100 * sum(c['in'] for c in everything) / tokens(everything):.1f}% tokenów")
    shares("etap: wszystkie przebiegi", everything, lambda c: c["stage"])
    shares("agent: wszystkie przebiegi", everything, lambda c: c["role"])
    shares("próba: tylko koder, tester i pisarz", [c for c in everything if c["first"] is not None],
           lambda c: f"{c['role']}, {'pierwsza próba' if c['first'] else 'później (naprawy i zadania po przeplanowaniu)'}")
    for variant in VARIANTS:
        if mine := [c for c in everything if c["variant"] == variant]:
            shares(f"etap: {variant}", mine, lambda c: c["stage"])
    names = list(rows[0][2])
    print("\nNa jednostkę pracy (przebiegi, potem mediany wariantów)\n\n" + _row(["przebieg", *names]) + "\n|" + "---|" * (len(names) + 1))
    for name, _, u in rows:
        print(_row([name, *(None if v is None else round(v) if v > 100 else round(v, 1) for v in u.values())]))
    for variant in VARIANTS:
        mine = [u for _, v, u in rows if v == variant]
        if mine:
            values = [[u[n] for u in mine if u[n] is not None] for n in names]
            print(_row([f"mediana {variant} (n={len(mine)})", *(round(median(v), 1) if v else None for v in values)]))
    print("\nCo wypełnia prompty pisarza (szacunek ze znaków):")
    for name, n in sorted(fields.items(), key=lambda kv: -kv[1])[:8]:
        print(f"  {name}: {100 * n / sum(fields.values()):.1f}%")


if __name__ == "__main__":
    main()
