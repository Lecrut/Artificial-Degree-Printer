"""The full text of the papers a thesis cites (§LXXX): a paper is cited for what it says, not for what its abstract promises.

arXiv serves most papers in HTML; an older one is read from its PDF, whose text layer needs no OCR. `located` finds a
quote in the text, so whatever a reader says of a paper stands on a passage that is really there."""

from __future__ import annotations

import io
import json
import re
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from lxml import html

from adk.tools.building.paper_tables import has_class, node_text, tables_of

HTML_URL = "https://arxiv.org/html/{}"
PDF_URL = "https://arxiv.org/pdf/{}"
TEXT_CHARS = 160_000  # of one paper in a prompt (about 40k tokens): almost every paper whole, a longer one cut in its middle
HEAD_SHARE = 0.7  # the rest is kept from the end: discussion, limitations, conclusions
MIN_CHARS = 5_000  # less is no paper: a stub page, a PDF of scans
QUOTE_WORDS = 5  # a shorter quote is found anywhere
_FETCH_WORKERS = 4
_TIMEOUT_S = 30.0
_PAPER_LIMIT_S = 120  # one paper, fetched and read
_REPO = Path(__file__).resolve().parents[3]
_MAX_BYTES = 30_000_000
_PDF_PAGES = 60
_REFERENCES = re.compile(r"^\W*(?:\d+\W+)?(?:references|bibliography)\s*$", re.IGNORECASE | re.MULTILINE)


def _fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; literature-reader)"})
    with urllib.request.urlopen(request, timeout=_TIMEOUT_S) as response:
        return response.read(_MAX_BYTES)


def text_of_html(page: bytes | str) -> str:
    """Headings, paragraphs and captions of a paper's HTML page, without its bibliography, appendices and table bodies."""
    out = " or ".join(has_class(c) for c in ("ltx_bibliography", "ltx_appendix", "ltx_tabular"))
    wanted = f"//*[({has_class('ltx_title')} or {has_class('ltx_p')} or {has_class('ltx_caption')}) and not(ancestor-or-self::*[{out}])]"
    lines = []
    for node in html.fromstring(page).xpath(wanted):
        if text := node_text(node):
            lines.append(f"## {text}" if "ltx_title" in (node.get("class") or "").split() else text)
    return "\n".join(lines)


def text_of_pdf(data: bytes) -> str:
    """The text layer of a paper's PDF up to its bibliography, words divided at a line end joined."""
    from pypdf import PdfReader

    text = "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages[:_PDF_PAGES])
    text = re.sub(r"[\x00-\x08\x0b-\x1f]", " ", text)  # glyphs of an old font without a letter
    references = list(_REFERENCES.finditer(text))
    return re.sub(r"(?<=[a-z])-\n(?=[a-z])", "", text[: references[-1].start()] if references else text)


def _shortened(text: str) -> str:
    if len(text) <= TEXT_CHARS:
        return text
    head = int(TEXT_CHARS * HEAD_SHARE)
    return f"{text[:head]}\n[… the middle of the paper is left out …]\n{text[head - TEXT_CHARS:]}"


def _read(eprint: str) -> tuple[str, list[dict[str, Any]]]:
    """(text, tables of results) of a paper; empty when arXiv gives neither its HTML nor a PDF with text."""
    text, tables = "", []
    try:
        page = _fetch(HTML_URL.format(eprint))
        text, tables = text_of_html(page), tables_of(page)
    except Exception:  # no HTML version, or a page of another shape: its PDF is read instead
        pass
    if len(text) < MIN_CHARS:
        try:
            text = text_of_pdf(_fetch(PDF_URL.format(eprint)))
        except Exception:  # unreachable or damaged: the paper stays unread, and the caller says so
            text = ""
    return (_shortened(text), tables) if len(text) >= MIN_CHARS else ("", tables)


def _read_apart(eprint: str) -> tuple[str, list[dict[str, Any]]]:
    """`_read` in a process of its own: a paper that brings the parser down (or eats the memory) costs that paper, not the
    run. 26.12 on the VM: the run died without a word, one second into the reading of its papers (§LXXXIII)."""
    command = [sys.executable, "-X", "faulthandler", "-m", "adk.tools.building.paper_text", eprint]
    try:
        done = subprocess.run(command, cwd=_REPO, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=_PAPER_LIMIT_S)
        if done.returncode == 0:
            text, tables = json.loads(done.stdout)
            return text, tables
        why = f"kod {done.returncode}: {done.stderr.strip()[-600:]}"
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        why = f"{type(exc).__name__}: {exc}"
    print(f"  [CZYTANIE PRAC] arXiv {eprint} nieprzeczytany, {why}", flush=True)
    return "", []


def full_texts(papers: list[dict[str, Any]]) -> dict[str, tuple[str, list[dict[str, Any]]]]:
    """key -> (text, tables) of those of `papers` that arXiv let us read."""
    wanted = [p for p in papers if p.get("eprint")]
    with ThreadPoolExecutor(_FETCH_WORKERS) as pool:
        read = dict(zip((str(p["key"]) for p in wanted), pool.map(lambda p: _read_apart(str(p["eprint"])), wanted), strict=True))
    return {key: found for key, found in read.items() if found[0]}


def located(quote: Any, text: str) -> str:
    """The passage of `text` that `quote` repeats word for word (case, spaces and punctuation aside), or ''."""
    words = re.findall(r"\w+", str(quote or ""))
    if len(words) < QUOTE_WORDS:
        return ""
    found = re.search(r"(?<!\w)" + r"\W+".join(map(re.escape, words)) + r"(?!\w)\s?[%×]?", text, re.IGNORECASE)
    return re.sub(r"\s+", " ", found.group(0)).strip() if found else ""


if __name__ == "__main__":
    print(json.dumps(_read(sys.argv[1])))
