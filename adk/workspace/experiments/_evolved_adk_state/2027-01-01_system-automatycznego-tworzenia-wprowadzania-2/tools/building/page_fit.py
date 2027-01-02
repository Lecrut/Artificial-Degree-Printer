r"""Nothing of a document stands outside its margins (§LXXXI).

LaTeX lets a word it cannot break, a wide table or a diagram run into the margin and only notes it in its log
(`Overfull \hbox`). Three things keep the text in: a long name may break after `_`, `/`, `.` and at a new capital; a long
line of code is wrapped; a table or a diagram wider than the text is scaled to it. What is still too wide is read from the
log with its place, a finding for the writer (a long formula is theirs to split)."""

from __future__ import annotations

import re
import textwrap

from adk.tools.building.thesis_layout import SECTION_MARK

TOLERATED_PT = 3.0  # about 1 mm past the margin: nobody sees it
CODE_CHARS = {"thesis": 74, "paper": 46}  # of a verbatim line that fits the text width
BREAK = "\\allowbreak "
# Arguments that are names for LaTeX, not words of the text, and what is typeset by its own rules.
_KEEP = re.compile(
    r"\\(?:label|ref|eqref|pageref|cite|nocite|includegraphics|bibliography|bibliographystyle|bibitem|input|include|url|href|begin|end|vspace|hspace)"
    r"\*?(?:\[[^\]]*\])?\{[^}]*\}"
    r"|\\begin\{(tikzpicture|verbatim|equation\*?|align\*?|gather\*?|multline\*?|displaymath|math)\}[\s\S]*?\\end\{\1\}"
    r"|\$\$[\s\S]*?\$\$|(?<!\\)\$[^$]*\$|\\\[[\s\S]*?\\\]|\\\([\s\S]*?\\\)|(?m:^%.*$)"
)
_NAME = re.compile(r"(?<![\\\w])(?:[\w.:/]|\\_|\\allowbreak )+")  # a run without a space; never the name of a command
_VERBATIM = re.compile(r"(\\begin\{verbatim\}\n)([\s\S]*?)(\n\\end\{verbatim\})")
_WIDE = re.compile(r"(?<!\\begin\{fitwidth\}\n)\\begin\{(tikzpicture|tabular)\}[\s\S]*?\\end\{\1\}")
_LONG_NAME = 14  # characters; a shorter one LaTeX places without help
_OVERFULL = re.compile(r"\.tex:(\d+): Overfull \\hbox \(([\d.]+)pt too wide\)")

# Scales its content down to the line when it is wider. `\csname`: the sanitizer strips a literal `\resizebox`.
FIT_ENVIRONMENT = (
    "\\newsavebox{\\ADKfitbox}\n"
    "\\newenvironment{fitwidth}{\\begin{lrbox}{\\ADKfitbox}}{\\end{lrbox}%\n"
    "  \\ifdim\\wd\\ADKfitbox>\\linewidth\\csname resizebox\\endcsname{\\linewidth}{!}{\\usebox{\\ADKfitbox}}\\else\\usebox{\\ADKfitbox}\\fi}\n"
    "\\tolerance=2000\n\\emergencystretch=3em\n"
    # No page ends inside a hyphenated word (a figure on the next page then stood between its halves) or after one line.
    "\\brokenpenalty=10000\n\\clubpenalty=10000\n\\widowpenalty=10000\n"
)


def _breakable_name(m: re.Match[str]) -> str:
    name = m.group(0).replace(BREAK, "")
    if len(name.replace("\\_", "_")) < _LONG_NAME:
        return name
    name = re.sub(r"(\\_|/|(?<=\w)[.:])(?=[A-Za-z0-9])", lambda s: s.group(1) + BREAK, name)
    return re.sub(r"(?<=[a-z])(?=[A-Z])", lambda _: BREAK, name) if BREAK not in name else name


def _breakable(text: str) -> str:
    kept, last = [], 0
    for m in _KEEP.finditer(text):
        kept += [_NAME.sub(_breakable_name, text[last: m.start()]), m.group(0)]
        last = m.end()
    return "".join([*kept, _NAME.sub(_breakable_name, text[last:])])


def _wrapped_code(m: re.Match[str], width: int) -> str:
    lines = [
        part for line in m.group(2).split("\n")
        for part in (textwrap.wrap(line, width, subsequent_indent=" " * (len(line) - len(line.lstrip()) + 4), drop_whitespace=False, break_on_hyphens=False) or [""])
    ]
    return m.group(1) + "\n".join(lines) + m.group(3)


def fitted(tex: str) -> str:
    """`tex` with its body kept inside the margins. The same text again gives the same result: a repair compiles it anew."""
    start = tex.find("\\begin{document}")
    if start < 0 or "\\ADKfitbox" not in tex[:start]:
        return tex  # not one of our templates
    head, body = tex[:start], tex[start:]
    width = CODE_CHARS["paper" if "{IEEEtran}" in head else "thesis"]
    body = _VERBATIM.sub(lambda m: _wrapped_code(m, width), body)
    body = _WIDE.sub(lambda m: f"\\begin{{fitwidth}}\n{m.group(0)}\n\\end{{fitwidth}}", body)
    return head + _breakable(body)


def overflows(log: str, tex: str) -> list[dict[str, object]]:
    """`{chapter, section, mm, text}` of what still stands more than `TOLERATED_PT` past the margin, the widest first."""
    lines = tex.split("\n")
    widest: dict[int, float] = {}
    for m in _OVERFULL.finditer(log):
        if (points := float(m.group(2))) > TOLERATED_PT:
            widest[int(m.group(1))] = max(points, widest.get(int(m.group(1)), 0.0))
    found = []
    for number, points in sorted(widest.items(), key=lambda item: -item[1]):
        above = lines[: number]
        mark = next((line.removeprefix(SECTION_MARK) for line in reversed(above) if line.startswith(SECTION_MARK)), "")
        chapter, _, section = mark.partition(".")
        text = next((line.strip() for line in reversed(above) if line.strip()), "").replace(BREAK, "")
        found.append({"chapter": chapter, "section": f"{chapter}.{section}" if section else "", "mm": round(points * 0.3515), "text": text[:160]})
    return found
