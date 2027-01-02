"""How the thesis the agents wrote is laid out in LaTeX, independent of the template: chapter titles and headings,
citations typed as `[key]`, pointers in backticks, the results table, placed figures, the abstract and keywords, the
bibliography of cited works only, and the escaping of prose (§XLI.4, §XLI.5 B3/B4). `template_manager` puts these
into the chosen template."""

from __future__ import annotations

import re
from pathlib import Path

from adk.core.workspace_files import read_json_or
from adk.tools.verification.labels import shown
from adk.tools.verification.ref_compiler import format_number, is_number
from adk.tools.verification.results_format import aggregate_rows


# The abstract and keywords the writer of the conclusions returns (§XLI.5 B4), stored in the workspace.
ABSTRACT_FILE = "abstract.json"
ABSTRACT_KEYS = ("pl", "en", "keywords_pl", "keywords_en")
_TEMPLATE_KEYWORDS_PL = "sztuczna inteligencja, uczenie maszynowe, weryfikacja empiryczna"
_TEMPLATE_KEYWORDS_EN = "artificial intelligence, machine learning, empirical verification"


def _abstract_parts(workspace_dir: Path, statement: str, language: str = "pl") -> dict[str, str]:
    """The writer's abstract and keywords; without them the thesis statement and neutral keywords (the English
    abstract repeated the Polish text, and the keywords named the harness: "neuro-symbolic", "automated thesis synthesis").
    A document in English has one abstract, the English one (`pl` empty: the template prints no Polish part); a Polish
    one has both, and a missing English abstract stays empty rather than being the Polish text (19.12)."""
    data = read_json_or(workspace_dir / ABSTRACT_FILE, {})
    data = data if isinstance(data, dict) else {}

    def words(key: str, default: str) -> str:
        value = data.get(key)
        return ", ".join(str(v) for v in value) if isinstance(value, list) else str(value or default)

    if language == "en":
        return {"pl": "", "en": str(data.get("en") or statement), "keywords_pl": "", "keywords_en": words("keywords_en", _TEMPLATE_KEYWORDS_EN)}
    return {
        "pl": str(data.get("pl") or statement), "en": str(data.get("en") or ""),
        "keywords_pl": words("keywords_pl", _TEMPLATE_KEYWORDS_PL), "keywords_en": words("keywords_en", _TEMPLATE_KEYWORDS_EN),
    }


# LaTeX of the template that a writer must not type into a chapter (§XLII.3.4); the verification reports it, and the
# publisher removes it so that one pasted abstract cannot stop the PDF.
FRONT_MATTER = re.compile(
    r"\\(?:begin|end)\{(?:abstract|otherlanguage|document|titlepage)\}|\\(?:documentclass|usepackage|maketitle|"
    r"tableofcontents|selectlanguage|title|author|date)\b"
)
_FRONT_ENVIRONMENT = re.compile(r"\\begin\{(abstract|otherlanguage|titlepage)\}(?:\{[^}]*\})?.*?\\end\{\1\}", re.DOTALL)
_FRONT_LINE = re.compile(
    r"^[ \t]*\\(?:documentclass|usepackage|maketitle|tableofcontents|selectlanguage|title|author|date|begin\{document\}|end\{document\}).*$",
    re.MULTILINE,
)


def _strip_front_matter(body: str) -> str:
    """A chapter without template LaTeX: abstract and language environments, title-page and preamble lines."""
    return _FRONT_LINE.sub("", _FRONT_ENVIRONMENT.sub("", body))


_CHAPTER_PREFIX = re.compile(r"^(?:Rozdzia[łl]|Chapter|Section|Sekcja)\s+[0-9IVXLC]+\s*[:.\-–—]?\s*", re.IGNORECASE)
_MANUAL_NUMBER = re.compile(r"^\d+(?:\.\d+)*\.?\s+")
THESIS_LEVELS = ("section", "subsection", "subsubsection")  # `###`, `####`, deeper, under a `\chapter`
PAPER_LEVELS = ("subsection", "subsubsection", "paragraph")  # under a `\section` (IEEE)


def _chapter_title(title: str) -> str:
    """`Rozdział 3: Metoda` -> `Metoda`: the class numbers its chapters (02 of 27.11 printed "Rozdział 3 Rozdział 3: …")."""
    return _CHAPTER_PREFIX.sub("", title).strip() or title


def _body_headings(body: str, levels: tuple[str, ...]) -> str:
    """Markdown headings of a chapter body as LaTeX sectioning one level below the chapter, without the numbers the
    writer typed (`### 1.1 Cel` -> `\\section{Cel}`; it was a `\\subsection` straight under `\\chapter`, numbered 1.0.1)."""

    def repl(m: re.Match[str]) -> str:
        cmd = levels[min(len(m.group(1)) - 3, len(levels) - 1)]
        numbered = _SECTION_NUMBER.match(m.group(2).strip()) if len(m.group(1)) == 3 else None
        mark = f"ADKSECTION{numbered.group(1)}x{numbered.group(2)}END\n" if numbered else ""
        return f"{mark}\\{cmd}{{{math_in_heading(_MANUAL_NUMBER.sub('', m.group(2).strip()))}}}"

    return re.sub(r"^(#{3,})\s+(.+?)\s*$", repl, body, flags=re.MULTILINE)


_BARE_MATH = re.compile(
    r"\\(?:alpha|beta|gamma|delta|epsilon|varepsilon|zeta|eta|theta|vartheta|iota|kappa|lambda|mu|nu|xi|pi|rho|sigma|"
    r"tau|upsilon|phi|varphi|chi|psi|omega|Gamma|Delta|Theta|Lambda|Xi|Pi|Sigma|Phi|Psi|Omega|leq|geq|le|ge|neq|to|"
    r"infty|times|cdot|pm|in|approx|sim)(?![a-zA-Z])(?:\s*[_^](?:\{[^}]*\}|\w))*"
)


def math_in_heading(title: str) -> str:
    """A math command typed bare in a heading, set in math mode (`Strategia \\varepsilon-greedy` ->
    `Strategia $\\varepsilon$-greedy`). 01 of 13.12 had no PDF: `Missing $ inserted` on such a heading stopped the
    thesis template (§LXXI). A title that already holds math is left as written."""
    if "$" in title or "\\(" in title:
        return title
    return _BARE_MATH.sub(lambda m: f"${m.group(0)}$", title)


_SECTION_NUMBER = re.compile(r"^(\d+)\.(\d+)\.?\s")
_SECTION_TOKEN = re.compile(r"^ADKSECTION(\d+)x(\d+)END$", re.MULTILINE)
SECTION_MARK = "%% adk:"  # `%% adk:3.2` before a section, `%% adk:3` before a chapter: the author's edits map back to thesis.md


def _section_marks(tex: str) -> str:
    """The section tokens of `_body_headings`, after escaping (which would have turned `%` into `\\%`), as comments
    naming the section of thesis.md (`%% adk:3.2`): an imported, edited TeX maps back to its sections."""
    return _SECTION_TOKEN.sub(lambda m: f"{SECTION_MARK}{m.group(1)}.{m.group(2)}", tex)


def _bracket_citations(body: str, keys: set[str]) -> str:
    """`[key]` / `[k1, k2]` the writer typed for keys of the bibliography -> `\\cite{...}` (they printed as text)."""

    def repl(m: re.Match[str]) -> str:
        parts = [p.strip() for p in m.group(1).split(",")]
        return f"\\cite{{{','.join(parts)}}}" if all(p in keys for p in parts) else m.group(0)

    return re.sub(r"\[([A-Za-z][\w:\-]*(?:\s*,\s*[A-Za-z][\w:\-]*)*)\](?!\()", repl, body)


def _short_title(title: str, limit: int = 45) -> str:
    """The running-head title cut at a word, not in the middle of one."""
    if len(title) <= limit:
        return title
    return title[:limit].rsplit(" ", 1)[0].rstrip(" :,;-–—")


METRICS_PER_TABLE = 4  # columns of numbers that stand side by side with readable names


def _table(columns: list[float], header: list[str], rows: list[list[str]], width: str, centered: bool = False) -> list[str]:
    """The lines of a `tabular` exactly as wide as `width`: `columns` are shares of it, the space between columns counted
    in (four columns of 0.23 stood 4.5 mm past the margin, §LXXXI). A cell wraps at words, not justified."""
    gap = f"{width}-{2 * len(columns)}\\tabcolsep"
    spec = "".join(f"p{{{share / sum(columns):.3f}\\dimexpr{gap}\\relax}}" for share in columns)

    def line(cells: list[str]) -> str:
        return " & ".join(
            f"{'\\centering' if centered and i else '\\raggedright'} {cell}" for i, cell in enumerate(cells)
        ) + " \\tabularnewline"  # both redefine `\\\\` inside their cell

    return [f"\\begin{{tabular}}{{{spec}}}", "\\toprule", line([f"\\textbf{{{h}}}" for h in header]), "\\midrule", *map(line, rows), "\\bottomrule", "\\end{tabular}"]


def _results_table(
    rows: list[dict[str, str]], english: bool, labels: dict[str, str] | None = None, width: str = "\\textwidth",
    declared: list[str] | None = None,
) -> str:
    """The results as a reader expects them: methods in rows, metrics in columns, `mean ± std` rounded, label
    `tab:results` (it was the raw CSV with 16 digits and the English title as caption). Empty without tidy rows.
    Of results with settings, the aggregate rows (§LII): the per-setting rows are for the figures and `@setting`.
    Many metrics are split into parts of `METRICS_PER_TABLE`, one under another, each with the methods that have a value
    in it; a metric nobody measured is left out (24.12: 12 metrics side by side, 36 cm past the margin, §LXXXI). Names
    are printed as their `labels`; of the metrics only those the plan `declared`, when they were measured."""
    labels = labels or {}
    tidy = [r for r in aggregate_rows(rows) if r.get("method") and r.get("metric") and is_number(r.get("value"))]
    tidy = [r for r in tidy if r["metric"].strip() in (declared or [])] or tidy
    if not tidy:
        return ""
    metrics = list(dict.fromkeys(r["metric"].strip() for r in tidy))
    cells = {(r["method"].strip(), r["metric"].strip()): r for r in tidy}

    def cell(method: str, metric: str) -> str:
        r = cells.get((method, metric))
        if r is None:
            return "--"
        std = str(r.get("std_dev") or "").strip()
        return format_number(r.get("value", "")) + (f" $\\pm$ {format_number(std)}" if std else "")

    runs = sorted({str(r.get("n_runs") or "").strip() for r in tidy} - {""})
    if english:
        caption = "Results: mean $\\pm$ standard deviation" + (f" over {runs[0]} runs" if len(runs) == 1 else "")
        head = "Method"
    else:
        caption = "Wyniki eksperymentu: średnia $\\pm$ odchylenie standardowe" + (f" z {runs[0]} powtórzeń" if len(runs) == 1 else "")
        head = "Metoda"
    per_table = METRICS_PER_TABLE if width == "\\textwidth" else 2
    parts: list[str] = []
    for start in range(0, len(metrics), per_table):
        some = metrics[start: start + per_table]
        methods = list(dict.fromkeys(r["method"].strip() for r in tidy if r["metric"].strip() in some))
        header = [head, *(_escape_latex_prose(shown(m, labels)) for m in some)]
        body = [[_escape_latex_prose(shown(method, labels)), *(cell(method, m) for m in some)] for method in methods]
        parts.append("\n".join(_table([1.5, *([1.0] * len(some))], header, body, width, centered=True)))
    return "\n".join(
        ["\\begin{table}[htbp]", "\\centering", "\\small", f"\\caption{{{caption}}}", "\\label{tab:results}", "\n\n\\bigskip\n".join(parts), "\\end{table}"]
    )


def _bibliography(body_tex: str, style: str) -> str:
    """Only the works the text cites (`\\nocite{*}` listed all 40 found papers). No citation, no bibliography:
    BibTeX fails on an empty citation list. `\\ref_lit` becomes a `\\cite` when the pointers are resolved."""
    if "\\cite{" not in body_tex and "\\ref_lit{" not in body_tex:
        return ""
    return f"\\bibliographystyle{{{style}}}\n\\bibliography{{references}}"


def _figure_block(fig: str, width: str, caption: str = "", escape: bool = True) -> str:
    """A figure labelled `fig:<stem>`: `\\ref_fig{fig}` in the prose becomes its number. Without the writer's caption
    the file name stands in."""
    stem = Path(fig).stem
    caption = caption or stem.replace("_", " ").replace("-", " ").strip().capitalize()
    return (
        "\\begin{figure}[htbp]\n\\centering\n"
        f"\\includegraphics[width={width},keepaspectratio]{{{fig}}}\n"
        f"\\caption{{{_escape_latex_prose(caption) if escape else caption}}}\n\\label{{fig:{stem}}}\n\\end{{figure}}"
    )


_IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")


def _placed_figures(markdown: str) -> set[str]:
    """Stems of the figures the writer placed with `![caption](figures/x.png)`."""
    return {Path(m.group(2)).stem for m in _IMAGE.finditer(markdown)}


def _inline_figures(body: str, figures: list[str], width: str, placed: set[str] | None = None) -> str:
    """`![caption](figures/x.png)` -> the figure with the writer's caption where the text discusses it (§XLI.5 B3;
    figures were appended at the end of a guessed chapter, captioned with their file name). An image of a file the
    experiment did not produce is dropped here; the pointer check reports it. `placed`: the figures earlier chapters
    show; one is printed once, and every `\\ref_fig` leads to it (24.12: chapter 4 called its own figure 5.2)."""
    placed = set() if placed is None else placed
    by_stem = {Path(f).stem: f for f in figures}

    def repl(m: re.Match[str]) -> str:
        fig = by_stem.get(Path(m.group(2).strip()).stem)
        if not fig or fig in placed:
            return ""
        placed.add(fig)
        return f"\n\n{_figure_block(fig, width, m.group(1).strip(), escape=False)}\n\n"

    return _IMAGE.sub(repl, body)


def _escape_latex_prose(text: str) -> str:
    """Safely convert Markdown inline formatting and escape bare _, &, %, # in LaTeX prose without altering math or LaTeX commands."""
    if not text:
        return ""
    placeholders: dict[str, str] = {}
    # A pointer in backticks printed its value in a code font (02 of 27.11): the value is prose.
    text = re.sub(r"`\s*(\\ref_(?:ast|csv|fig)\{[^}`\n]*\})\s*`", r"\1", text)

    def repl_tag(m: re.Match[str]) -> str:
        token = f"LATEXTOKEN{len(placeholders)}END"
        placeholders[token] = m.group(0)
        return token

    s = text

    # 0. Convert Markdown fenced code blocks ```...``` into safe LaTeX verbatim blocks first
    def repl_codeblock(m: re.Match[str]) -> str:
        body = m.group(1).strip()
        token = f"LATEXTOKEN{len(placeholders)}END"
        placeholders[token] = f"\\begin{{verbatim}}\n{body}\n\\end{{verbatim}}"
        return token

    s = re.sub(r"```[a-zA-Z0-9_-]*\n([\s\S]*?)```", repl_codeblock, s)

    # 1. Protect LaTeX equation/math/table/figure environments first so nothing inside them is altered
    s = re.sub(
        r"\\begin\{(equation\*?|align\*?|math|displaymath|tabular|tikzpicture|verbatim)\}.*?\\end\{\1\}",
        repl_tag,
        s,
        flags=re.DOTALL,
    )
    # 2. Protect display math $$...$$ and \[...\] and inline math $...$ and \(...\)
    s = re.sub(r"\$\$[\s\S]+?\$\$", repl_tag, s)
    s = re.sub(r"\\\[[\s\S]+?\\\]", repl_tag, s)
    s = re.sub(r"\$[^$\n]+\$", repl_tag, s)
    s = re.sub(r"\\\([\s\S]+?\\\)", repl_tag, s)

    # 3. Protect symbolic pointers, citations, labels, refs, and environment boundaries whose arguments must not be escaped
    s = re.sub(
        r"\\(?:ref_ast|ref_csv|ref_fig|ref_lit|cite|ref|eqref|label|begin|end|includegraphics|bibliography|bibliographystyle)\{[^}]*\}",
        repl_tag,
        s,
    )
    # 4. Protect square-bracketed citations or optional args if any, e.g. [1], [htbp]
    s = re.sub(r"\[[0-9a-zA-Z,\s\-=.]+\]", repl_tag, s)

    # Convert Markdown headings and inline formatting (escaping special chars inside their arguments via step below)
    s = re.sub(r"^####+\s+(.+?)\s*$", r"\\paragraph{\1}", s, flags=re.MULTILINE)
    s = re.sub(r"^###\s+(.+?)\s*$", r"\\subsection{\1}", s, flags=re.MULTILINE)
    s = re.sub(r"^##\s+(.+?)\s*$", r"\\section{\1}", s, flags=re.MULTILINE)
    s = re.sub(r"\*\*([^*\n]+)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"`([^`\n]+)`", r"\\texttt{\1}", s)

    # In remaining prose (including inside \texttt{...}, \textbf{...}, \subsection{...}), escape unescaped _, &, %, #, and stray $ or ^
    s = re.sub(r"(?<!\\)_", r"\\_", s)
    s = re.sub(r"(?<!\\)&", r"\\&", s)
    s = re.sub(r"(?<!\\)%", r"\\%", s)
    s = re.sub(r"(?<!\\)#", r"\\#", s)
    s = re.sub(r"(?<!\\)\$", r"\\$", s)
    s = re.sub(r"(?<!\\)\^", r"\\textasciicircum{}", s)

    for token, orig in reversed(list(placeholders.items())):
        s = s.replace(token, orig)
    return s


_TABLE_CAPTION = re.compile(r"^\s*(?:Tabela|Table)\s*:\s*(.+?)\s*(?:\{#(tab:[\w:-]+)\})?\s*$", re.IGNORECASE)
_TABLE_ROW = re.compile(r"^\s*\|.*\|\s*$")
_TABLE_RULE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _column_shares(table: list[list[str]], line_chars: int) -> list[float]:
    """How a line of `line_chars` is shared: every column first gets its longest word, what is left goes by the length of
    the text it holds (up to 36 characters; more wraps)."""
    plain = [[re.sub(r"\\ref_\w+\{[^}]*\}", "00.000", c) for c in column] for column in zip(*table, strict=True)]
    words = [max(len(w) for c in column for w in re.split(r"[\s_/]+", c)) + 2 for column in plain]
    texts = [min(36, max(map(len, column))) + 1 for column in plain]
    left = max(0.0, line_chars - 2.5 * len(plain) - sum(words))
    return [word + left * text / sum(texts) for word, text in zip(words, texts, strict=True)]


def _markdown_tables(body: str, width: str, labels: dict[str, str] | None = None) -> str:
    """Markdown pipe tables -> booktabs tables with fixed column widths (long text wraps), each cell escaped (the
    `tabular` is then kept away from the prose escaping). A line `Tabela: <caption> {#tab:name}` above a table gives
    its caption and label (§XLI.5 B3: the writer's comparison tables printed as raw pipes). A cell that is a name of the code prints its label (§LXXXI)."""
    labels = labels or {}
    lines = body.split("\n")
    out: list[str] = []
    i = 0
    while i < len(lines):
        if i + 1 < len(lines) and _TABLE_ROW.match(lines[i]) and _TABLE_RULE.match(lines[i + 1]):
            above = next((k for k in range(len(out) - 1, -1, -1) if out[k].strip()), -1)  # a blank line may stand between
            caption_match = _TABLE_CAPTION.match(out[above]) if above >= 0 else None
            if caption_match:
                del out[above:]
            header = _cells(lines[i])
            rows: list[list[str]] = []
            i += 2
            while i < len(lines) and _TABLE_ROW.match(lines[i]):
                rows.append(_cells(lines[i]))
                i += 1
            n = len(header)
            table = [[labels.get(c.strip("`* ").replace("\\_", "_"), c) for c in (r + [""] * n)[:n]] for r in [header, *rows]]
            # A page of two columns has room for three; a wider table stands across both.
            star, full = ("*", "\\textwidth") if width == "\\columnwidth" and n > 3 else ("", width)
            out += [
                f"\\begin{{table{star}}}[htbp]", "\\centering", "\\small",
                *([f"\\caption{{{_escape_latex_prose(caption_match.group(1))}}}"] if caption_match else []),
                *([f"\\label{{{caption_match.group(2)}}}"] if caption_match and caption_match.group(2) else []),
                *_table(_column_shares(table, 45 if full == "\\columnwidth" else 85), [_escape_latex_prose(h) for h in table[0]], [[_escape_latex_prose(c) for c in r] for r in table[1:]], full),
                f"\\end{{table{star}}}",
            ]
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)
