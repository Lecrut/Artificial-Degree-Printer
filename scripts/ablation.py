"""The ablation study (`main.py --ablation`): one row per run, then the median of every task, variant
and number of agents at once (`--parallel`).

Measured alike for every variant and not by the harness's own verdict alone: tokens from the call logs, the tests run
again, and the decimal numbers of the thesis found in neither the results nor the code. Unfinished runs are shown and
left out of the medians.

    .venv/Scripts/python.exe scripts/ablation.py [folder with the runs]      # adk/workspace/ablation by default
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from statistics import median
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from adk.core.resources import read_events, resources_of  # noqa: E402

VARIANTS = ("none", "h", "evo", "h-evo")
RUN = re.compile(r"(\d{2}_\w+?)__(none|h|evo|h-evo)_r(\d+)")
DECIMAL = re.compile(r"(?<![\w.,])\d+[.,]\d+(?![\w]|[.,]\d)")
MEASURES = ("tokeny", "wywołania", "min modelu", "min zegara", "oblane weryfikacje", "zweryfikowane %", "słowa", "liczby bez źródła %", "testy oblane")


def failed_tests(code: Path) -> int | None:
    """Tests that fail or cannot run; None when there is none to run. The model's code gets no API keys."""
    env = {k: v for k, v in os.environ.items() if "KEY" not in k.upper() and "TOKEN" not in k.upper()}
    env |= {"PYTHONPATH": str(code), "MPLBACKEND": "Agg", "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        done = subprocess.run([sys.executable, "-m", "pytest", "-q", "--tb=no", "-p", "no:cacheprovider", "--rootdir", str(code), str(code)],
                              cwd=code, env=env, capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return None
    if done.returncode == 5:
        return None
    return sum(int(n) for n in re.findall(r"(\d+) (?:failed|error)", done.stdout))


def untraceable(text: str, sources: str) -> float | None:
    """Percent of the text's decimal numbers no value of the sources rounds to (a value as a percentage counts too)."""
    known = [float(n) for n in re.findall(r"\d+(?:\.\d+)?(?:e-?\d+)?", sources)]
    known += [100 * k for k in known]
    found = [n.replace(",", ".") for n in DECIMAL.findall(text)]
    missing = [n for n in found if not any(abs(k - float(n)) <= 0.5001 * 10 ** -len(n.split(".")[1]) for k in known)]
    return round(100 * len(missing) / len(found), 1) if found else None


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def _vertices(h: dict[str, Any]) -> list[dict[str, Any]]:
    found = h.get("vertices") or []
    return list(found.values()) if isinstance(found, dict) else found


def agents_at_once(events: list[dict[str, Any]]) -> int:
    """The run's `--parallel`, known from the tasks written ahead; a run that wrote none ahead ran as with 1."""
    return next((int(e.get("limit") or 1) for e in reversed(events) if e.get("event") == "TASKS_WRITTEN_AHEAD"), 1)


def clock_minutes(events: list[dict[str, Any]]) -> float | None:
    """From the first event to the last: calls side by side shorten this, not the sum of the model's time."""
    times = [datetime.fromisoformat(e["ts"]) for e in events if e.get("ts")]
    return round((times[-1] - times[0]).total_seconds() / 60, 1) if times else None


def card(run: Path) -> dict[str, Any]:
    task, variant, repeat = RUN.fullmatch(run.name).groups()
    events = read_events(run / "logs" / "events.jsonl")
    total = resources_of(events)["total"]
    code = run / "code"
    h = json.loads(_read(run / "evolved_adk" / "state" / "hypergraph.json") or "{}")
    states = [v.get("state") for v in _vertices(h) if v.get("kind") in ("code", "entry", "test", "chapter")]
    sources = "\n".join([_read(run / "results" / "results.csv"), *(_read(p) for p in code.rglob("*.py") if not p.name.startswith("test_"))])
    text = _read(run / "thesis" / "thesis.compiled.md")
    return {
        "task": task, "variant": variant, "repeat": int(repeat), "agents": agents_at_once(events),
        "code": next((e.get("code") for e in events if e.get("event") == "ABLATION"), None),
        "status": next((str(e.get("status")) for e in reversed(events) if e.get("event") == "RUN_END"), "NIEDOKOŃCZONY"),
        "pdf": (run / "thesis" / "thesis.pdf").is_file(),
        "tokeny": total["total_tokens"], "wywołania": total["calls"], "min modelu": round(total["model_s"] / 60, 1),
        "min zegara": clock_minutes(events),
        "oblane weryfikacje": sum(e.get("event") == "VERDICT" and e.get("status") == "FAIL" for e in events),
        "zweryfikowane %": round(100 * sum(s == "verified" for s in states) / len(states)) if states else None,
        "słowa": len(text.split()), "liczby bez źródła %": untraceable(text, sources),
        "testy oblane": failed_tests(code) if code.is_dir() else None,
    }


def _row(cells: list[Any]) -> str:
    return "| " + " | ".join("-" if c is None else f"{c:,}".replace(",", " ") if isinstance(c, (int, float)) and not isinstance(c, bool) else str(c) for c in cells) + " |"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "adk" / "workspace" / "ablation"
    runs = [p for p in folder.iterdir() if p.is_dir() and RUN.fullmatch(p.name)]
    if not runs:
        raise SystemExit(f"{folder}: brak przebiegów badania (<zadanie>__<wariant>_r<n>)")
    with ThreadPoolExecutor(8) as pool:
        cards = sorted(pool.map(card, runs), key=lambda c: (c["task"], VARIANTS.index(c["variant"]), c["agents"], c["repeat"]))
    if len(versions := {c["code"] for c in cards}) > 1:
        print(f"UWAGA: przebiegi na różnych wersjach kodu ({', '.join(map(str, versions))}), nie porównuj ich ze sobą.\n")
    head = ["zadanie", "wariant", "agenci", "nr", "status", "PDF", *MEASURES]
    print(_row(head) + "\n|" + "---|" * len(head))
    for c in cards:
        print(_row([c["task"], c["variant"], c["agents"], c["repeat"], c["status"], "tak" if c["pdf"] else "nie", *(c[m] for m in MEASURES)]))
    print("\nMediany (tylko przebiegi COMPLETED i COMPLETED_WITH_GAPS):\n")
    head = ["zadanie", "wariant", "agenci", "przebiegi", "z PDF", *MEASURES]
    print(_row(head) + "\n|" + "---|" * len(head))
    for task in sorted({c["task"] for c in cards}):
        for variant, agents in sorted({(c["variant"], c["agents"]) for c in cards}, key=lambda k: (VARIANTS.index(k[0]), k[1])):
            done = [c for c in cards if (c["task"], c["variant"], c["agents"]) == (task, variant, agents) and c["status"].startswith("COMPLETED")]
            if done:
                values = [[c[m] for c in done if c[m] is not None] for m in MEASURES]
                print(_row([task, variant, agents, len(done), sum(c["pdf"] for c in done), *(median(v) if v else None for v in values)]))


if __name__ == "__main__":
    main()
