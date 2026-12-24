"""What the author judges at a promotor gate, as markdown for the viewer (`details` of the question, `core/human.py`).

A gate that asks "do you approve this stage?" with nothing to look at is no question (9.12): the author sees the
plan they approve — the claim, the hypothesis, the chapters and modules; then the interfaces; then the thesis."""

from __future__ import annotations

from typing import Any


def _line(label: str, value: Any) -> list[str]:
    return [f"**{label}:** {value}", ""] if value else []


def outline_summary(outline: dict[str, Any]) -> str:
    """Gate 1: the claim, the comparison, the hypothesis, the chapters with their sections, the modules."""
    bp = outline.get("academic_blueprint") or {}
    hyp = bp.get("hypothesis") if isinstance(bp.get("hypothesis"), dict) else {}
    lines = [
        *_line("Teza", bp.get("thesis_statement")),
        *_line("Porównanie", bp.get("baseline_comparison")),
        *_line("Metoda bazowa z literatury", bp.get("baseline_source")),
        *_line("Hipoteza", hyp and f"{hyp.get('method')} vs {hyp.get('baseline')}, {hyp.get('metric')} ({hyp.get('better')} = lepiej)"),
        *_line("Metryki", ", ".join(str(m) for m in bp.get("metrics") or [])),
    ]
    chapters = [c for c in bp.get("planned_chapters") or [] if isinstance(c, dict)]
    if chapters:
        lines.append("**Rozdziały:**")
        for c in chapters:
            lines.append(f"{c.get('index', '?')}. {c.get('title', '')}" + (f" — {c['focus']}" if c.get("focus") else ""))
            lines += [f"    - {s.get('title', '')}" for s in c.get("sections") or [] if isinstance(s, dict)]
        lines.append("")
    modules = [m for m in outline.get("modules") or [] if isinstance(m, dict)]
    if modules:
        lines.append("**Moduły kodu:**")
        lines += [f"- `{m.get('file')}` — {m.get('purpose', '')}" for m in modules]
        lines.append("")
    lines += _line("Eksperyment uruchamia", outline.get("entrypoint") and f"`{outline['entrypoint']}`")
    return "\n".join(lines).strip()


def interfaces_summary(interfaces: dict[str, str]) -> str:
    """Gate 2: every module's interface as the coders will be held to it."""
    return "\n\n".join(f"**`{rel}`**\n\n```python\n{source.strip()}\n```" for rel, source in sorted(interfaces.items()))


def thesis_summary(chapters: dict[int, str], titles: dict[int, str], hypothesis: str | None) -> str:
    """Gate 3: the chapters with their length and what the results said of the hypothesis. The thesis itself is in the
    "Praca" tab."""
    lines = [*_line("Hipoteza", hypothesis), "**Rozdziały** (pełny tekst w zakładce „Praca”):"]
    lines += [f"{n}. {titles.get(n, '')} — {len(text.split())} słów" for n, text in sorted(chapters.items())]
    return "\n".join(lines).strip()


def _paper_link(paper: dict[str, Any] | None, key: str) -> str:
    """`[Title (2024)](url)` of a paper card, the key when the pool has no such paper."""
    if not paper:
        return f"`{key}`"
    label = f"{paper.get('title') or key}" + (f" ({paper['year']})" if paper.get("year") else "")
    return f"[{label}]({paper['url']})" if paper.get("url") else label


# Where a direction's metric comes from (`literature._metric_source`): with no data the author is asked for the
# results once the direction is chosen (`literature._author_results`).
_METRIC_SOURCES = {
    "computed": "zmierzy je system w trakcie przebiegu",
    "ask_author": "brak danych, a system ich tu nie zmierzy: po wyborze kierunku zapytam o wyniki",
}


def _author_file(source: Any) -> str:
    item = str(source or "").removeprefix("author_file:")
    return f"z Twojego pliku `{item}`" if item and item != str(source) else ""


def directions_summary(directions: list[dict[str, Any]], state_of_the_art: list[dict[str, Any]], papers: list[dict[str, Any]]) -> str:
    """The research direction question: each direction with the gap it answers, what it proposes and the paper it
    builds on (a link to click), then the papers the researcher read, so the author sees why these directions."""
    cards = {str(p.get("key")): p for p in papers}
    lines: list[str] = []
    for d in directions:
        base = str(d.get("builds_on") or "")
        lines += [f"### {d.get('title', '')}", ""]
        lines += _line("Luka", d.get("gap"))
        lines += _line("Propozycja", d.get("proposal"))
        lines += _line("Hipoteza", d.get("hypothesis"))
        lines += _line("Metryka", d.get("metric"))
        lines += _line("Skąd wartości metryki", _METRIC_SOURCES.get(str(d.get("metric_source") or ""), _author_file(d.get("metric_source"))))
        own = base.lower().startswith("none:")
        lines += _line("Opiera się na", f"brak pracy bazowej ({base[5:].strip()})" if own else _paper_link(cards.get(base), base))
    if state_of_the_art:
        lines += ["### Stan wiedzy, na którym oparto propozycje", ""]
        lines += [
            f"- {_paper_link(cards.get(str(e.get('key'))), str(e.get('key')))}" + (f" — {e['approach']}" if e.get("approach") else "")
            for e in state_of_the_art
        ]
    return "\n".join(lines).strip()
