"""Characters a document cannot carry. A model that writes LaTeX inside a JSON string loses every backslash that JSON reads as
an escape: `$\\bar{r}$` arrives as a backspace followed by `ar{r}`, `\\tau` as a tab, `\\frac` as a form feed. XeTeX then refuses
the file ("Text line contains an invalid character") and the PDF is not built, with nothing in the error to say which line."""

from __future__ import annotations

import re
from pathlib import Path

_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_CONTEXT = 30

_FOREIGN = re.compile(
    "["
    "\u3000-\u303f"
    "\u3400-\u4dbf"
    "\u4e00-\u9fff"
    "\uac00-\ud7af"
    "\uf900-\ufaff"
    "\U00020000-\U0002a6df"
    "\U0002a6f0-\U0002b73f"
    "\U0002b740-\U0002b81f"
    "\U0002b820-\U0002ceaf"
    "\U0002ceaf-\U0002ebef"
    "\U0002f800-\U0002fa1f"
    "\U00030000-\U0003134f"
    "]"
)


def control_characters(path: Path) -> list[tuple[int, str, str]]:
    """`(line, code of the character, the text around it)` for every line of the file that holds a control character other
    than tab, newline and carriage return; the first one of each line."""
    found: list[tuple[int, str, str]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if match := _CONTROL.search(line):
            near = line[max(0, match.start() - _CONTEXT):match.end() + _CONTEXT]
            found.append((number, f"\\x{ord(match.group()):02x}", _CONTROL.sub("<CTRL>", near)))
    return found


def foreign_script_characters(path: Path) -> list[tuple[int, str, str]]:
    """Return (line, hex_code, context) for every line containing CJK or other non-Latin script characters.

    Detects characters in CJK Unified Ideographs, CJK Extension A, CJK Compatibility
    Ideographs, CJK Symbols and Punctuation, Hangul Syllables, and supplementary
    CJK Extension blocks B through I.
    """
    found: list[tuple[int, str, str]] = []
    for number, line in enumerate(
        path.read_text(encoding="utf-8", errors="replace").splitlines(), 1
    ):
        if match := _FOREIGN.search(line):
            near = line[
                max(0, match.start() - _CONTEXT) : match.end() + _CONTEXT
            ]
            found.append(
                (
                    number,
                    f"\\u{ord(match.group()):04x}",
                    _FOREIGN.sub("<FOREIGN>", near),
                )
            )
    return found
