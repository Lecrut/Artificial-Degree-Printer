"""What is really on a chart, read from matplotlib's own objects when the project saves it (§LXXXI).

24.12: the thesis printed a chart of a metric that was 0 everywhere, an empty frame, with `adk_harness` on its axis. An
image shows that to a person only; the figure object says it exactly: which marks it holds, their values, every text and
what falls outside the canvas. `experiment_runner` installs this in the process that draws (a file of its own: the
project's workspace may hold another `adk`), and reads the report the process leaves."""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

REPORT = "figure_problems.json"  # in the workspace's logs/
_IDENTIFIER = re.compile(r"\b[A-Za-z0-9]+(?:_[A-Za-z0-9]+)+\b")
_MARGIN_IN = 0.05  # inches a text may stand past the canvas before it is reported


def _finite(values: Any) -> list[float]:
    found = []
    for v in values:
        try:
            number = float(v)
        except (TypeError, ValueError):
            continue
        if math.isfinite(number):
            found.append(number)
    return found


def _shows_nothing(ax: Any) -> bool:
    """An axes without one visible mark: bars of height 0, lines and points without values or only zeros."""
    if ax.images or ax.tables:
        return False
    for bar in ax.patches:
        size = _finite([bar.get_width(), bar.get_height()]) if hasattr(bar, "get_height") else [1.0, 1.0]
        if len(size) == 2 and all(size):
            return False
    for line in ax.lines:  # a reference line (`axhline`) spans the frame, not the data
        if all(line.get_transform().contains_branch_seperately(ax.transData)) and any(_finite(line.get_ydata())):
            return False
    for marks in ax.collections:
        if type(marks).__name__ == "PathCollection":  # a scatter: its points are the offsets
            if any(_finite(n for point in marks.get_offsets() for n in point)):
                return False
        elif type(marks).__name__ == "QuadMesh" or any(len(path.vertices) for path in marks.get_paths()):
            return False
    return True


def problems_of(fig: Any, tight: bool = False) -> list[dict[str, str]]:
    """`{kind, detail}` of everything wrong with the figure: `empty`, `identifiers` in its texts, a `title`
    beside the caption of the document, `cut` by the canvas."""
    found: list[dict[str, str]] = []
    if any(ax.axison and _shows_nothing(ax) for ax in fig.axes) or not fig.axes:
        found.append({"kind": "empty", "detail": ""})
    fig.canvas.draw()
    texts = [t.get_text() for t in fig.findobj(lambda a: hasattr(a, "get_text") and a.get_visible())]
    names = list(dict.fromkeys(n for t in texts for n in _IDENTIFIER.findall(re.sub(r"\$[^$]*\$", " ", str(t)))))
    if names:
        found.append({"kind": "identifiers", "detail": ", ".join(names[:12])})
    # The document prints a caption under the figure: a title above says it twice. Of several panels, a title tells them apart.
    panels = [ax for ax in fig.axes if ax.axison and ax.get_label() != "<colorbar>"]
    title = fig.get_suptitle() or (panels[0].get_title() if len(panels) == 1 else "")
    if title.strip():
        found.append({"kind": "title", "detail": title.strip()})
    if not tight:
        box, page = fig.get_tightbbox(), fig.bbox_inches
        if min(box.x0, box.y0) < -_MARGIN_IN or box.x1 > page.x1 + _MARGIN_IN or box.y1 > page.y1 + _MARGIN_IN:
            found.append({"kind": "cut", "detail": ""})
    return found


def install(report: Path) -> None:
    """From now on every `savefig` of this process is judged; the problems are in `report`. A figure that cannot be read
    is saved as it is: the watch never breaks the drawing."""
    from matplotlib.figure import Figure

    seen: dict[str, list[dict[str, str]]] = {}
    save = Figure.savefig

    def savefig(self: Any, fname: Any, *args: Any, **kwargs: Any) -> Any:
        try:
            if isinstance(fname, (str, Path)):
                seen[Path(fname).name] = problems_of(self, kwargs.get("bbox_inches") == "tight")
                report.write_text(json.dumps(seen), encoding="utf-8")
        except Exception:  # noqa: BLE001 - see the docstring
            pass
        return save(self, fname, *args, **kwargs)

    Figure.savefig = savefig  # type: ignore[method-assign]
