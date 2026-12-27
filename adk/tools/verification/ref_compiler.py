from __future__ import annotations

import ast
import csv
import difflib
import math
import re
from pathlib import Path
from typing import Any

from adk.core.workspace_files import RESULTS_FILE
from adk.core.models import resolve_adk_path
from adk.tools.verification.contract_check import code_reads, workspace_trees
from adk.tools.verification.findings import POINTER, TEXT, Finding
from adk.tools.verification.labels import labels_of
from adk.tools.verification.results_format import SETTING, canonical_setting, row_key, split_selector
from adk.tools.verification.test_runner import iter_workspace_python_files


_CSV_POINTER = r"\\ref_csv\{([^:}\n{]+):([^}\n{]+)\}"


_CLAIMS_NAMED = 40  # in the message about a pointer to none of them; a paper with tables has hundreds of cells


def _literature_claims(workspace: Path) -> dict[str, dict[str, str]]:
    """key -> {claim id, or the id of a table's cell -> the number the paper reports} from the run's paper cards (§XLI.5 A3, §LXXIX)."""
    from adk.tools.building.literature_engine import load_papers

    return {
        str(p.get("key")): {
            **{str(c.get("id")): str(c.get("number")) for c in p.get("claims") or [] if isinstance(c, dict)},
            **{cell: value for t in p.get("tables") or [] for cell, value in t["cells"].items()},
        }
        for p in load_papers(workspace) if p.get("key")
    }


def is_number(value: Any) -> bool:
    try:
        return math.isfinite(float(str(value).strip()))
    except ValueError:
        return False


def _constant_text(value: Any, labels: dict[str, str]) -> str:
    """A constant as prose: a list is its items with commas, not Python (24.12 printed `['01_rl_tictactoe', …]` across
    the margin), and a name with a label is that label."""
    if isinstance(value, (list, tuple, set, frozenset)):
        return ", ".join(_constant_text(v, labels) for v in value)
    return labels.get(value, value) if isinstance(value, str) else str(value)


def format_number(value: Any) -> str:
    """A result as a thesis prints it: an integer stays whole, a fraction gets three decimals, a tiny one two
    significant digits (02 of 27.11 printed `0.8367806122448979`). Anything that is not a number is returned as is."""
    try:
        x = float(str(value).strip())
    except ValueError:
        return str(value)
    if x.is_integer() and abs(x) < 1e9:
        return str(int(x))
    return f"{x:.3f}" if abs(x) >= 0.01 else f"{x:.2g}"


def _lookup_ast_value(py_file: Path, symbol_name: str) -> tuple[bool, Any]:
    """Extract constant value or function/class signature from a Python file's AST."""
    # `is_file`, not `exists`: a pointer like `ref_ast{src:evaluation.py:f}` names the DIRECTORY `src`, and reading
    # a directory raised PermissionError on Windows, which crashed the 2026-11-15 run (pointers come from the model:
    # a wrong one is a finding, never an exception).
    if not py_file.is_file():
        return False, f"File '{py_file.name}' does not exist" + (" (it is a directory, not a file)" if py_file.is_dir() else "")
    try:
        import warnings
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=SyntaxWarning)
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    except SyntaxError as exc:
        return False, f"SyntaxError in '{py_file.name}': {exc}"

    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == symbol_name:
                    try:
                        return True, ast.literal_eval(node.value)
                    except (ValueError, TypeError):
                        return True, ast.unparse(node.value)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == symbol_name:
            if node.value is not None:
                try:
                    return True, ast.literal_eval(node.value)
                except (ValueError, TypeError):
                    return True, ast.unparse(node.value)
            return True, symbol_name
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == symbol_name:
            return True, node.name

    return False, f"Symbol '{symbol_name}' not found in '{py_file.name}'"


_NO_RESULTS_YET = (
    "No results exist yet (the experiment has not run, so there is no results.csv): no \\ref_csv{...} pointer can "
    "resolve. Remove every \\ref_csv{...} from your text and describe the planned metrics in words; cite settings "
    "with \\ref_ast{...} from 'available_ast_symbols'."
)


def _unread_setting(symbol: str, read: list[str]) -> str:
    """`read`: the settings of the same file the code does read, the pointers the writer can use instead (12.12)."""
    usable = f" Settings of this file the experiment reads: {', '.join(read)}." if read else ""
    return (
        f"no code of the experiment reads {symbol}, so it is not a setting the results depend on. Cite only the "
        "settings the experiment uses; a planned setting the code ignores is a finding for the code, not a fact of the thesis."
        + usable
    )


def _wrong_results_file(key: str, column: str) -> str:
    return (
        f"{key}: no such file. The results are in results.csv: write \\ref_csv{{results.csv:{column}}} with a column "
        "from 'available_csv_columns'."
    )


def _row_exists(reader: list[dict[str, Any]], selector: str) -> bool:
    """Whether some row has every `+`-joined part of `selector` among its cells (tidy `method+metric`)."""
    wanted = [part.strip().lower() for part in selector.split("+") if part.strip()]
    return bool(wanted) and any(
        all(part in {str(v).strip().lower() for v in row.values() if v is not None} for part in wanted) for row in reader
    )


def _named_methods(row_selector: str, reader: list[dict[str, Any]]) -> list[str]:
    """Rows of the methods a selector names anywhere but as its method, the selector's metric first."""
    head, _, setting = row_selector.partition("@")
    method, _, metric = head.partition("+")
    words = {w.strip().lower() for w in re.split(r"[+@=;,]", setting) if w.strip()} - {method.strip().lower()}
    rows = [r for r in reader if str(r.get("method") or "").strip().lower() in words and r.get("metric")]
    rows.sort(key=lambda r: str(r.get("metric")).strip() != metric.strip())
    return list(dict.fromkeys(row_key(r) for r in rows))[:2]


def _lookup_csv_value(csv_file: Path, column_spec: str) -> tuple[bool, Any]:
    """Extract a CSV value by 'column' (latest row) or 'row_selector:column' (specific method/metric row or index)."""
    if not csv_file.is_file():
        return False, f"CSV file '{csv_file.name}' does not exist" + (" (it is a directory, not a file)" if csv_file.is_dir() else "")

    with csv_file.open("r", encoding="utf-8", newline="") as f:
        reader = list(csv.DictReader(f))
        if not reader:
            return False, f"CSV file '{csv_file.name}' is empty"

        if ":" in column_spec:
            row_selector, col_name = [part.strip() for part in column_spec.split(":", 1)]
            matches: list[dict[str, Any]] = []
            try:
                row_idx = int(row_selector)
                if -len(reader) <= row_idx < len(reader):
                    matches = [reader[row_idx]]
            except ValueError:
                pass

            # §LII: `method+metric@setting` is one setting; without `@` a file with settings means its aggregate row.
            selector, setting = split_selector(row_selector)
            has_settings = any(SETTING in r for r in reader)
            candidates = [r for r in reader if canonical_setting(r.get(SETTING)) == setting] if has_settings or setting else reader

            if not matches and "+" in selector:
                # Tidy CSV (method, metric, value): `proposed+win_rate` selects the row matching every part.
                wanted = [part.strip().lower() for part in selector.split("+") if part.strip()]
                for row in candidates:
                    cells = {str(v).strip().lower() for k, v in row.items() if v is not None and k != SETTING}
                    if all(part in cells for part in wanted):
                        matches.append(row)

            if not matches:
                matches = [r for r in candidates if any(str(v).strip() == selector for v in r.values() if v is not None)]
            if not matches:
                matches = [r for r in candidates if any(str(v).strip().lower() == selector.lower() for v in r.values() if v is not None)]

            if not matches:
                # The advice: the rows the results have now (03 of 30.11: a re-plan renamed every method after the
                # chapters were written, and the writer was told only which pointers broke).
                rows = [row_key(r) for r in reader if r.get("method") and r.get("metric")]
                close = difflib.get_close_matches(row_selector, rows, n=3, cutoff=0.3)
                # A method named elsewhere in the selector (01 of 15.12: `q_learning+win_rate@strategy=fixed_epsilon`,
                # where `fixed_epsilon` is a method of the results): its row first, which spelling alone never found.
                named = _named_methods(row_selector, reader)
                close = list(dict.fromkeys([*named, *close]))[:4]
                hint = f" Closest rows now: {', '.join(close)}." if close else (f" Rows now: {', '.join(rows[:6])}." if rows else "")
                return False, f"Row selector '{row_selector}' not found in '{csv_file.name}'.{hint}"
            target_row = matches[0]
            if col_name not in target_row:
                match_col = next((k for k in target_row if k.strip().lower() == col_name.strip().lower()), None)
                if match_col is not None:
                    col_name = match_col
                else:
                    return False, f"Column '{col_name}' not found in '{csv_file.name}'"
            # The first of several rows was taken without a word: `adk:value` gave the pass rate for the time (22.12).
            if len({str(r.get(col_name)).strip() for r in matches}) > 1:
                rows = list(dict.fromkeys(row_key(r) for r in matches if r.get("method") and r.get("metric")))
                hint = f" Name one: {', '.join(rows[:6])}." if rows else ""
                return False, f"Row selector '{row_selector}' matches {len(matches)} rows with different values in '{csv_file.name}'.{hint}"
            return True, target_row[col_name]

        last_row = reader[-1]
        if column_spec not in last_row:
            match_col = next((k for k in last_row if k.strip().lower() == column_spec.strip().lower()), None)
            if match_col is not None:
                column_spec = match_col
            elif _row_exists(reader, column_spec):
                return False, (
                    f"Pointer '{csv_file.name}:{column_spec}' selects a row but names no column: "
                    f"write '{csv_file.name}:{column_spec}:value'."
                )
            else:
                return False, f"Column '{column_spec}' not found in '{csv_file.name}'"
        return True, last_row[column_spec]


FIGURE_EXTENSIONS: tuple[str, ...] = (".pdf", ".png", ".svg", ".tex", ".eps", ".jpg", ".jpeg", ".py")


def _lookup_fig_value(w_dir: Path, doc_text: str, target_spec: str) -> tuple[bool, str]:
    """Verify that a figure/plot file or TikZ diagram referenced by \\ref_fig{target} exists."""
    clean_target = target_spec.strip()
    if not clean_target:
        return False, "Empty \\ref_fig{} target."

    direct_path = w_dir / clean_target
    if direct_path.exists() and direct_path.is_file():
        return True, f"[Ryc. {clean_target}]"

    target_stem = Path(clean_target).stem
    for ext in FIGURE_EXTENSIONS:
        candidate = w_dir / f"{target_stem}{ext}"
        if candidate.exists() and candidate.is_file():
            return True, f"[Ryc. {clean_target}]"

    if "\\begin{tikzpicture}" in doc_text:
        if (
            f"\\label{{{clean_target}}}" in doc_text
            or "tikz" in clean_target.lower()
            or clean_target in doc_text.split("\\begin{tikzpicture}", 1)[1]
        ):
            return True, f"[Ryc. {clean_target}]"

    return False, f"Figure reference '{clean_target}' not found in workspace."


AI_FLUFF_BLACKLIST: tuple[str, ...] = (
    "przełomowe podejście",
    "rewolucyjny algorytm",
    "jak powszechnie wiadomo",
    "wybitne rezultaty",
    "niezwykle fascynujący",
    "bez wątpienia najlepszy",
    "groundbreaking",
    "revolutionary approach",
    "as is well known",
    "delve into",
    "testament to",
)


DOUBLED_BACKSLASH = "Doubled backslash before a command"
DOUBLED_BACKSLASH_FIX = "write a single backslash, the document does not compile."
MATH_OUTSIDE_MATH = "Math command outside math mode"
MATH_OUTSIDE_MATH_FIX = "wrap every mathematical expression in $...$ (inline) or $$...$$ (display); LaTeX fails otherwise."
ESCAPED_NEWLINE = "Literal \\n (an escaped line break) where LaTeX reads a command"
ESCAPED_NEWLINE_FIX = (
    "\\n is no line break in LaTeX, it compiles to an undefined command; inside a TikZ node or a table cell write \\\\ "
    "(two backslashes), in prose start a new line."
)
# Problems of the text itself, found over the whole document; `thesis_checks.text_problem_findings` places them.
FOREIGN_SCRIPT = "Letters of another script (Cyrillic, Chinese, ...) in the text"
FOREIGN_SCRIPT_FIX = (
    "write the whole sentence in one language, the language of the thesis (`language` in the payload), every word in its "
    "letters; do not copy the mixed word (pdflatex fails on these letters, and a reader of the thesis cannot read them)."
)
# A letter that is neither Latin (with Polish and other diacritics) nor Greek (a symbol the text may name).
_FOREIGN_WORD = re.compile(r"\w*[^\W\d_A-Za-z\u00C0-\u024F\u1E00-\u1EFF\u0370-\u03FF]\w*")
TEXT_PROBLEMS = (DOUBLED_BACKSLASH, MATH_OUTSIDE_MATH, ESCAPED_NEWLINE, FOREIGN_SCRIPT)
# LaTeX commands that begin with `n`: `\node`, `\noindent`, `\neq` are commands, `\ndla` is a JSON escape of a line break.
_N_COMMANDS = frozenset(
    "newline newpage noindent nobreak nolinebreak nopagebreak normalsize normalfont nonumber nolimits nocite null "
    "newcommand newenvironment newtheorem newlength newcounter newsavebox newif numberline nameref node nu ne neq neg nabla not notin "
    "ni natural nexists nearrow nwarrow nleq ngeq nless ngtr nmid nparallel nsubseteq nsupseteq nleftarrow nrightarrow".split()
)
_ESCAPED_N = re.compile(r"(?<!\\)\\n(?![A-Za-z])|(?<!\\)\\(n[A-Za-zÀ-ž]+)")

_MATH_REGIONS = re.compile(
    r"```[\s\S]*?```|`[^`\n]+`|\\(?:texttt|verb)\{[^}]*\}|\$\$[\s\S]*?\$\$|(?<!\\)\$[^$\n]+?(?<!\\)\$"
    r"|\\\[[\s\S]*?\\\]|\\\([\s\S]*?\\\)"
    r"|\\begin\{(?:equation|align|gather|multline|flalign|alignat|math|displaymath|tikzpicture)\*?\}[\s\S]*?"
    r"\\end\{(?:equation|align|gather|multline|flalign|alignat|math|displaymath|tikzpicture)\*?\}"
)
# §XLVII H12: `\mu = \ref_ast{…}` in prose (04 of 30.11) passed and stopped the PDF.
_MATH_ONLY = re.compile(
    r"\\(?:mathbf|mathcal|mathbb|mathrm|mathtt|mathit|mathsf|boldsymbol|bm|sum|prod|int|oint|frac|dfrac|tfrac|sqrt|binom"
    r"|alpha|beta|gamma|delta|epsilon|varepsilon|zeta|eta|theta|vartheta|kappa|lambda|mu|nu|xi|pi|rho|sigma"
    r"|tau|phi|varphi|chi|psi|omega|Gamma|Delta|Theta|Lambda|Xi|Pi|Sigma|Phi|Psi|Omega"
    r"|le|leq|ge|geq|neq|approx|cdot|times|infty|partial|nabla)\b"
)


def bare_math_commands(text: str) -> list[tuple[int, str]]:
    """(offset in `text`, command) of every math-only command written outside math mode."""
    outside = _MATH_REGIONS.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)  # offsets kept
    return [(m.start(), m.group(0)) for m in _MATH_ONLY.finditer(outside)]


def doubled_backslashes(text: str) -> list[tuple[int, str]]:
    return [(m.start(), m.group(0)) for m in re.finditer(r"\\{2,}[A-Za-z]+", text)]


def foreign_words(text: str) -> list[tuple[int, str]]:
    """(offset, word) of every word with letters of another script: qwen slips into Russian or Chinese mid-sentence."""
    return [(m.start(), m.group(0)) for m in _FOREIGN_WORD.finditer(text)]


def escaped_newlines(text: str) -> list[tuple[int, str]]:
    """(offset, text) of every `\\n` a model meant as a line break (`\\ndla`, `\\n$X$`), math and TikZ included: 02 of
    4.12 had four in two TikZ figures and three PDF repairs never saw them (§LVII.2, G3)."""
    return [(m.start(), m.group(0)) for m in _ESCAPED_N.finditer(text) if not m.group(1) or m.group(1) not in _N_COMMANDS]


def compile_symbolic_references(
    doc_path: str | Path,
    workspace_dir: str | Path = "workspace",
    write_compiled: bool = True,
    check_freshness: bool = True,
) -> dict[str, Any]:
    """Resolve \\ref_ast{file:symbol} and \\ref_csv{file:[row:]column} tags, verify timestamps, diagrams, citations, and AI fluff.
    `check_freshness=False`: the caller judges the freshness of the results itself (the orchestrator, by the fingerprint
    of the code the experiment runs, Φ_R); the timestamps of every `.py` (tests too) are no finding for the writer."""
    w_dir = resolve_adk_path(workspace_dir)
    d_path = Path(doc_path)
    if not d_path.exists():
        d_path = w_dir / doc_path

    if not d_path.exists():
        return {
            "status": "FAIL",
            "errors": [f"Document file not found: {doc_path}"],
            "resolved_references": {},
            "stale_csv_files": [],
            "fluff_detected": [],
            "compiled_text": "",
        }

    text = d_path.read_text(encoding="utf-8")
    errors: list[str] = []
    resolved: dict[str, Any] = {}
    stale_csv_files: list[str] = []

    py_files = iter_workspace_python_files(w_dir)
    latest_py_mtime = max((p.stat().st_mtime for p in py_files), default=0.0)
    results_exist = (w_dir / RESULTS_FILE).is_file()
    known_targets: list[str] = []
    labels = labels_of(w_dir)
    reads: list[set[str]] = []

    def read_by_code() -> set[str]:
        """Names the project's code reads (computed once, on the first pointer to a constant)."""
        if not reads:
            reads.append(code_reads(workspace_trees(w_dir)))
        return reads[0]

    def _known_ast_targets() -> list[str]:
        """`file:symbol` for every public top-level name in the workspace (computed once, on first failure)."""
        if not known_targets:
            for p in py_files:
                rel = p.relative_to(w_dir).as_posix()
                try:
                    tree = ast.parse(p.read_text(encoding="utf-8"))
                except (SyntaxError, UnicodeDecodeError):
                    continue
                for node in tree.body:
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
                        known_targets.append(f"{rel}:{node.name}")
                    elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                        for t in targets:
                            if isinstance(t, ast.Name) and not t.id.startswith("_"):
                                known_targets.append(f"{rel}:{t.id}")
        return known_targets

    def _pointer_hint(rel_file: str, sym: str) -> str:
        """What the writer should have cited: placeholders copied from instructions get named as such, and a
        wrong path/name gets the closest real `file:symbol` targets (2026-11-14: 12+ pointers to existing
        symbols under a wrong path, plus literal `\\ref_ast{file:symbol}` from the prompt)."""
        if rel_file.strip("<>").lower() in ("file", "plik") or sym.strip("<>").lower() in ("symbol",):
            return " This is a placeholder copied from the instructions, not a pointer: choose a real target from 'available_ast_symbols'."
        if ":" in sym and sym.split(":", 1)[0].endswith(".py"):
            # `ref_ast{src:evaluation.py:f}` -> the path separator inside a pointer is `/`, not `:`.
            return " A path inside a pointer is separated by a slash: \\ref_ast{" + f"{rel_file}/{sym}" + "}."
        known = _known_ast_targets()
        by_symbol = [k for k in known if k.endswith(f":{sym}")]
        close = by_symbol[:2] or difflib.get_close_matches(f"{rel_file}:{sym}", known, n=2, cutoff=0.5)
        return f" Closest existing targets: {', '.join(close)}." if close else ""

    def _replace_ast(match: re.Match[str]) -> str:
        rel_file = match.group(1).strip()
        sym = match.group(2).strip()
        key = f"\\ref_ast{{{rel_file}:{sym}}}"
        target_py = w_dir / rel_file
        if not target_py.is_file() and (w_dir / "code" / rel_file).is_file():
            target_py = w_dir / "code" / rel_file
        try:
            ok, val = _lookup_ast_value(target_py, sym)
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            ok, val = False, f"Cannot read '{rel_file}': {exc}"
        if not ok:
            errors.append(f"{key}: {val}{_pointer_hint(rel_file, sym)}")  # the pointer itself finds its chapter
            return key
        if sym.isupper() and sym not in read_by_code():
            # B2 (7.12): a setting is a fact of the experiment only when its code reads it; 02 of 6.12 cited
            # `F1_THRESHOLD`, `N_ESTIMATORS`, `ANOMALY_RATIO`, which no code read.
            source = target_py.read_text(encoding="utf-8", errors="replace")
            read = sorted({c for c in re.findall(r"^([A-Z][A-Z0-9_]*)\s*[:=]", source, re.M) if c in read_by_code()})[:15]
            errors.append(f"{key}: " + _unread_setting(sym, ["\\ref_ast{" + f"{rel_file}:{c}" + "}" for c in read]))
            return key
        resolved[key] = val
        text = _constant_text(val, labels)
        return text.replace("_", "\\_") if d_path.suffix == ".tex" else text

    def _replace_csv_value(match: re.Match[str]) -> str:
        # `:pct` prints a fraction as a percentage (0.837 -> 83.7%): the writer cannot type it, the pointer formats it.
        target = match.group(2).strip()
        percent = target.endswith(":pct")
        before = len(errors)
        if percent:
            match = re.match(_CSV_POINTER, f"\\ref_csv{{{match.group(1)}:{target.removesuffix(':pct')}}}") or match
        value = _replace_csv(match)
        if percent and len(errors) > before:
            # An error names the pointer as it is written, `:pct` included, and a fix that keeps it: 04 of 12.12 was
            # told of `…+mean_gradient_norm}`, which is not in the text, and searched for it in six answers.
            bare = target.removesuffix(":pct")
            errors[before:] = [
                e.replace(f"{bare}:value'", f"{bare}:value:pct'").replace(f"{match.group(1).strip()}:{bare}}}", f"{match.group(1).strip()}:{target}}}")
                for e in errors[before:]
            ]
        if value.startswith("\\ref_csv"):
            return value
        if not percent:
            return format_number(value)
        try:
            shown = f"{float(str(value).replace(chr(92), '')) * 100:.1f}"
        except ValueError:
            return format_number(value)
        return f"{shown}\\%" if d_path.suffix == ".tex" else f"{shown}%"

    def _replace_csv(match: re.Match[str]) -> str:
        rel_file = match.group(1).strip()
        col = match.group(2).strip()
        key = f"\\ref_csv{{{rel_file}:{col}}}"
        if "<" in key or ">" in key:
            errors.append(
                f"Placeholder in symbolic pointer {key}: replace `<...>` with a real target from 'may_cite', "
                "or remove the pointer if no results exist yet."
            )
            return key
        csv_path = w_dir / rel_file
        if not csv_path.is_file() and (w_dir / "results" / rel_file).is_file():
            csv_path = w_dir / "results" / rel_file
        if not csv_path.is_file():
            # §XII R2: say what the writer can actually do, instead of "choose from" a list that may be empty.
            errors.append(_NO_RESULTS_YET if not results_exist else _wrong_results_file(key, col))
            return key
        try:
            ok, val = _lookup_csv_value(csv_path, col)
        except (OSError, UnicodeDecodeError, ValueError, csv.Error) as exc:
            ok, val = False, f"Cannot read '{rel_file}': {exc}"
        if not ok:
            errors.append(f"{key}: {val}")
            return key
        if not str(val).strip():  # it printed nothing: "the rate is , over 0 runs" (24.12, §LXXXI)
            errors.append(f"{key}: the results hold no value there. Say that it was not measured, without this pointer.")
            return key
        if check_freshness and csv_path.is_file() and latest_py_mtime > 0 and csv_path.stat().st_mtime + 1e-6 < latest_py_mtime:
            stale_msg = f"CSV file '{rel_file}' is older than Python source code in workspace."
            if rel_file not in stale_csv_files:
                stale_csv_files.append(rel_file)
            errors.append(stale_msg)
        resolved[key] = val
        if d_path.suffix == ".tex":
            return str(val).replace("_", "\\_")
        return str(val)

    def _replace_fig(match: re.Match[str]) -> str:
        fig_target = match.group(1).strip()
        key = f"\\ref_fig{{{fig_target}}}"
        ok, val = _lookup_fig_value(w_dir, text, fig_target)
        if not ok:
            errors.append(f"{key}: {val}")
            return key
        resolved[key] = val
        if d_path.suffix == ".tex":
            # Every figure the publisher places carries `fig:<stem>`: the prose gets its number, not its path (02 of
            # 27.11: "Na rysunku figures/performance_comparison.png").
            return f"\\ref{{fig:{Path(fig_target).stem}}}"
        return str(val)

    compiled_text = re.sub(r"\\ref_ast\{([^:}\n{]+):([^}\n{]+)\}", _replace_ast, text)
    compiled_text = re.sub(_CSV_POINTER, _replace_csv_value, compiled_text)
    claims = _literature_claims(w_dir) if "\\ref_lit{" in text else {}

    def _replace_lit(match: re.Match[str]) -> str:
        # A number from the literature is the paper's own: `\ref_lit{key:id}` -> that number and its citation.
        key, _, claim = match.group(1).strip().partition(":")
        number = claims.get(key, {}).get(claim.strip())
        if number is None:
            known = ", ".join(f"{i}={n}" for i, n in list(claims.get(key, {}).items())[:_CLAIMS_NAMED]) or "none"
            errors.append(f"\\ref_lit{{{match.group(1)}}}: no such claim of the paper '{key}' (its claims: {known}).")
            return match.group(0)
        resolved[match.group(0)] = number
        if d_path.suffix == ".tex":
            return f"{number.replace('%', chr(92) + '%').replace('±', '$' + chr(92) + 'pm$').replace('×', '$' + chr(92) + 'times$')}~\\cite{{{key}}}"
        return f"{number} [{key}]"

    compiled_text = re.sub(r"\\ref_lit\{([^}\n]+)\}", _replace_lit, compiled_text)
    compiled_text = re.sub(r"\\ref_fig\{([^}]+)\}", _replace_fig, compiled_text)
    # A placed figure (`![caption](figures/x.png)`, §XLI.5 B3) names a file the experiment produced, like `\ref_fig`.
    for image in re.finditer(r"!\[[^\]]*\]\(([^)\s]+)\)", text):
        ok, val = _lookup_fig_value(w_dir, text, image.group(1).strip())
        if not ok:
            errors.append(f"![…]({image.group(1).strip()}): {val}")


    # A tag that is not closed on its line would swallow the paragraphs up to the next `}` (§XXXVII.5).
    for unclosed in re.finditer(r"\\ref_(?:ast|csv|fig)\{([^}\n{]*)(.?)", text):
        if unclosed.group(2) != "}":
            errors.append(f"Unclosed symbolic tag: {unclosed.group(0)[:60]!r}. Close it with '}}' on the same line.")
    # Check for malformed \ref_ast{...} or \ref_csv{...} missing a ':' separator
    for bad_tag in re.findall(r"\\ref_(?:ast|csv)\{[^:}]+\}", text):
        if bad_tag.startswith("\\ref_csv") and not results_exist:
            errors.append(_NO_RESULTS_YET)
            continue
        source = "'available_csv_columns'" if bad_tag.startswith("\\ref_csv") else "'available_ast_symbols'"
        errors.append(
            f"Malformed symbolic tag missing ':' separator: {bad_tag}. A pointer without a target (a bare file) is "
            f"invalid: choose a full target from {source}, and write a file named in the prose as \\texttt{{...}}."
        )
    errors[:] = list(dict.fromkeys(errors))  # one message per distinct problem

    # A doubled backslash before a command is a JSON escape that survived: LaTeX stops on it.
    doubled = sorted({command for _, command in doubled_backslashes(text)})
    if doubled:
        errors.append(f"{DOUBLED_BACKSLASH} ({', '.join(doubled[:5])}): {DOUBLED_BACKSLASH_FIX}")

    # Math-mode-only commands written in plain prose crash XeTeX (`! LaTeX Error: \mathbf allowed only in math mode`, 02).
    bare_math = sorted({command for _, command in bare_math_commands(text.split("\\begin{document}", 1)[-1])})
    if bare_math:
        errors.append(f"{MATH_OUTSIDE_MATH} ({', '.join(bare_math[:5])}): {MATH_OUTSIDE_MATH_FIX}")

    escaped = sorted({found for _, found in escaped_newlines(text)})
    if escaped:
        errors.append(f"{ESCAPED_NEWLINE} ({', '.join(escaped[:5])}): {ESCAPED_NEWLINE_FIX}")

    foreign = list(dict.fromkeys(word for _, word in foreign_words(text.split("\\begin{document}", 1)[-1])))
    if foreign:
        errors.append(f"{FOREIGN_SCRIPT} ({', '.join(foreign[:5])}): {FOREIGN_SCRIPT_FIX}")

    # Check balanced TikZ environments if present
    tikz_begins = len(re.findall(r"\\begin\{tikzpicture\}", compiled_text))
    tikz_ends = len(re.findall(r"\\end\{tikzpicture\}", compiled_text))
    if tikz_begins != tikz_ends:
        errors.append(f"Unbalanced TikZ environment: {tikz_begins} \\begin vs {tikz_ends} \\end.")

    # Check \cite{...} keys against .bib files if any .bib file exists in workspace
    bib_files = (list(w_dir.glob("*.bib")) + list((w_dir / "thesis").glob("*.bib"))) if w_dir.exists() else []
    if bib_files:
        defined_bib_keys: set[str] = set()
        for bf in bib_files:
            bib_text = bf.read_text(encoding="utf-8", errors="ignore")
            for m in re.finditer(r"@\w+\{\s*([^,\s]+)\s*,", bib_text):
                defined_bib_keys.add(m.group(1).strip())
        for cite_match in re.finditer(r"\\cite\{([^}]+)\}", compiled_text):
            for raw_key in cite_match.group(1).split(","):
                ckey = raw_key.strip()
                # A key the bibliography lacks is a finding. It used to be "healed" from the mock fixtures' catalogs,
                # which put fixture references into live theses (2026-11-18).
                if ckey and ckey not in defined_bib_keys:
                    errors.append(f"Citation key '{ckey}' not found in workspace .bib files.")

    # Scan for blacklisted AI fluff phrases
    lower_compiled = compiled_text.lower()
    fluff_detected = [phrase for phrase in AI_FLUFF_BLACKLIST if phrase in lower_compiled]

    if write_compiled and not errors:
        compiled_out = d_path.with_name(f"{d_path.stem}.compiled{d_path.suffix}")
        compiled_out.write_text(compiled_text, encoding="utf-8")

    # F3 (§LVII.6): each finding says what it is, so routing does not have to guess it from the wording.
    errors = [Finding(e, kind=TEXT if e.startswith(TEXT_PROBLEMS) else POINTER, file=d_path.name) for e in errors]
    return {
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "resolved_references": resolved,
        "stale_csv_files": stale_csv_files,
        "fluff_detected": fluff_detected,
        "compiled_text": compiled_text,
    }

