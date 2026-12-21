"""Publishing a finished benchmark task: run the declared experiment once more, compile the thesis (LaTeX, PDF,
HTML) from the workspace, and lay the task folder out as `code/`, `thesis/`, `results/`, `logs/`. Split from
`thesis_publisher` (rendering) on 2026-11-21."""

from __future__ import annotations

import os
import re
import shutil
import time
from pathlib import Path
from typing import Any

from adk.core.workspace_files import THESIS_FILE, RESULTS_FILE
from adk.benchmarks.tasks import BenchmarkTaskSpec
from adk.tools.building.experiment_runner import execute_workspace_experiment
from adk.tools.building.pdf_rescue import compile_without_broken_chapters, first_error
from adk.core.logger import get_process_logger
from adk.tools.building.thesis_publisher import (
    build_latex_source,
    compile_latex_to_pdf,
    render_thesis_html,
)
from adk.tools.verification.ref_compiler import compile_symbolic_references

# Private helper: strip unresolved symbolic tags (e.g. @SYM:...) from compiled LaTeX text.
_UNRESOLVED_TAG_RE = re.compile(r'@SYM:\w+[^\s]*')


def _sanitize_unresolved_latex_tags(text: str) -> str:
    """Replace unresolved symbolic reference tags with empty strings in LaTeX text."""
    return _UNRESOLVED_TAG_RE.sub('', text)


# F8 (§LVII.6): one table of where a workspace file goes in the result folder. `organize_benchmark_output_bundle` moves
# by it and `resume._unbundle` puts back by it, so a file added here is packed and restored alike (a file known to only
# one side was lost on resume: the papers, 02 of 4.12, §LVI P6).
# (workspace path, path in the result folder, restored on resume: False for what the run renders again or only logs)
BUNDLE_MANIFEST: tuple[tuple[str, str, bool], ...] = (
    ("thesis.md", "thesis/thesis.md", True),
    ("references.bib", "thesis/references.bib", True),
    ("thesis.pdf", "thesis/thesis.pdf", False),
    ("thesis.html", "thesis/thesis.html", False),
    ("thesis.compiled.md", "thesis/thesis.compiled.md", False),
    ("thesis.tex", "thesis/thesis.tex", False),
    ("thesis.compiled.tex", "thesis/thesis.compiled.tex", False),
    ("results.csv", "results/results.csv", True),
    ("figures", "results/figures", True),
    ("literature.json", "literature.json", True),
    ("abstract.json", "abstract.json", True),
    ("llm_interactions.md", "logs/llm_interactions.md", False),
    ("llm_interactions.jsonl", "logs/llm_interactions.jsonl", False),
    ("agent_trace.jsonl", "logs/agent_trace.jsonl", False),
)
# By pattern, both ways too: the code with its package paths is moved to code/, the template's class files are copied
# to thesis/.
CODE_DIR = "code"
CLASS_DIR, CLASS_PATTERNS = "thesis", ("*.cls", "*.sty")


def _entry_file(w_dir: Path, code_dir: str, entrypoint: str | None) -> str:
    rel = str(entrypoint or "").partition(":")[0]
    if not rel:
        return ""
    moved = Path(code_dir) / rel
    return str(moved if moved.exists() else w_dir / rel)


def publish_workspace_thesis_bundle(
    spec: BenchmarkTaskSpec,
    workspace_dir: str | Path,
    evolution_summary: dict[str, Any] | None = None,
    template_name: str | None = None,
    thesis_type: str | None = None,
    entrypoint: str | None = None,
    plots: str | None = None,
) -> dict[str, Any]:
    """Execute generated code & plot script, compile symbolic references in .md and .tex, and render thesis.pdf + thesis.html.

    `entrypoint` is the plan's declaration (`path.py:function`); the experiment runs through it, as during the run,
    followed by the plan's declared figures function `plots` (§XIII F2)."""
    w_dir = Path(workspace_dir).resolve()
    w_dir.mkdir(parents=True, exist_ok=True)

    # Run the declared entrypoint (and figures) so results.csv and the figures are whatever they just wrote.
    experiment = execute_workspace_experiment(w_dir, entrypoint=entrypoint, plots=plots)

    # Ensure figures directory exists before build_latex_source (LaTeX may reference figures).
    (w_dir / "figures").mkdir(parents=True, exist_ok=True)

    # A live run keeps the CSV that train_and_evaluate just wrote. Touching mtime
    # without a successful run made a hand-written table look fresh.
    if experiment.get("ok") and not experiment.get("skipped"):
        now_ts = time.time() + 2.0
        csv_file = w_dir / RESULTS_FILE
        if csv_file.exists():
            os.utime(csv_file, (now_ts, now_ts))

    # 3. Ensure all chapters exist in thesis.md, generate thesis.tex, and compile both symbolically
    tex_path = w_dir / "thesis.tex"
    pdf_path = w_dir / "thesis.pdf"
    html_path = w_dir / "thesis.html"
    md_comp: dict[str, Any] = {"status": "SKIPPED", "resolved_references": {}}
    pdf_report: dict[str, Any] = {"status": "ok"}
    tex_comp: dict[str, Any] = {"status": "SKIPPED", "resolved_references": {}}
    organized: dict[str, str] = {}

    try:
        md_path = w_dir / THESIS_FILE
        tex_path = build_latex_source(spec, w_dir, template_name=template_name, thesis_type=thesis_type)

        md_comp = compile_symbolic_references(md_path, w_dir, write_compiled=True)
        tex_comp = compile_symbolic_references(tex_path, w_dir, write_compiled=True)

        # Always write compiled .md and .tex (sanitizing any unresolved symbolic tags so Tectonic LaTeX template compilation always succeeds)
        compiled_md = w_dir / "thesis.compiled.md"
        if not compiled_md.exists() and md_comp.get("compiled_text"):
            compiled_md.write_text(md_comp["compiled_text"], encoding="utf-8")

        compiled_tex = w_dir / "thesis.compiled.tex"
        sanitized_tex_text = _sanitize_unresolved_latex_tags(tex_comp.get("compiled_text", ""))
        if sanitized_tex_text:
            compiled_tex.write_text(sanitized_tex_text, encoding="utf-8")

        # 4. Render thesis.pdf: compile thesis.compiled.tex to genuine academic LaTeX PDF (ThesisPLodz.cls or IEEEtran.cls)
        compiled_ok = False
        if compiled_tex.exists():
            compiled_ok = compile_latex_to_pdf(compiled_tex, output_pdf=pdf_path)

        # A chapter that does not compile leaves the PDF without its text, not without the thesis (§LXX). The template
        # stays: the IEEE paper fallback printed an engineering thesis as a conference paper and hid the first error.
        if not compiled_ok or not pdf_path.exists() or pdf_path.stat().st_size < 1000:
            tectonic_log = w_dir / "logs" / "tectonic.log"
            read_log = lambda: tectonic_log.read_text(encoding="utf-8", errors="replace") if tectonic_log.exists() else ""  # noqa: E731
            error = first_error(read_log(), compiled_tex.name) if compiled_tex.exists() else None
            rescued, excluded = (
                compile_without_broken_chapters(compiled_tex, pdf_path, compile_latex_to_pdf, read_log) if compiled_tex.exists() else (False, [])
            )
            pdf_report = {
                "status": "partial" if rescued else "failed",
                "first_error": {"line": error[0], "error": error[1][:300]} if error else None,
                "excluded_chapters": excluded,
            }
            get_process_logger().log_event("PDF_FAILED", **pdf_report)

        html_path = render_thesis_html(
            spec=spec,
            workspace_dir=w_dir,
            compiled_md_text=md_comp.get("compiled_text", ""),
            resolved_refs=md_comp.get("resolved_references", {}),
            evolution_summary=evolution_summary,
        )
    finally:
        # 5. Always organize output artifacts into clean subdirectories: code/, thesis/, results/, logs/
        organized = organize_benchmark_output_bundle(w_dir, spec)

    # Final PDF existence check: if the returned pdf_path does not exist on disk, log and mark as not_produced.
    final_pdf_path = Path(organized.get("pdf_path", str(pdf_path)))
    if not final_pdf_path.exists():
        get_process_logger().log_event("PDF_NOT_PRODUCED", path=str(final_pdf_path))
        pdf_report["status"] = "not_produced"

    return {
        "workspace_dir": str(w_dir),
        "code_dir": organized.get("code_dir", str(w_dir / "code")),
        "thesis_dir": organized.get("thesis_dir", str(w_dir / "thesis")),
        "results_dir": organized.get("results_dir", str(w_dir / "results")),
        "logs_dir": organized.get("logs_dir", str(w_dir / "logs")),
        # The file of the declared entrypoint: root modules are moved to code/, modules in packages stay.
        "runner_script": _entry_file(w_dir, str(organized.get("code_dir", w_dir / "code")), entrypoint),
        "pdf_path": str(final_pdf_path),
        "tex_path": organized.get("tex_path", str(tex_path)),
        "compiled_tex_path": str(w_dir / "thesis" / "thesis.compiled.tex"),
        "compiled_md_path": str(w_dir / "thesis" / "thesis.compiled.md"),
        "html_path": organized.get("html_path", str(html_path)),
        "chart_pdf": str(w_dir / "results" / "figures" / "comparison_chart.pdf"),
        "chart_png": str(w_dir / "results" / "figures" / "comparison_chart.png"),
        "pdf": pdf_report,
        "symbolic_status": md_comp["status"],
        "tex_symbolic_status": tex_comp["status"],
        "resolved_references_count": len(md_comp.get("resolved_references", {})),
        "llm_interactions_md": organized.get("llm_interactions_md", str(w_dir / "logs" / "llm_interactions.md")),
        "llm_interactions_jsonl": organized.get("llm_interactions_jsonl", str(w_dir / "logs" / "llm_interactions.jsonl")),
    }


def organize_benchmark_output_bundle(task_dir: Path | str, spec: BenchmarkTaskSpec | None = None) -> dict[str, str]:
    """Organize raw benchmark workspace into clean English subdirectories: code/, thesis/, results/, logs/."""
    root = Path(task_dir).resolve()
    if not root.exists():
        return {}

    code_dir = root / CODE_DIR
    thesis_dir = root / "thesis"
    results_dir = root / "results"
    logs_dir = root / "logs"

    for d in (code_dir, thesis_dir, results_dir, logs_dir):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Code files (*.py) with their package paths (2026-11-20: only the root was copied, `src/` was lost and
    # `code/` stayed empty).
    not_code = {CODE_DIR, "thesis", "results", "logs", "evolved_adk", "figures", "__pycache__", ".ruff_cache"}
    for p in sorted(root.rglob("*.py")):
        rel = p.relative_to(root)
        if not p.is_file() or not_code & set(rel.parts) or p.name == "adk_benchmark_summary.py":
            continue
        dest = code_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            dest.unlink()
        shutil.move(str(p), str(dest))
        for parent in rel.parents:  # a package directory left empty by the move
            if parent != Path(".") and (root / parent).is_dir() and not any((root / parent).iterdir()):
                (root / parent).rmdir()

    # 2. The files of the manifest: thesis sources and renderings, results, figures, logs.
    for src_rel, dest_rel, _restored in BUNDLE_MANIFEST:
        src, dest = root / src_rel, root / dest_rel
        if src == dest or not src.exists():
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.is_dir():
            shutil.rmtree(dest)
        elif dest.exists():
            dest.unlink()
        shutil.move(str(src), str(dest))
    if (results_dir / "figures").is_dir():  # the thesis compiles from thesis/ and needs its figures there
        shutil.copytree(str(results_dir / "figures"), str(thesis_dir / "figures"), dirs_exist_ok=True)

    # 3. The template's class files are copied: the workspace keeps them for a later compilation.
    for cls_p in [p for pattern in CLASS_PATTERNS for p in root.glob(pattern)]:
        if cls_p.is_file():
            dest = root / CLASS_DIR / cls_p.name
            if dest.exists():
                dest.unlink()
            shutil.copy2(str(cls_p), str(dest))

    # 4. One PDF of the thesis: thesis/thesis.pdf. A copy in the task folder went out of step with it
    # (2026-11-18), so we clean up any stray compiled PDF files that are not the canonical one.
    for stray_pdf in list(root.glob("thesis.compiled.pdf")) + list(thesis_dir.glob("thesis.compiled.pdf")):
        if stray_pdf.exists():
            stray_pdf.unlink()

    # 5. Generate root README.md
    task_id = spec.task_id if spec else root.name
    title_pl = spec.title_pl if spec else "Zadanie Benchmarkowe ADK"
    domain = spec.domain if spec else "Computer Science / Neuro-Symbolic AI"
    readme_content = f"""# [{task_id}] {title_pl}

**Domain:** {domain}

## Clean Directory Structure:
- `thesis/`: Complete academic degree thesis ([thesis.pdf](thesis/thesis.pdf), HTML preview, LaTeX source, BibTeX)
- `code/`: Verified source code, unit tests, and standalone runner script (`code/run_experiment.py`)
- `results/`: Empirical benchmark data (`results/results.csv`) and vector plots (`results/figures/`)
- `logs/`: Complete LLM reasoning decisions, prompts, and payload traces (`logs/llm_interactions.md`)
"""
    (root / "README.md").write_text(readme_content, encoding="utf-8")

    return {
        "code_dir": str(code_dir),
        "thesis_dir": str(thesis_dir),
        "results_dir": str(results_dir),
        "logs_dir": str(logs_dir),
        "pdf_path": str(thesis_dir / "thesis.pdf"),
        "html_path": str(thesis_dir / "thesis.html"),
        "tex_path": str(thesis_dir / "thesis.tex"),
        "llm_interactions_md": str(logs_dir / "llm_interactions.md"),
        "llm_interactions_jsonl": str(logs_dir / "llm_interactions.jsonl"),
    }
