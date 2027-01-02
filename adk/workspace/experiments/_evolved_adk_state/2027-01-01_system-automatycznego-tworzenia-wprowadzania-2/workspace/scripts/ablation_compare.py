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
_ROOT = Path(__file__).resolve().parent.parent
RUN = re.compile('^(.+)_r\\d+$')

def _read(p: Path) -> str:
    """Read a file, returning empty string on missing."""
    return p.read_text(encoding='utf-8') if p.exists() else ''

def _row(cells: list[str]) -> str:
    """Format a row for markdown table output."""
    return '| ' + ' | '.join((str(c) for c in cells)) + ' |'

def _vertices(hg: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract vertices from a hypergraph dict."""
    return hg.get('vertices', [])

def read_events(path: Path) -> list[dict[str, Any]]:
    """Read a JSONL file of events."""
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]

def agents_at_once(events: list[dict[str, Any]]) -> int:
    """Determine the number of agents running concurrently from events."""
    max_concurrent = 1
    current = 0
    for e in events:
        if e.get('event') == 'AGENT_START':
            current += 1
            max_concurrent = max(max_concurrent, current)
        elif e.get('event') == 'AGENT_END':
            current = max(0, current - 1)
    return max_concurrent

def calls_of(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Extract LLM call records from events with stage info."""
    result = []
    for e in events:
        if e.get('event') == 'LLM_CALL_END':
            result.append({'in': int(e.get('prompt_tokens') or 0), 'out': int(e.get('completion_tokens') or 0), 'stage': e.get('agent', '')})
    return result

def tokens(calls: list[dict[str, Any]]) -> int:
    """Total tokens across all calls."""
    return sum((c['in'] + c['out'] for c in calls))
ROOT = _ROOT
EXACT = 20000
MEASURES = {'first_prompt': 'pierwszy prompt kodera i testera w zadaniu', 'code_prompt': 'prompt na wywołanie, kod i testy', 'writer_prompt': 'prompt na wywołanie, pisarz', 'code_calls': 'liczba wywołań kodera i testera', 'first_pass': 'zadania zaliczone za pierwszym razem', 'ever_pass': 'zadania zaliczone w ogóle', 'fails': 'oblane weryfikacje na zadanie', 'tokens': 'tokeny przebiegu (zależą od miejsca końca!)'}

def _time(e: dict[str, Any]) -> float:
    return datetime.fromisoformat(e['ts']).timestamp()

def measured(run: Path, events: list[dict[str, Any]]) -> dict[str, Any]:
    task, variant, _ = RUN.fullmatch(run.name).groups()
    calls = calls_of(events)
    code, writing = ([c['in'] for c in calls if c['stage'] == s] for s in ('kod i testy', 'pisanie'))
    first: dict[tuple[str, str], int] = {}
    verdicts: dict[str, list[str]] = defaultdict(list)
    for e in events:
        planned = re.match('T\\d+', str(e.get('task_id')))
        if not planned:
            continue
        if e.get('event') == 'LLM_CALL_END' and e.get('agent') in ('seed_coder', 'seed_tester') and (planned[0] == e['task_id']):
            first.setdefault((e['task_id'], e['agent']), int(e.get('prompt_tokens') or 0))
        elif e.get('event') == 'VERDICT':
            verdicts[planned[0]].append(str(e.get('status')))
    chapters = [v.get('state') for v in _vertices(json.loads(_read(run / 'evolved_adk' / 'state' / 'hypergraph.json') or '{}')) if v['kind'] == 'chapter']
    passed, ever, n = (sum((v[0] == 'PASS' for v in verdicts.values())), sum(('PASS' in v for v in verdicts.values())), len(verdicts))
    begin = next((_time(e) for e in events if e.get('event') == 'TASK_START'))
    spans = [(_time(e) - float(e.get('elapsed_s') or 0), _time(e), int(e.get('prompt_tokens') or 0), int(e.get('completion_tokens') or 0)) for e in events if e.get('event') == 'LLM_CALL_END']
    return {'run': run.name, 'h': 'h' in variant.split('-'), 'evo': 'evo' in variant, 'agents': agents_at_once(events), 'stratum': (task, next((e.get('code') for e in events if e.get('event') == 'ABLATION'), None)), 'whole': bool(chapters) and all((s == 'verified' for s in chapters)), 'counts': (passed, ever, n), 'first_prompt': mean(first.values()) if first else None, 'code_prompt': mean(code) if code else None, 'writer_prompt': mean(writing) if writing else None, 'code_calls': len(code) or None, 'first_pass': (passed + 0.5) / (n + 1), 'ever_pass': (ever + 0.5) / (n + 1), 'fails': mean((v.count('FAIL') for v in verdicts.values())) or None if verdicts else None, 'tokens': tokens(calls), 'spans': sorted((s for s in spans if s[0] >= begin and s[3])), 'minutes': (_time(events[-1]) - begin) / 60}

def compared(runs: list[dict[str, Any]], factor: str, measure: str) -> tuple[float, float, float, int] | None:
    """(ratio, signed log-difference, two-sided p, runs used); None when no stratum has both."""
    try:
        from adk.core.parameters import PERMUTATION_SAMPLES
    except ImportError:
        raise ImportError('adk.core.parameters.PERMUTATION_SAMPLES is required; ensure the adk package is importable') from None
    strata: dict[Any, list[tuple[bool, float]]] = defaultdict(list)
    for r in runs:
        if r[measure]:
            strata[r['stratum']].append((r[factor], math.log(r[measure])))
    groups = [g for g in strata.values() if len({f for f, _ in g}) == 2]
    if not groups:
        return None

    def difference(chosen: Any) -> float:
        return mean((mean((v for i, (_, v) in enumerate(g) if i in c)) - mean((v for i, (_, v) in enumerate(g) if i not in c)) for g, c in zip(groups, chosen, strict=True)))
    sizes = [sum((f for f, _ in g)) for g in groups]
    seen = difference([{i for i, (f, _) in enumerate(g) if f} for g in groups])
    if math.prod((math.comb(len(g), k) for g, k in zip(groups, sizes, strict=True))) <= PERMUTATION_SAMPLES:
        labels: Any = product(*[list(combinations(range(len(g)), k)) for g, k in zip(groups, sizes, strict=True)])
    else:
        draw = random.Random(0)
        labels = ([draw.sample(range(len(g)), k) for g, k in zip(groups, sizes, strict=True)] for _ in range(PERMUTATION_SAMPLES))
    hits = [abs(difference(c)) >= abs(seen) - 1e-12 for c in labels]
    return (math.exp(seen), seen, sum(hits) / len(hits), sum((len(g) for g in groups)))

def busy_minutes(run: dict[str, Any]) -> float:
    """Time in which at least one call was running."""
    total = until = 0.0
    for begin, end, *_ in run['spans']:
        total += max(0.0, end - max(begin, until))
        until = max(until, end)
    return total / 60

def fitted(runs: list[dict[str, Any]]) -> Any:
    calls = [s for r in runs for s in r['spans']]
    return np.linalg.lstsq(np.array([[1.0, p, o] for _, _, p, o in calls]), np.array([e - b for b, e, _, _ in calls]), rcond=None)[0]

def priced(run: dict[str, Any], fit: Any) -> float:
    return float(sum((fit[0] + fit[1] * p + fit[2] * o for _, _, p, o in run['spans']))) / 60

def factors(runs: list[dict[str, Any]]) -> None:
    for factor in ('h', 'evo'):
        print(f'\nCzynnik {factor}: iloraz z / bez, w obrębie zadania i wersji kodu\n\n' + _row(['miara', 'z / bez', 'kierunek', 'p', 'przebiegi']) + '\n|' + '---|' * 5)
        for measure, name in MEASURES.items():
            if (found := compared(runs, factor, measure)):
                ratio, log_diff, p_val, n_runs = found
                direction = 'dodatni' if log_diff > 0 else 'ujemny' if log_diff < 0 else 'zerowy'
                print(_row([name, round(ratio, 2), direction, round(p_val, 4), n_runs]))
        for with_it in (True, False):
            passed, ever, n = (sum(c) for c in zip(*(r['counts'] for r in runs if r[factor] is with_it), strict=True)) if any((r[factor] is with_it for r in runs)) else (0, 0, 0)
            if n:
                print(f"  {('z' if with_it else 'bez')} {factor}: za pierwszym razem {passed}/{n} ({100 * passed / n:.0f}%), w ogóle {ever}/{n} ({100 * ever / n:.0f}%)")
        for with_it in (True, False):
            if (whole := [r['tokens'] for r in runs if r['whole'] and r[factor] is with_it]):
                print(f"  {('z' if with_it else 'bez')} {factor}, wszystkie rozdziały zweryfikowane: mediana {median(whole) / 1000000.0:.1f} mln tokenów (n={len(whole)})")

def agents(runs: list[dict[str, Any]]) -> None:
    single, many = ([r for r in runs if r['agents'] == 1], [r for r in runs if r['agents'] > 1])
    if len(single) < 2 or not many:
        print('\nLiczba agentów: za mało przebiegów z 1 agentem albo brak przebiegów z większą liczbą.')
        return
    fit = fitted(single)
    errors = [priced(r, fitted([o for o in single if o is not r])) / busy_minutes(r) for r in single]
    print(f'\nLiczba agentów: szacunek czasu na przebiegach z 1 agentem trafia w {min(errors):.2f}-{max(errors):.2f} czasu faktycznego\n')
    head = ['przebieg', 'agenci', 'szacunek dla 1 agenta (min)', 'faktycznie (min)', 'przyspieszenie']
    print(_row(head) + '\n|' + '---|' * len(head))
    for r in many:
        alone = priced(r, fit) + r['minutes'] - busy_minutes(r)
        print(_row([r['run'], r['agents'], round(alone), round(r['minutes']), round(alone / r['minutes'], 2)]))

def main() -> None:
    sys.stdout.reconfigure(encoding='utf-8')
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'adk' / 'workspace' / 'ablation'
    runs, rejected = ([], 0)
    for path in sorted((p for p in folder.iterdir() if p.is_dir() and RUN.fullmatch(p.name))):
        events = read_events(path / 'logs' / 'events.jsonl')
        if any((e.get('event') == 'TASK_START' for e in events)):
            runs.append(measured(path, events))
        else:
            rejected += 1
    if not runs:
        raise SystemExit(f'{folder}: brak przebiegów z zadaniami')
    print(f'Przebiegi z zadaniami: {len(runs)}, bez (odrzucony plan albo przerwane wcześniej): {rejected}')
    if len((versions := {r['stratum'][1] for r in runs})) > 1:
        print(f"Wersje kodu: {', '.join(map(str, versions))}; porównuję tylko w obrębie jednej. Czas i mediany liczę razem.")
    factors(runs)
    agents(runs)
    figures_path = 'figures/ablation_compare.csv'
    export_for_figures(runs, figures_path)
    print(f'\nDane do wykresów zapisane w {figures_path}')

def export_for_figures(runs: list[dict[str, Any]], output_csv: str) -> None:
    """Write a tidy CSV (method,metric,value) comparing agent-count configurations."""
    import csv
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in runs:
        variant_parts = r['run']
        agents_n = r['agents']
        tier = f'{agents_n}agent' if agents_n == 1 else f'{agents_n}agents'
        method = f'{variant_parts}_{tier}'
        groups[method].append(r)
    path = Path(output_csv)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['method', 'metric', 'value'])
        for method, group in sorted(groups.items()):
            for measure in MEASURES:
                values = [r[measure] for r in group if r[measure] is not None]
                if values:
                    writer.writerow([method, measure, round(mean(values), 4)])
            time_vals = [r['minutes'] for r in group if r.get('minutes') is not None]
            if time_vals:
                writer.writerow([method, 'minutes', round(mean(time_vals), 4)])
            busy_vals = [busy_minutes(r) for r in group]
            if busy_vals:
                writer.writerow([method, 'busy_minutes', round(mean(busy_vals), 4)])
if __name__ == '__main__':
    main()
