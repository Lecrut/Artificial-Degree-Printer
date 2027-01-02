"""Numbers of the project typed into the thesis instead of pointed at (§XLI.5 B2).

Every value the research decided (a constant of the code) or measured (a cell of the results) changes when the code
is redesigned; typed into the text it silently goes stale, a pointer does not. A number in the text that equals such
a value at its own precision (`0.84` for 0.8367, `83.7%` for 0.837, `0,84` with a Polish comma) is reported."""

from __future__ import annotations

import ast
import csv
import re
from pathlib import Path

from adk.core.workspace_files import is_test_file

_POINTER = re.compile(r"\\(?:ref_ast|ref_csv|ref_fig|ref_lit|cite|ref|label|eqref)\{[^}]*\}")
_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_HEADING = re.compile(r"^#+\s.*$", re.MULTILINE)
_LIST_MARK = re.compile(r"^\s*\d+[.)]\s+", re.MULTILINE)
# The numbers of a drawing are its layout (coordinates, distances), `[...]` holds options of a LaTeX command,
# and math formulas (`$...$`, `$$...$$`, `\begin{equation}`, ...) may not hold symbolic pointers (`seed_writer` §3).
_DRAWING = re.compile(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", re.DOTALL)
_MATH_ENV = re.compile(
    r"\\begin\{(?:equation|align|gather|multline|flalign|math|displaymath)\*?\}.*?"
    r"\\end\{(?:equation|align|gather|multline|flalign|math|displaymath)\*?\}",
    re.DOTALL,
)
_DISPLAY_MATH = re.compile(r"\\\[.*?\\\]|\$\$.*?\$\$", re.DOTALL)
_INLINE_MATH = re.compile(r"\\\(.*?\\\)|(?<!\\)\$[^$\n]+?(?<!\\)\$", re.DOTALL)
_OPTIONS = re.compile(r"(?<=[\w}])\[[^\]\n]*\]")
# "rozdział 3", "rys. 2", "tabela 1", "Section 4", "eq. 2": numbers that name a place of the document
# ... and numbers that name a statement or a step of the text: "Theorem 2", "\emph{Case~2: ...}", "krok 3" (03 of
# 10.12: WEIGHT_VALUES = 2 failed chapter 2 on "Theorem 2" and "Case 2" to the end of the run, §LXVII.3)
_PLACE = re.compile(
    r"(?:rozdzia\w*|podrozdzia\w*|rysun\w*|rys\.|tabel\w*|tab\.|sekcj\w*|wz[oó]r\w*|r[oó]wnani\w*|chapter|figure|fig\.|table|section|eq\.|equation"
    r"|theorem|lemma|corollary|proposition|definition|case|step|stage|phase|example|assumption|condition"
    r"|twierdzeni\w*|lemat\w*|wniose\w*|definicj\w*|przypad\w*|krok\w*|etap\w*|faz\w*|przykład\w*|założeni\w*|warun\w*)"
    r"\s*~?\s*\d+(?:\.\d+)*",
    re.IGNORECASE,
)
# A number joined to a word by a hyphen is part of a term, not a value: `8-connected`, `2-D` (03 of 1.12: SEEDS = 8
# failed chapter 3 nineteen times on "an 8-connected grid", §LIII). `\%` is LaTeX's percent sign.
_NUMBER = re.compile(r"(?<![\w.,\\])(\d+(?:[.,]\d+)?)(\s*\\?%)?(?![\w]|-[^\W\d_])")
# A whole number up to this, with no percent sign, is as often the language as a value ("(2)", "[4]", "Big 2", "3×3"):
# reported as a warning, never failed (§LXVII.3: all 15 small TYPED hits of 16 runs were of that kind).
SMALL_WHOLE = 10
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+|\n")  # not the point of `83.7`: a sentence ends before a space
_YEAR = range(1900, 2101)
SENTENCE_SHOWN = 160
_PLAIN = {0.0, 1.0}
# The header row of a markdown table (the row above `|---|`) names columns, often numbered ("Poziom anomalii 3" was
# taken for a typed SUBSPACE_DIMS, 02 of 4.12, §LVI P10).
_TABLE_HEADER = re.compile(r"^[ \t]*\|[^\n]*\|[ \t]*\n(?=[ \t]*\|[ \t:]*-{3,})", re.MULTILINE)


def project_values(workspace: Path, parameters: str | None = None) -> dict[float, list[str]]:
    """value -> the pointers it comes from, for every scalar constant of the research parameters module (`parameters`;
    without one, of all the project's code but tests) and every number of the tidy results files (several constants
    can share a value; the writer picks the one it means). Technical constants (a figure's DPI) are not values of the
    research: "150 punktów na cal" was reported because of `FIGURE_DPI = 150` (§XLI.11)."""
    values: dict[float, list[str]] = {}
    for path in sorted(workspace.rglob("*.py")) if workspace.is_dir() else []:
        rel = path.relative_to(workspace).as_posix()
        if is_test_file(path) or "tests" in path.parts or any(p.startswith(".") for p in path.parts):
            continue
        if parameters and rel != parameters:
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        for stmt in tree.body:
            target = stmt.targets[0] if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 else stmt.target if isinstance(stmt, ast.AnnAssign) else None
            # A list of values is values too (the mock of 03, 30.11: "wagi 1.5, 2.0, 3.0 oraz 5.0" from `TEST_WEIGHTS`).
            node = getattr(stmt, "value", None)
            items = node.elts if isinstance(node, (ast.List, ast.Tuple)) else [node]
            numbers = [n.value for n in items if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool)]
            if isinstance(target, ast.Name) and target.id.isupper():
                for value in numbers:
                    values.setdefault(float(value), []).append(f"\\ref_ast{{{rel}:{target.id}}}")
    for path in sorted(workspace.glob("*.csv")) if workspace.is_dir() else []:
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                for column in ("value", "std_dev", "n_runs"):
                    try:
                        number = float(str(row.get(column) or "").strip())
                    except ValueError:
                        continue
                    values.setdefault(number, []).append(f"\\ref_csv{{{path.name}:{row.get('method')}+{row.get('metric')}:{column}}}")
    return {v: src for v, src in values.items() if v not in _PLAIN}


def _matches(typed: str, percent: bool, value: float) -> bool:
    text = typed.replace(",", ".")
    number = float(text)
    decimals = len(text.partition(".")[2])
    if not decimals and not percent:  # a whole number in prose is a count: only an equal whole value is it
        return value.is_integer() and number == value
    candidates = [value * 100] if percent else [value]
    return any(abs(number - c) <= 0.5 * 10 ** -decimals + 1e-12 for c in candidates)


def _prose_only(text: str) -> str:
    without_math = _INLINE_MATH.sub(" ", _DISPLAY_MATH.sub(" ", _MATH_ENV.sub(" ", _DRAWING.sub(" ", text))))
    return _LIST_MARK.sub(" ", _HEADING.sub(" ", _IMAGE.sub(" ", _OPTIONS.sub(" ", without_math))))


def _small_whole(typed: str, percent: bool) -> bool:
    return not percent and typed.isdigit() and int(typed) <= SMALL_WHOLE


def literature_numbers_without_pointer(text: str, small: list[str] | None = None) -> list[str]:
    """Sentences that cite a paper and still type a number (§XLI.5 A3): a number of the literature is written as
    `\\ref_lit{key:id}`, the paper's own claim, never recalled. Places of the document, years and list marks aside.
    With `small`, a sentence whose numbers are all small whole numbers goes there instead (a warning)."""
    clean = _prose_only(text)
    found: list[str] = []
    for sentence in _SENTENCE_END.split(clean):
        if "\\cite{" not in sentence and "\\ref_lit{" not in sentence:  # the project check skips both kinds of sentence
            continue
        rest = _PLACE.sub(" ", _POINTER.sub(" ", sentence))
        numbers = [
            m for m in _NUMBER.finditer(rest)
            if (n := float(m.group(1).replace(",", "."))) not in _PLAIN and not (n.is_integer() and int(n) in _YEAR and not m.group(2))
        ]
        if numbers:
            item = f"{', '.join(m.group(0).strip() for m in numbers)} in “{sentence.strip()[:SENTENCE_SHOWN]}”"
            if small is not None and all(_small_whole(m.group(1), bool(m.group(2))) for m in numbers):
                small.append(item)
            else:
                found.append(item)
    return found


def typed_project_numbers(
    text: str, values: dict[float, list[str]], *, with_sentences: bool = False, small: list[str] | None = None,
) -> list[str]:
    """`<number> (= <pointer>)` for every number of the text that is a project value: the pointer to write instead.
    Places of the document, math formulas, years, and sentences that cite a paper are left alone. With `small`, the
    small whole numbers go there instead (a warning)."""
    if not values:
        return []
    clean = _TABLE_HEADER.sub("\n", _prose_only(text))
    found: list[str] = []
    for sentence in _SENTENCE_END.split(clean):
        if "\\cite{" in sentence or "\\ref_lit{" in sentence:
            continue
        rest = _PLACE.sub(" ", _POINTER.sub(" ", sentence))
        snippet = re.sub(r"\s+", " ", sentence).strip()[:SENTENCE_SHOWN]
        for m in _NUMBER.finditer(rest):
            typed, percent = m.group(1), bool(m.group(2))
            number = float(typed.replace(",", "."))
            if number in _PLAIN or (number.is_integer() and int(number) in _YEAR and not percent):
                continue
            hits = [src for value, sources in values.items() if _matches(typed, percent, value) for src in sources]
            if hits:
                item = f"{typed}{'%' if percent else ''} (= {' or '.join(dict.fromkeys(hits))})"
                item = f"{item} in “{snippet}”" if with_sentences and snippet else item
                if small is not None and _small_whole(typed, percent):
                    small.append(item)
                else:
                    found.append(item)
    if small is not None:
        small[:] = list(dict.fromkeys(small))
    return list(dict.fromkeys(found))
