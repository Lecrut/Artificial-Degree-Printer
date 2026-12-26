"""Literature for a thesis: verifiable records only (arXiv, each with its identifier), read into Paper Analysis
Cards and formatted as BibTeX. Where the papers come from is a seam (`set_paper_source`): the harness searches
arXiv; an offline simulation installs its own source. Nothing here falls back to a fixture catalog."""

from __future__ import annotations

import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from adk.core.workspace_files import read_json_or

PaperSource = Callable[[str, "str | None"], list[dict[str, Any]]]
_PAPER_SOURCE: tuple[str, PaperSource] | None = None

LITERATURE_FILE = "literature.json"  # the cards of the run's papers in the workspace (§XLI.5 A1)
REVIEW_FILE = "literature_review.json"  # the state of the art and the direction of the work (§LIX, `planning.literature`)
RECENT_LITERATURE_YEARS = 3
ABSTRACT_CHARS = 1500


def load_papers(workspace: Path) -> list[dict[str, Any]]:
    """The run's paper cards from the workspace; empty when the file is missing or unreadable."""
    return [p for p in read_json_or(workspace / LITERATURE_FILE, []) if isinstance(p, dict)]


def current_year() -> int:
    """The current calendar year (UTC), so recent-literature queries and thesis reviews follow the clock."""
    return datetime.now(timezone.utc).year
PLANNER_FIELD_CHARS = 200  # the planner reads every paper briefly; the writer reads the whole card
CLAIM_SENTENCE_CHARS = 300
# A number a paper reports, with its unit when it has one (`30%`, `2.5x`, `0.91`); years are dates, not results.
# Not a number glued to a name (`ResNet-50`, `GPT-4`, `COVID-19`, `2D`, `pass@1`) and not a place of the paper (`Section 4`,
# an enumeration `(1)`). `1,968` is one number: 24.12 cited it as 968 observations.
_CLAIM_NUMBER = re.compile(r"(?<![\w.,\-@])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(\s*(?:%|x|×|-fold|times)\b|%)?(?![\w\-])", re.IGNORECASE)
_PAPER_PLACE = re.compile(r"\b(?:section|sec\.|table|figure|fig\.|eq\.|equation|chapter|appendix)\s+\d+|\(\d\)", re.IGNORECASE)
_YEARS = range(1900, 2101)


def planner_view(papers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """What the planner reads of each paper to choose the baseline: what it does and what it reports, briefly."""
    return [
        {k: str(p[k])[:PLANNER_FIELD_CHARS] for k in ("key", "title", "year", "methodology", "reported_metrics") if p.get(k)}
        for p in papers
    ]


def paper_claims(text: str) -> list[dict[str, Any]]:
    """The numbers a paper's abstract reports, each with an id and its sentence: what `\\ref_lit{key:id}` points at
    (§XLI.5 A3), so a number from the literature in the thesis is the paper's own, never one the writer recalls."""
    claims: list[dict[str, Any]] = []
    for sentence in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", str(text or "")).strip()):
        for m in _CLAIM_NUMBER.finditer(_PAPER_PLACE.sub(" ", sentence)):
            value = float(m.group(1).replace(",", ""))
            if value.is_integer() and int(value) in _YEARS and not m.group(2) and "," not in m.group(1):
                continue
            number = m.group(1) + (m.group(2) or "").strip()
            claims.append({"id": len(claims) + 1, "number": number, "sentence": sentence[:CLAIM_SENTENCE_CHARS]})
    return claims


def searches_arxiv() -> bool:
    """Whether papers come from arXiv itself, so more of them can be read there (a simulation's catalog is offline)."""
    return _PAPER_SOURCE is None


def set_paper_source(name: str | None, source: PaperSource | None = None) -> None:
    """Install where papers come from (`None`: arXiv). Offline simulations install a catalog here."""
    global _PAPER_SOURCE
    _PAPER_SOURCE = (name, source) if name and source else None


def find_papers(topic: str, stage: str | None = None) -> tuple[str, list[dict[str, Any]]]:
    """(source name, paper cards) for a topic and research stage."""
    if _PAPER_SOURCE is not None:
        return _PAPER_SOURCE[0], _PAPER_SOURCE[1](topic, stage)
    return "arxiv", search_arxiv_only(topic, stage=stage)


def _clean_bib_field(val: Any) -> str:
    s = str(val or "").strip()
    s = s.replace("\\&", "&").replace("&", "\\&")
    s = s.replace("\\%", "%").replace("%", "\\%")
    s = s.replace("\\_", "_").replace("_", "\\_")
    return s


def format_bibtex(entry: dict[str, Any]) -> str:
    """Format a structured paper metadata dict into a clean, LaTeX-safe BibTeX entry."""
    fallback_year = str(current_year())
    entry_type = str(entry.get("entry_type") or "article").strip().lower()
    cite_key = str(entry.get("key") or f"unknown{fallback_year}").strip()
    author = _clean_bib_field(entry.get("author") or "Unknown Author")
    title = _clean_bib_field(entry.get("title") or "Untitled Publication")
    year = str(entry.get("year") or fallback_year).strip()
    venue = _clean_bib_field(entry.get("venue") or "arXiv preprint")
    volume = str(entry.get("volume") or "").strip()
    pages = str(entry.get("pages") or "").strip()
    publisher = _clean_bib_field(entry.get("publisher") or "Academic Press")

    lines = [f"@{entry_type}{{{cite_key},"]
    lines.append(f"  author = {{{author}}},")
    lines.append(f"  title = {{{title}}},")
    if entry_type == "book":
        lines.append(f"  publisher = {{{publisher}}},")
    elif entry_type == "inproceedings":
        lines.append(f"  booktitle = {{{venue}}},")
    else:
        lines.append(f"  journal = {{{venue}}},")
    if volume:
        lines.append(f"  volume = {{{volume}}},")
    if pages:
        lines.append(f"  pages = {{{pages}}},")
    if entry.get("eprint"):
        lines.append(f"  eprint = {{{entry['eprint']}}},")
        lines.append("  archivePrefix = {arXiv},")
    if entry.get("url"):
        lines.append(f"  url = {{{entry['url']}}},")
    lines.append(f"  year = {{{year}}}")
    lines.append("}")
    return "\n".join(lines)


def extract_paper_card_from_abstract(
    title: str,
    abstract: str,
    authors: list[str] | str,
    year: str | None = None,
    venue: str = "arXiv preprint",
    stage: str = "discoverer",
    index: int = 0,
    entry_type: str = "article",
) -> dict[str, Any]:
    """Extract a structured PaperCard (methodology, dataset, reported_metrics, limitation) from raw title and abstract."""
    if isinstance(authors, list):
        author_list = [str(a).strip() for a in authors if str(a).strip()]
    else:
        author_list = [a.strip() for a in str(authors or "").split(" and ") if a.strip()]

    first_author = author_list[0] if author_list else "Author"
    surname_raw = first_author.split(",")[0].strip() if "," in first_author else first_author.split()[-1].strip()
    surname_clean = re.sub(r"[^a-zA-Z0-9]", "", surname_raw).lower() or "paper"

    fallback_year = str(current_year())
    year_clean = re.sub(r"[^0-9]", "", str(year or fallback_year))[:4] or fallback_year
    title_clean = re.sub(r"\s+", " ", str(title or "Untitled Publication")).strip()
    stop_words = {"a", "an", "the", "on", "in", "of", "for", "with", "and", "to", "by", "via", "from", "towards"}
    title_words = [
        re.sub(r"[^a-zA-Z0-9]", "", w).lower()
        for w in title_clean.split()
        if re.sub(r"[^a-zA-Z0-9]", "", w).lower() not in stop_words
    ]
    keyword_slug = (title_words[0] if title_words else f"work{index}")[:12]
    cite_key = f"{surname_clean}{year_clean}{keyword_slug}"

    abs_clean = re.sub(r"\s+", " ", str(abstract or "")).strip()
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", abs_clean) if s.strip()]

    # 1. Extract Methodology sentence
    meth_candidates = [
        s
        for s in sentences
        if any(
            kw in s.lower()
            for kw in ("propose", "introduce", "present", "formulate", "develop", "algorithm", "framework", "architecture", "method")
        )
    ]
    methodology = (meth_candidates[0] if meth_candidates else (sentences[0] if sentences else title_clean))[:200]

    # 2. Extract Dataset / Environment
    ds_candidates = [
        s
        for s in sentences
        if any(kw in s.lower() for kw in ("dataset", "benchmark", "evaluated on", "experiments on", "grid", "corpus", "telemetry", "clients"))
    ]
    # No sentence about it: nothing is claimed (a stock phrase stood in for every paper without one, §XLI.5 A1).
    dataset = ds_candidates[0][:140] if ds_candidates else ""

    # 3. Extract Reported Metrics
    metric_candidates = [
        s
        for s in sentences
        if re.search(r"(\d+(?:\.\d+)?\s*%|\bf1\b|\bauc\b|\baccuracy\b|\bspeedup\b|\bregret\b|\bconvergence\b|\boutperform)", s, re.IGNORECASE)
    ]
    reported_metrics = metric_candidates[0][:160] if metric_candidates else ""

    # 4. Extract Limitation / Research Gap
    lim_candidates = [
        s
        for s in sentences
        if any(kw in s.lower() for kw in ("however", "limitation", "bottleneck", "overhead", "expensive", "future work", "assume", "restrict"))
    ]
    # No sentence about a limitation: none is claimed (a stock phrase about this very harness was put in every paper's
    # mouth and reached the writers as a finding of the literature, §XXXVIII.3).
    limitation = lim_candidates[0][:160] if lim_candidates else ""

    return {
        "key": cite_key,
        "entry_type": entry_type,
        "stage": stage or "discoverer",
        "author": " and ".join(author_list) if author_list else "Unknown Author",
        "title": title_clean,
        "venue": venue or "arXiv preprint",
        "year": year_clean,
        "methodology": methodology,
        "dataset": dataset,
        "reported_metrics": reported_metrics,
        "limitation": limitation,
        # The writer and the planner read what the paper says, not only its title (§XLI.5 A1).
        **({"abstract": abs_clean[:ABSTRACT_CHARS]} if abs_clean else {}),
        "claims": paper_claims(abs_clean),
    }


def _parse_arxiv_atom_xml(xml_data: bytes | str, stage: str | None = None) -> list[dict[str, Any]]:
    """Parse arXiv Atom XML response into structured PaperCard dictionaries."""
    cards: list[dict[str, Any]] = []
    if not xml_data:
        return cards
    root = ET.fromstring(xml_data)
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    for idx, entry in enumerate(root.findall("atom:entry", ns)):
        title_el = entry.find("atom:title", ns)
        summary_el = entry.find("atom:summary", ns)
        pub_el = entry.find("atom:published", ns)
        authors = [
            a.find("atom:name", ns).text.strip()
            for a in entry.findall("atom:author", ns)
            if a.find("atom:name", ns) is not None and a.find("atom:name", ns).text
        ]
        title_raw = title_el.text if title_el is not None and title_el.text else ""
        summary_raw = summary_el.text if summary_el is not None and summary_el.text else ""
        year = pub_el.text[:4] if pub_el is not None and pub_el.text else str(current_year())
        id_el = entry.find("atom:id", ns)
        abs_url = id_el.text.strip() if id_el is not None and id_el.text else ""
        card = extract_paper_card_from_abstract(
            title=title_raw,
            abstract=summary_raw,
            authors=authors,
            year=year,
            venue="arXiv preprint",
            stage=stage or "discoverer",
            index=idx,
            entry_type="article",
        )
        # The arXiv identifier makes every citation checkable: eprint + url go into the BibTeX entry.
        match = re.search(r"arxiv\.org/abs/([^\s/]+?)(?:v\d+)?$", abs_url)
        if match:
            card["eprint"] = match.group(1)
            card["url"] = f"https://arxiv.org/abs/{match.group(1)}"
        cards.append(card)
    return cards


_ARXIV_CACHE: dict[str, list[dict[str, Any]]] = {}
_QUERY_STOPWORDS = {
    "does", "with", "than", "that", "this", "from", "into", "more", "less", "over", "under", "their", "there",
    "which", "what", "when", "where", "while", "well", "against", "compare", "compared", "research", "question",
    "design", "experiment", "yourself", "reliably", "robustly", "uniformly", "random", "learn", "play",
}


def arxiv_keywords(topic: str, limit: int = 5) -> list[str]:
    """Search terms from a task prompt: the English title of a thesis topic card, else the research question if
    there is one, without format tags and stopwords."""
    text = re.sub(r"\[DOCUMENT FORMAT:[^\]]*\]", " ", str(topic or ""))
    english_title = re.search(r"Temat pracy w języku angielskim\s*\n\s*(.+)", text)
    question = re.search(r"Research question[^:]*:\s*(.+?)(?:\?|$)", text, re.DOTALL)
    focus = english_title.group(1) if english_title else question.group(1) if question else text
    words: list[str] = []
    for word in re.findall(r"[A-Za-z][A-Za-z\-]{3,}", focus):
        low = word.lower().strip("-")
        if low not in _QUERY_STOPWORDS and low not in words:
            words.append(low)
    return words[:limit]


def search_arxiv_only(
    topic: str, stage: str | None = None, max_results: int = 20, timeout: float = 10.0, year: int | None = None
) -> list[dict[str, Any]]:
    """Verifiable literature: arXiv records only, each with its arXiv identifier. No OpenAlex, no offline catalog;
    an unreachable arXiv yields an empty list rather than a substitute. The query is broadened step by step."""
    terms = arxiv_keywords(topic)
    sort = "submittedDate" if stage == "discoverer" else "relevance"
    yr = year or current_year()
    date_clauses = (
        (f"+AND+submittedDate:[{yr - RECENT_LITERATURE_YEARS}01010000+TO+{yr}12312359]", "")
        if stage == "discoverer"
        else ("",)
    )
    for date_clause in date_clauses:
        for size in sorted({len(terms), 3, 2}, reverse=True):
            if size < 1 or size > len(terms):
                continue
            query = "+AND+".join(f"all:{urllib.parse.quote(term)}" for term in terms[:size]) + date_clause
            url = (
                f"http://export.arxiv.org/api/query?search_query={query}&start=0&max_results={max_results}"
                f"&sortBy={sort}&sortOrder=descending"
            )
            if url not in _ARXIV_CACHE:
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": "Artificial-Degree-Printer-ADK/2.0"})
                    with urllib.request.urlopen(req, timeout=timeout) as resp:
                        _ARXIV_CACHE[url] = _parse_arxiv_atom_xml(resp.read(), stage=stage)
                except Exception:  # not kept: the next query may find arXiv back
                    continue
            cards = [dict(card) for card in _ARXIV_CACHE[url] if card.get("eprint")]
            if cards:
                seen: dict[str, int] = {}
                for card in cards:  # unique citation keys (same author, year and title word happen)
                    base = card["key"]
                    seen[base] = seen.get(base, 0) + 1
                    if seen[base] > 1:
                        card["key"] = f"{base}{chr(ord('a') + seen[base] - 2)}"
                return cards
    return []
