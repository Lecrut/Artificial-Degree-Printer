"""The thesis of a run as it stands now, as LaTeX that compiles: the zip of „Eksportuj i wstrzymaj” without the pause.

The harness keeps `thesis.tex` only once it builds the PDF, after the defense. Here the same export (`_export_thesis`)
runs on a copy of the sandbox, so the run going on in it is not touched. The viewer calls it for a live run.

    .venv/Scripts/python.exe scripts/export_latex.py <sandbox> <output.zip>
"""

from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from adk.orchestration.run.pause import EXPORT_DIR, EXPORT_ZIP  # noqa: E402
from adk.orchestrator import NeuroSymbolicOrchestrator  # noqa: E402

_LEFT_OUT = shutil.ignore_patterns("logs", "__pycache__", ".*cache", ".git", "node_modules", "thesis.pdf")


def main() -> None:
    sandbox, output = Path(sys.argv[1]), Path(sys.argv[2])
    with tempfile.TemporaryDirectory(prefix="adk_latex_") as tmp:
        root = Path(tmp)
        (root / "state").mkdir()
        for path in (sandbox / "state").glob("*.json"):
            shutil.copy2(path, root / "state" / path.name)
        shutil.copytree(sandbox / "workspace", root / "workspace", ignore=_LEFT_OUT)
        if NeuroSymbolicOrchestrator(adk_root=root, provider="mock")._export_thesis() is None:
            raise SystemExit("no thesis to export")
        shutil.copy2(root / "state" / EXPORT_DIR / EXPORT_ZIP, output)


if __name__ == "__main__":
    main()
