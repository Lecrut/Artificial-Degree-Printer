"""Layer 1 literature search (`planning` Domain).

`scout_literature(topic)` finds verifiable papers for the topic (from the installed paper source, arXiv by default)
before planning: the most relevant ones (`background`) and the recent ones (`discoverer`). Which of them are on the
topic, what the state of the art is and where this work goes are the researchers' (`planning/literature.py`, §LIX);
metrics, baselines, datasets and chapters are the plan's (audit §XIII F3/F4).
"""

from __future__ import annotations

from typing import Any

from adk.tools.building.literature_engine import find_papers, format_bibtex, paper_claims

PAPER_FIELDS = ("key", "title", "author", "year", "methodology", "dataset", "reported_metrics", "limitation", "abstract", "claims")
_BIB_FIELDS = ("entry_type", "venue", "volume", "pages", "publisher", "eprint", "url")  # what makes a citation checkable
SEARCH_STAGES = ("background", "discoverer")  # relevance, then the last years


def _cards(found: list[dict[str, Any]], known: set[str]) -> list[dict[str, Any]]:
    """New paper cards (not in `known`), each with the numbers it reports (a catalog card has no abstract to read)."""
    cards: list[dict[str, Any]] = []
    for p in found:
        if p.get("key") and p["key"] not in known:
            known.add(p["key"])
            p.setdefault("claims", paper_claims(p.get("abstract") or p.get("reported_metrics") or ""))
            cards.append({k: p[k] for k in PAPER_FIELDS + _BIB_FIELDS if p.get(k)})
    return cards


def scout_literature(topic: str) -> tuple[str, list[dict[str, Any]]]:
    """(source name, paper cards) for a topic: both searches, each paper once."""
    papers: list[dict[str, Any]] = []
    known: set[str] = set()
    source = "arxiv"
    for stage in SEARCH_STAGES:
        source, found = find_papers(topic, stage)
        papers += _cards(found, known)
    return source, papers


def more_papers(queries: list[str], known: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Papers for the researcher's extra queries that are not among `known` yet."""
    keys = {str(p.get("key")) for p in known}
    found: list[dict[str, Any]] = []
    for query in queries:
        found += _cards(find_papers(query, "background")[1], keys)
    return found


def bibliography(papers: list[dict[str, Any]]) -> str:
    """The BibTeX of the papers the thesis may cite."""
    return "\n\n".join(format_bibtex(p) for p in papers)
