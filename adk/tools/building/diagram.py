r"""A diagram the writer describes and the code draws (§LXXXI.5).

A model that places boxes in TikZ does not see them: lines ran through boxes and across each other (24.12). The writer
gives only what is connected, under a caption line, as with a table:

    Schemat: Przebieg metody {#fig:przebieg}
    ```diagram
    Dane -> Model: próbki
    Model -> Ocena
    ```

The boxes stand in layers from top to bottom, ordered so that the fewest lines cross; a line longer than one layer has a
free lane in every layer it passes, so none runs through a box. What cannot be drawn clearly is a finding for the writer."""

from __future__ import annotations

import re
import textwrap
from itertools import permutations
from typing import Callable

_LABEL = re.compile(r'\\(?:ref|label)\{(?:fig|tab):[^}\n]*\}|\{#(?:fig|tab):[^}\n]*\}')
FENCE = re.compile(
    r"^[ \t]*(?:Schemat|Diagram)\s*:\s*(?P<caption>.+?)\s*\{#(?P<label>fig:[\w:-]+)\}[ \t]*\n\s*```diagram[ \t]*\n(?P<source>[\s\S]*?)\n[ \t]*```",
    re.IGNORECASE | re.MULTILINE,
)
MAX_BOXES = 14
MAX_LAYERS = 8
_BOX_CM, _LANE_CM = 3.7, 1.0  # the width a box and a passing line take in a layer
_ROW_CM = 2.4
_PORTS_CM = 2.2  # the stretch of a box's edge its lines are spread over
_WORDS_CHARS, _CHAR_CM, _LINE_CM = 16, 0.17, 0.38  # of the words on a line: a row of them, its measures
_HALF_BOX = 0.5  # half the height of the lane a line keeps free beside the boxes of a layer
_EXHAUSTIVE = 6  # places in a layer up to which every order is tried
_SWEEPS = 6

Edge = tuple[str, str, str]


def edges_of(source: str) -> tuple[list[Edge], list[str]]:
    """The connections `(from, to, words)` and the lines that are none. `A -> B -> C` is two of them."""
    edges: list[Edge] = []
    unread = []
    for line in filter(None, (raw.strip() for raw in source.splitlines())):
        path, _, words = line.partition(":")
        boxes = [b.strip(" []\"") for b in re.split(r"\s*(?:-+>|→)\s*", path)]
        if len(boxes) < 2 or not all(boxes) or any(a == b for a, b in zip(boxes, boxes[1:])):
            unread.append(line)
            continue
        edges += [(a, b, words.strip()) for a, b in zip(boxes, boxes[1:])]
    return edges, unread


def _layers(edges: list[Edge]) -> tuple[dict[str, int], list[tuple[str, str, str, str]]]:
    """The layer of every box and the lines `(upper, lower, words, arrow)`: a connection that closes a loop is drawn
    upwards, and two boxes connected both ways share one line."""
    boxes = list(dict.fromkeys(box for a, b, _ in edges for box in (a, b)))
    below: dict[str, list[str]] = {box: [] for box in boxes}

    def reaches(start: str, goal: str) -> bool:
        return start == goal or any(reaches(n, goal) for n in below[start])

    lines: dict[tuple[str, str], tuple[str, str]] = {}
    for a, b, words in edges:
        up = reaches(b, a)
        pair = (b, a) if up else (a, b)
        if pair in lines:
            said, arrow = lines[pair]
            lines[pair] = (" / ".join(dict.fromkeys(filter(None, (said, words)))), arrow if arrow == ("<-" if up else "->") else "<->")
            continue
        below[pair[0]].append(pair[1])
        lines[pair] = (words, "<-" if up else "->")
    layer = dict.fromkeys(boxes, 0)
    for _ in boxes:
        for a, b in lines:
            layer[b] = max(layer[b], layer[a] + 1)
    return layer, [(a, b, words, arrow) for (a, b), (words, arrow) in lines.items()]


def _crossings(upper: list[str], lower: list[str], links: list[tuple[str, str]]) -> int:
    ends = [(upper.index(a), lower.index(b)) for a, b in links if a in upper and b in lower]
    return sum((a - c) * (b - d) < 0 for i, (a, b) in enumerate(ends) for c, d in ends[i + 1:])


def _placed(edges: list[Edge]) -> tuple[list[list[str]], list[tuple[list[str], str, str]], int]:
    """The rows of places (boxes and the lanes of long lines), the lines as paths over places, the crossings left."""
    layer, lines = _layers(edges)
    rows: list[list[str]] = [[] for _ in range(max(layer.values()) + 1)]
    for box, level in layer.items():
        rows[level].append(box)
    paths = []
    for number, (a, b, words, arrow) in enumerate(lines):
        lanes = [f"\0{number}.{level}" for level in range(layer[a] + 1, layer[b])]
        for level, lane in enumerate(lanes, layer[a] + 1):
            rows[level].append(lane)
        paths.append(([a, *lanes, b], words, arrow))
    links = [(p, q) for path, _, _ in paths for p, q in zip(path, path[1:])]

    def cost(at: int, row: list[str]) -> tuple[int, float]:
        near = [rows[k] for k in (at - 1, at + 1) if 0 <= k < len(rows)]
        crossed = (_crossings(near[0], row, links) if at else 0) + (_crossings(row, rows[at + 1], links) if at + 1 < len(rows) else 0)
        middle = {p: k - (len(r) - 1) / 2 for r in (*near, row) for k, p in enumerate(r)}
        return crossed, sum(abs(middle[a] - middle[b]) for a, b in links if a in middle and b in middle and (a in row) != (b in row))

    for _ in range(_SWEEPS):
        before = [list(r) for r in rows]
        for at, row in enumerate(rows):
            if len(row) <= _EXHAUSTIVE:
                options = [list(o) for o in permutations(row)]
            else:
                options = [row] + [[*row[:i], row[j], *row[i + 1: j], row[i], *row[j + 1:]] for i in range(len(row)) for j in range(i + 1, len(row))]
            rows[at] = min([row, *options], key=lambda option: cost(at, option))
        if rows == before:
            break
    return rows, paths, sum(_crossings(u, w, links) for u, w in zip(rows, rows[1:]))


def problems_of(source: str) -> list[str]:
    """Why the description cannot be drawn clearly, in words for the writer; empty when it can."""
    edges, unread = edges_of(source)
    if unread:
        return [f"these lines are not `<box> -> <box>: <words>`: {'; '.join(unread[:3])}"]
    if len(edges) < 2:
        return ["it has fewer than two connections"]
    boxes = {box for a, b, _ in edges for box in (a, b)}
    if len(boxes) > MAX_BOXES:
        return [f"it has {len(boxes)} boxes, more than {MAX_BOXES}: split it into an overview and a diagram of one part"]
    rows, _, crossings = _placed(edges)
    found = []
    if len(rows) > MAX_LAYERS:
        found.append(f"its longest path has {len(rows)} boxes, more than {MAX_LAYERS}: join steps or split it")
    if crossings:
        found.append(f"{crossings} of its lines cross in every arrangement: leave out a connection that follows from the others, or split it")
    return found


def _ports(paths: list[tuple[list[str], str, str]], place: dict[str, tuple[float, float]], end: int) -> dict[int, float]:
    """Where along the edge of its box each line starts (`end` 0) or ends (-1): side by side, in the order they go."""
    ports: dict[int, float] = {}
    for box in {path[end] for path, _, _ in paths}:
        beside = 1 if end == 0 else -2
        mine = sorted((k for k, (path, _, _) in enumerate(paths) if path[end] == box), key=lambda k: place[paths[k][0][beside]][0])
        step = min(0.8, _PORTS_CM / max(1, len(mine) - 1))
        ports |= {k: place[box][0] + (i - (len(mine) - 1) / 2) * step for i, k in enumerate(mine)}
    return ports


def _words_place(segments: list[tuple[float, float, float, float]], own: int, size: tuple[float, float], taken: list[tuple[float, float, float, float]]) -> float:
    """How far along its segment the words cover the least of the other words and lines."""
    x1, y1, x2, y2 = segments[own]

    def covered(at: float) -> tuple[float, float]:
        x, y, (w, h) = x1 + at * (x2 - x1), y1 + at * (y2 - y1), size
        words = sum(max(0.0, (w + tw) / 2 - abs(x - tx)) * max(0.0, (h + th) / 2 - abs(y - ty)) for tx, ty, tw, th in taken)
        crossed = 0
        for k, (a, b, c, d) in enumerate(segments):
            if k != own and min(b, d) < y < max(b, d):
                crossed += abs(a + (y - b) / (d - b) * (c - a) - x) < w / 2
        return 10 * words + crossed, abs(at - 0.5)

    return min((k / 20 for k in range(5, 16)), key=covered)


def tikz(source: str, escape: Callable[[str], str]) -> str:
    """The drawing; `escape` makes the words of the writer safe for LaTeX. Empty when nothing is connected."""
    edges, _ = edges_of(source)
    if not edges:
        return ""
    rows, paths, _ = _placed(edges)
    place: dict[str, tuple[float, float]] = {}
    for level, row in enumerate(rows):
        widths = [_LANE_CM if p.startswith("\0") else _BOX_CM for p in row]
        x = -sum(widths) / 2
        for p, w in zip(row, widths):
            place[p] = (x + w / 2, -level * _ROW_CM)
            x += w
    names = {p: f"b{k}" for k, p in enumerate(p for p in place if not p.startswith("\0"))}
    starts, ends = _ports(paths, place, 0), _ports(paths, place, -1)
    routes = []
    for k, (path, _, _) in enumerate(paths):
        points = [(starts[k], place[path[0]][1] - _HALF_BOX)]
        for lane in path[1:-1]:
            x, y = place[lane]
            points += [(x, y + _HALF_BOX), (x, y - _HALF_BOX)]
        routes.append([*points, (ends[k], place[path[-1]][1] + _HALF_BOX)])
    # The words stand on the first piece of a line, over everything that is drawn before them.
    segments = [(*route[0], *route[1]) for route in routes]
    notes, taken = [], []
    for k, (_, words, _) in enumerate(paths):
        if not words:
            continue
        lines = [words] if "$" in words else textwrap.wrap(words, _WORDS_CHARS, break_long_words=False)
        size = (max(map(len, lines)) * _CHAR_CM, len(lines) * _LINE_CM)
        x1, y1, x2, y2 = segments[k]
        at = _words_place(segments, k, size, taken)
        x, y = x1 + at * (x2 - x1), y1 + at * (y2 - y1)
        taken.append((x, y, *size))
        said = " \\\\ ".join(escape(line) for line in lines)
        notes.append(f"\\node[words] at ({x:.2f},{y:.2f}) {{{said}}};")
    tips = {"->": "-{Stealth}", "<-": "{Stealth}-", "<->": "{Stealth}-{Stealth}"}
    return "\n".join([
        "\\begin{tikzpicture}[box/.style={draw, rounded corners=2pt, fill=black!4, align=center, text width=2.9cm, minimum height=1cm, "
        "inner ysep=1pt, font=\\small}, words/.style={fill=white, inner sep=1.5pt, align=center, font=\\footnotesize}]",
        *(f"\\draw[{tips[arrow]}, rounded corners=3pt] " + " -- ".join(f"({x:.2f},{y:.2f})" for x, y in route) + ";" for route, (_, _, arrow) in zip(routes, paths)),
        *(f"\\node[box] ({names[p]}) at ({x:.2f},{y:.2f}) {{{escape(p)}}};" for p, (x, y) in place.items() if p in names),
        *notes,
        "\\end{tikzpicture}",
    ])


def plain_labels(markdown: str) -> str:
    """`fig:a\\_b` in a label or a reference as `fig:a_b`: a label is a name, not text. Escaped, the diagram was not
    recognised and its `\\ref` stopped the PDF (27.12)."""
    return _LABEL.sub(lambda m: m.group(0).replace("\\_", "_"), markdown)


def drawn(markdown: str, escape: Callable[[str], str]) -> str:
    """`markdown` with every described diagram as a figure with its caption and label."""
    def figure(m: re.Match[str]) -> str:
        picture = tikz(m.group("source"), escape)
        return (
            f"\n\\begin{{figure}}[htbp]\n\\centering\n{picture}\n\\caption{{{m.group('caption')}}}\n\\label{{{m.group('label')}}}\n\\end{{figure}}\n"
            if picture else ""
        )

    return FENCE.sub(figure, plain_labels(markdown))
