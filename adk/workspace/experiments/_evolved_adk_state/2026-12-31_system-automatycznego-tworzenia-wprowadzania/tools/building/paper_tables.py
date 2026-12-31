"""The result tables of the papers a thesis cites (§LXXIX), read from the HTML version of the paper on arXiv.

An abstract reports two or three numbers, so a thesis built on abstracts alone could only talk about the literature. Every
numeric cell of a table gets an id (`T2.3.1`: table 2 of the card, row 3, column 1) and the thesis writes it as
`\\ref_lit{key:T2.3.1}`, resolved like a claim of the abstract: the paper's own number with its citation, never a typed one.
The page itself is fetched by `paper_text`; a paper without an HTML version simply has no tables."""

from __future__ import annotations

import copy
import re
from typing import Any

from lxml import html

MAX_TABLES = 4  # of one paper: the ones with the most measured values
MAX_ROWS = 14
MAX_COLUMNS = 8
CAPTION_CHARS = 220
LABEL_CHARS = 60
MIN_NUMBERS = 3  # fewer numeric cells is no table of results

_NUMBER = r"[-+]?\d[\d,]*(?:\.\d+)?\s*(?:%|×|x)?"
_VALUE = re.compile(rf"^{_NUMBER}(?:\s*±\s*{_NUMBER}|\s*\(\s*±?\s*{_NUMBER}\s*\))?$")
_TEX_SYMBOLS = {r"\pm": "±", r"\times": "×", r"\%": "%", "−": "-", r"\uparrow": "", r"\downarrow": "", "↑": "", "↓": ""}


def has_class(name: str) -> str:
    return f"contains(concat(' ', normalize-space(@class), ' '), ' {name} ')"


def node_text(node: Any) -> str:
    """The words of a cell or a caption: formulas as plain text, citations and footnotes left out."""
    node = copy.deepcopy(node)
    for extra in node.xpath(f".//*[{has_class('ltx_cite')} or {has_class('ltx_note')}]"):
        extra.drop_tree()
    for math in node.xpath(".//math"):
        alt, tail = math.get("alttext") or "", math.tail or ""
        for child in list(math):
            math.remove(child)
        math.text, math.tail = alt, tail
    text = node.text_content()
    for tex, plain in _TEX_SYMBOLS.items():
        text = text.replace(tex, plain)
    text = re.sub(r"\\[A-Za-z]+|[{}$\\|]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _grid(table: Any) -> tuple[list[list[str]], int]:
    """(rows of cell texts with spans filled in, how many leading rows the paper marks as its header)."""
    rows: list[list[str]] = []
    pending: dict[int, tuple[int, str]] = {}  # column -> (rows still covered, text) of a cell that spans rows
    header = 0
    for tr in table.xpath(f".//*[{has_class('ltx_tr')}]"):
        if tr.xpath(f"ancestor::*[{has_class('ltx_tabular')}][1]")[0] is not table:
            continue  # a small table inside a cell
        cells = tr.xpath(f"./*[{has_class('ltx_td')} or {has_class('ltx_th')}]")
        row: list[str] = []

        def covered() -> None:
            while len(row) in pending:
                left, text = pending.pop(column := len(row))
                row.append(text)
                if left > 1:
                    pending[column] = (left - 1, text)

        for cell in cells:
            covered()
            text = node_text(cell)
            spans = [int(v) if (v := str(cell.get(k) or "1")).isdigit() else 1 for k in ("colspan", "rowspan")]
            for _ in range(max(1, spans[0])):
                if spans[1] > 1:
                    pending[len(row)] = (spans[1] - 1, text)
                row.append(text)
        covered()
        if len(rows) == header and tr.xpath("ancestor::thead"):
            header += 1
        rows.append(row)
    return rows, header


def _is_value(text: str) -> bool:
    return bool(_VALUE.match(text))


def _read_table(figure: Any, number: int) -> dict[str, Any] | None:
    """One table as the writer reads it: rows `method: column = value [id]`, and the value behind every id."""
    tables = figure.xpath(f".//*[{has_class('ltx_tabular')}]")
    if not tables:
        return None
    rows, header = _grid(tables[0])
    if not header:  # no marked header: the rows before the first one with values
        header = next((i for i, r in enumerate(rows) if any(map(_is_value, r[1:]))), 0)
    heads, body = rows[:header], rows[header:]
    shown: list[str] = []
    cells: dict[str, str] = {}
    group = ""
    width = max((len(r) for r in heads), default=0)
    for row in body:
        columns = [c for c in range(1, len(row)) if _is_value(row[c])]
        if not columns:
            group = " ".join(dict.fromkeys(t for t in row if t))[:LABEL_CHARS]  # `Python` over the rows of one language
            continue
        if len(row) != width:
            continue  # a cell spanning rows the page does not mark: its values would stand under the wrong columns
        if len(shown) >= MAX_ROWS:
            break
        name = " / ".join(dict.fromkeys(t[:LABEL_CHARS] for t in (group, *row[: columns[0]]) if t))
        parts = []
        for c in columns[:MAX_COLUMNS]:
            column = " / ".join(dict.fromkeys(h[c] for h in heads if c < len(h) and h[c]))[:LABEL_CHARS]
            if not column or not name:
                continue  # a number nobody can say the meaning of
            cell_id = f"T{number}.{len(shown) + 1}.{c}"
            cells[cell_id] = row[c]
            parts.append(f"{column} = {row[c]} [{cell_id}]")
        if parts:
            shown.append(f"{name}: {'; '.join(parts)}")
    if len(cells) < MIN_NUMBERS:
        return None
    caption = figure.xpath(f".//*[{has_class('ltx_caption')}]")
    return {"id": f"T{number}", "caption": node_text(caption[0])[:CAPTION_CHARS] if caption else "", "rows": shown, "cells": cells}


def tables_of(page: bytes | str) -> list[dict[str, Any]]:
    """The tables of results of a paper's HTML page, at most `MAX_TABLES`, in the order of the paper."""
    figures = html.fromstring(page).xpath(f"//figure[{has_class('ltx_table')}]")
    found = [t for i, f in enumerate(figures, 1) if (t := _read_table(f, i))]
    measured = {t["id"]: sum("." in v or "%" in v for v in t["cells"].values()) for t in found}
    best = sorted(found, key=lambda t: -measured[t["id"]])[:MAX_TABLES]  # counts and settings are mostly whole numbers
    return [t for t in found if t in best]
