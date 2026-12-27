"""Every text the harness adds to what a model reads: task descriptions, payload fields, rejection messages, repair
directives and planner feedback. One place, one language (English), like the prompts in `agents/*.md`; the thesis
is still written in Polish because the writer's prompt says so. Console and log messages for the user stay in
Polish and do not live here."""

from __future__ import annotations

import re
from typing import Any


# --- builder exceptions and write-gate rejections ------------------------------------------------------------------
# A failure that is a rejected answer or a builder exception never feeds evolution (verification.failure_kinds._issue_category): the
# gate already returned the exact reason to the agent. The pattern matches the messages below.
GATE_REJECTION = re.compile(
    r"raised an exception|write rejected|symbol edits rejected|nothing from this answer was saved|was not saved"
    r"|code does not parse",
    re.IGNORECASE,
)


def task_exception(task_id: str, node_id: str, node_file: str, exc: Any) -> str:
    return f"Task {task_id} on node {node_id} ({node_file}) raised an exception: {exc}"


def fast_repair_exception(task_id: str, path: str, exc: Any) -> str:
    return f"Fast repair {task_id} on {path} raised an exception: {exc}"


def unparsable_code(errors: list[str]) -> str:
    return (
        "Code does not parse; nothing from this answer was saved. Fix the places below and return the answer "
        "again in the same format:\n- " + "\n- ".join(errors)
    )


def undefined_name(rel: str, line: int, name: str, import_line: str | None, declared: str | None) -> str:
    if import_line:
        return f"{rel}:{line}: `{name}` is never defined or imported{IMPORT_HINT.format(import_line)}"
    if declared:
        return f"{rel}:{line}: `{name}` is never defined or imported{OWN_NAME_HINT.format(declared)}"
    return (
        f"{rel}:{line}: `{name}` is never defined or imported -- assign it at module level of this file "
        "(a constant you name for a number needs its `NAME = value` line) or use a name that exists"
    )


def undefined_names_rejected(found: list[str]) -> str:
    return (
        "Code uses names it never defines or imports; nothing from this answer was saved. Fix the places below and "
        "return the answer again in the same format:\n- " + "\n- ".join(found)
    )


def escaped_newlines_rejected(found: list[str]) -> str:
    return (
        "The text has a literal \\n where you meant a line break; LaTeX reads \\n followed by a word as an undefined "
        "command and the PDF does not compile. Nothing from this answer was saved. Inside a TikZ node or a table cell "
        "write \\\\ (two backslashes) for a line break; in prose start a new line. Fix every place below and return the "
        "answer again in the same format:\n- " + "\n- ".join(found)
    )


def interface_suspect(vertex: str, rule: str, times: int) -> str:
    """F1 (§LVII.6): the question a redesign starts from when one rule refused the author's answers again and again."""
    return (
        f"{vertex}: {times} answers of its author were refused by {rule}. Before deciding the file only needs an "
        "implementation, judge whether its interface is what is wrong (see rejected_writes): when the refused answers "
        "agree with each other and with ordinary Python, change the interface."
    )


def undefined_latex_command(command: str) -> str:
    """The command TeX could not resolve, named for the writer (02 of 4.12 saw only the passage and moved words)."""
    hint = " It is \\n meant as a line break: write \\\\ inside a TikZ node or a table cell." if command.startswith("\\n") else ""
    return f" The undefined command is {command}.{hint}"


def malformed_ast_edit(keys: list[str]) -> str:
    return (
        f"ast_edits element without the required 'symbol' or 'code' (it has keys: {keys}); every element is "
        "{'symbol': '<name or Class.method>', 'code': '<code>', 'file': '<path.py>'}"
    )


def ast_edits_not_python(rel: str) -> str:
    return (
        f"{rel}: 'ast_edits' works only for .py files. Change the thesis through 'sections' "
        "([{section_title, section_content}]), other files through 'files'."
    )


def edit_on_unparsable_file(rel: str, error: str, symbol: str) -> str:
    return (
        f"{rel}: the file does not parse now ({error}), so the symbol edit {symbol} has nowhere to land. "
        f"Return the whole corrected file in 'files' (filename: '{rel}'), not in 'ast_edits'."
    )


def whole_module_loses_symbols(file_name: str, symbol: str, lost: list[str]) -> str:
    return (
        f"{file_name}:{symbol}: an ast_edits element named after the module replaces the WHOLE file, and this code "
        f"would delete {', '.join(lost)}. To change one symbol, name that symbol; to replace the module, return "
        "all of it in 'files'."
    )


def symbol_edits_rejected(errors: list[str]) -> str:
    return "Symbol edits rejected (nothing from this answer was saved):\n- " + "\n- ".join(errors)


def tests_belong_to_tester(files: list[str]) -> str:
    return (
        f"Write rejected: test files ({', '.join(sorted(set(files)))}) belong to the tester and the coder does not "
        "change them. Fix the module so that the test passes. If you think the test is wrong, say so in 'summary' "
        "(what and why); the next repair goes to the tester."
    )


def unknown_answer_shape(node_path: str, carried: list[str], schema: Any) -> str:
    if "cut_off" in carried:  # the JSON never closed: the answer ran into the model's output limit (§LVI P1)
        if node_path.endswith((".md", ".tex")):
            return (
                f"The answer for '{node_path}' was not saved: it was cut off at the answer limit (about 25 000 "
                "characters) before its JSON closed. Return less in one answer: only the sections you change, each "
                "under its own title in 'sections' — never the whole chapter again."
            )
        return f"The answer for '{node_path}' was not saved: it was cut off at the answer limit before its JSON closed. Return only the symbols you change, in 'ast_edits'."
    if "raw_response" in carried:  # not JSON at all: cut off, or reasoning inside a code string (2026-11-21, 01/02)
        if node_path.endswith((".md", ".tex")):
            return (
                f"The answer for '{node_path}' was not saved: it is not valid JSON (cut off, an unterminated string, "
                "or an unescaped LaTeX backslash). Return valid JSON with 'section_title' and 'section_content' (or "
                "'sections'), doubling every LaTeX backslash (\\\\frac, \\\\bar, \\\\text) and keeping subsections concise."
            )
        return f"The answer for '{node_path}' was not saved: it is not valid JSON (cut off or an unterminated string). Return a shorter answer: only the symbols you change, in 'ast_edits', with no reasoning inside the code."
    return f"The answer for '{node_path}' was not saved: the fields {carried} match no allowed shape. Allowed: {schema}. Return files in 'files' as a list of {{'filename', 'content'}}."


RETRY_INSTRUCTION = (
    "Your previous answer was rejected and nothing from it was saved. Remove the cause described in 'error' and "
    "return the corrected answer in the same format."
)
SKELETON_SUMMARY = "Skeleton generated from the plan's interfaces."
CALL_SITE_HINT = " -- called from {}:{} (`{}`); check what that call passes against the planned interface: if the argument is what breaks this code, the fault is at the call site, say so in your answer"
TEST_CALL_HINT = " -- called directly by the test at {}:{} (`{}`); if the values that call passes (arguments, data the test built) are what breaks this code, the test is wrong, not this file: say so in your answer"
OWN_NAME_HINT = " -- `{}` is declared by the planned interface of this file; define it at module level again (a rewrite dropped it)"
IMPORT_HINT = " -- add the import line `{}` at the top of the file"  # D2: the one line from the source of truth
EXPERIMENT_NO_RESULTS = "The experiment did not produce results.csv: the entrypoint must compute the declared metrics and write them to results.csv in the workspace root"


FIGURES_BROKEN = "The figures function ended without an error, but it drew no valid image"


FIGURES_UNREADABLE = "The figures were drawn, but a reader cannot use them"
_FIGURE_PROBLEMS = {
    "empty": "shows nothing: every bar has height 0, or no point has a value. Draw only what the results hold: leave out a metric or a method without values or with only zeros, and draw no figure when nothing is left",
    "identifiers": "prints names of the code ({}). Print the words of `LABELS` of the parameters module: `LABELS.get(name, name.replace('_', ' '))` for every method, metric and setting, on axes, ticks, legend and title",
    "title": "has a title above it (\"{}\"), and the thesis prints its caption below: the reader gets two descriptions. Leave the title out (`set_title` only tells apart the panels of one figure)",
    "cut": "has text past the edge of the image. Save with `bbox_inches='tight'`, and turn a chart with long names on its side (`barh`)",
}


def figures_unreadable(problems: dict[str, list[dict[str, str]]]) -> str:
    listed = [f"{name} {_FIGURE_PROBLEMS[p['kind']].format(p['detail'])}." for name, found in problems.items() for p in found]
    return f"{FIGURES_UNREADABLE}: " + " ".join(listed)


def figures_broken(files: list[str]) -> str:
    return f"{FIGURES_BROKEN}: {', '.join(files)}. Save every figure with matplotlib's `savefig`, under a name with the extension of its format."


def experiment_metrics_missing(missing: list[str]) -> str:
    what = f"no row for the declared metric(s) {', '.join(missing)}" if missing else "no rows"
    return (
        f"The experiment exited cleanly but results.csv has {what}: it measured nothing. Do not catch the errors of a "
        "run and go on: let an exception stop the experiment so its traceback shows the cause"
    )


DOCUMENT_OUTLINE_LABEL = "[DOCUMENT OUTLINE (headings)]:"
DOCUMENT_TAIL_LABEL = "[LAST 600 CHARACTERS OF DOCUMENT]:"
POINTER_CHAPTERS_LABEL = "[CURRENT CONTENT OF THE CHAPTERS WITH THE POINTERS NAMED IN THE TASK]:"


def chapter_context_label(number: int) -> str:
    return f"[CURRENT CONTENT OF CHAPTER {number}]:"


def unresolvable_node(raw_id: Any) -> str:
    return f"Cannot determine the target file of node '{raw_id}'."


# --- done_when: what the verification of a task checks (U6) ----------------------------------------------------------
def done_when_test(node_path: str) -> list[str]:
    return [
        f"The test file is {node_path}, in the tests/ directory.",
        "Tests use only the classes, methods, functions and attributes in 'specification' (checked against the "
        "interface); modules are imported through their 'import' path.",
        "pytest passes for this file against the current module code; ruff check reports no errors.",
    ]


def done_when_module(node_path: str, tests: list[str]) -> list[str]:
    return [
        f"{node_path} compiles and imports; ruff check reports no errors.",
        "Every name of 'specification' for this module exists with its planned parameters (additions need a default).",
        f"These tests pass: {', '.join(tests)}." if tests
        else "This module has no tests yet: its behaviour must match its signatures and docstrings, because the "
        "tests are written from them.",
    ]


def done_when_document(has_results: bool, role: str | None = None) -> list[str]:
    done = [
        "Every \\ref_ast / \\ref_csv / \\ref_fig pointer names a target listed in 'may_cite' and every placed figure "
        "`![caption](figures/<file>)` names a file in 'may_cite.available_figures' (the symbolic audit checks this).",
        "No value of the project is typed into the text: a number equal to a constant of the code or a cell of the "
        "results is written as its pointer (checked against every constant and result).",
        "A number from a paper is \\ref_lit{<key>:<id>} of a claim or a table cell in 'papers'; a sentence with \\cite types no number.",
        "Correct language of the document (`language` in the payload: Polish for `pl`, English for `en`) in every sentence, about the subject, not about the text: the final review "
        "sends back each error of agreement, inflection or spelling, each calque and each passage narrating the thesis "
        "itself (`language_error`).",
    ]
    if not has_results:
        done.append("There are no results yet ('may_cite.available_csv_rows' is empty): no \\ref_csv; describe the planned measurement without numbers.")
    if role == "conclusions":
        done.append("The answer carries `abstract` with `pl`, `en`, `keywords_pl` and `keywords_en`.")
    if role == "literature":
        done.append(
            "When 'papers' come with 'tables', the chapter has a table that compares what they measured, its values written "
            "as \\ref_lit{<key>:<cell id>}."
        )
    if role == "method":
        done.append(
            "The chapter has a diagram of the method (`Schemat: <caption> {#fig:<name>}` and a ```diagram block of "
            "`<box> -> <box>: <words>` lines), referred to in the text with \\ref{fig:<name>}; so does each further section "
            "that explains how a part of the method works."
        )
    return done


# --- repair directives (orchestrator) --------------------------------------------------------------------------------
NO_DESCRIPTION = "No description"
DOC_TASK_NO_CODE_CHECK = "Documentation task: code is not verified in this step."


def focused_repair_description(target: str, symbols: list[str], findings: list[str]) -> str:
    """A repair names what to change: the symbols the findings point at, each error with its line of code."""
    what = f"Fix {', '.join(f'`{s}`' for s in symbols)} in {target}" if symbols else f"Fix {target}"
    return (
        f"{what}. Change only what these errors are about and keep everything else as it is:\n- "
        + "\n- ".join(findings)
    )


def stuck_repair(sides: list[str]) -> str:
    """§LXXIII.3: the last repair left the same error."""
    where = " and ".join(f"`{s}`" for s in sides) if sides else "the code that fails"
    return (
        "The last repair left exactly this error, so the change it made was not the one needed. Do not repeat it. "
        f"Read both sides of the failing call ({where}, their code is in `interface_sides`): what one passes and what "
        "the other expects (types, shapes, order of values). Change the side that departs from the interface; when "
        "that is not your file, keep yours as the interface says."
    )


UNPARSABLE_CODE = "the code on disk does not parse"


def redesign_rewrite_note(problems: list[str]) -> str:
    """§LXXIII.6: after a redesign the old code stays the base of its rewrite."""
    return (
        "\n\nThe redesign changed this module's interface. `existing_content` is the code of the previous design: keep "
        "what still fits the new interface, change what breaks it: " + "; ".join(problems[:5])
    )


def test_contradicts_verified_module(module: str) -> str:
    return (
        f"{module} passed its own verification, which only says that it parses, imports and has the names its interface "
        "declares, not that its results are right. Check first whether the failing assertion is: compare its expected "
        "value with the docstring of the interface and with the arithmetic of the code (e.g. one update with the "
        "declared parameters). If the expected value is wrong, fix the test and change nothing in the module."
    )


def arbiter_blames_test(test: str, reason: str) -> str:
    return f"The arbiter judged {test} wrong, not the module: {reason}"


def arbiter_blames_code(module: str, reason: str) -> str:
    return f"The arbiter judged the plan and the test right and {module} wrong: {reason}"


def arbiter_note(decision: str, reason: str, interface: str = "") -> str:
    """What the author of the next attempt is told after the same failure came back and the arbiter judged it (§LXVII.9 N2)."""
    planned = f" The planned interface now:\n{interface}\n" if interface else ""
    return {
        "AMEND": f"The same failure came back after a repair; the arbiter found the plan wrong and amended it: {reason}.{planned}"
                 " Make this file follow the amended interface.",
        "TEST": f"The same failure came back after a repair of the module; the arbiter found this test wrong: {reason}.{planned}"
                " Fix the test to what the interface promises; the module stays as it is.",
    }.get(decision, f"The same failure came back after a repair; the arbiter found the code wrong: {reason}.{planned}")


def test_review_before_module_repair(module: str, test: str, interface: str = "") -> str:
    planned = f" The planned interfaces involved:\n{interface}\n" if interface else " "
    return (
        f"{module} fails on {test}, and {test} was never confirmed against {module} (it has not passed, or the "
        f"interface of {module} changed since).{planned}Before {module} is repaired again, check the test, not the "
        "module: the inputs it passes (types, shapes, mocks, fixtures), the return types and call order it assumes "
        "and the expected values, all against that interface. If you find the test wrong, fix it. If it is "
        "correct, leave it exactly as it is and change nothing."
    )


def test_name_typo(typos: list[str]) -> str:
    return f"The test reads names the interface does not have: {'; '.join(typos)}. Use the declared names."


# --- findings notes (common) -----------------------------------------------------------------------------------------
def shown_of(shown: int, total: int) -> str:
    return f"[showing {shown} of {total} findings; the full list is in validation_report.json]"


def clipped(chars: int) -> str:
    return f"\n[clipped {chars} characters; the full text is in logs/]"


RESULTS_CONTRACT = (
    "results.csv has the columns method,metric,value (optional std_dev,n_runs,setting). Repetitions (seeds, runs) "
    "are aggregated into their row (value = mean, std_dev, n_runs). A method is what is compared (an algorithm or "
    "its variant, e.g. `astar_w1.5`); a condition the experiment varies (grid size, density, noise) is a `setting` "
    "`key=value;key=value` (e.g. `size=32;density=0.2`), never part of the method's name: one row per method, metric "
    "and setting, plus one row with an empty setting per method and metric — the aggregate over the settings that the "
    "results table and the thesis cite."
)


def results_format_broken(
    missing: list[str], extra: list[str], repeated: list[str], no_aggregate: list[str] | None = None, bad_settings: list[str] | None = None
) -> str:
    parts = [f"lacks the columns {', '.join(missing)}"] if missing else []
    parts += [f"has columns outside the contract: {', '.join(extra)}"] if extra else []
    parts += [f"has several rows for {', '.join(repeated[:5])}"] if repeated else []
    parts += [f"has settings but no aggregate row (empty setting) for {', '.join(no_aggregate[:5])}"] if no_aggregate else []
    parts += [f"has settings that are not `key=value;key=value` (no `:`): {', '.join(bad_settings[:3])}"] if bad_settings else []
    hint = (
        " A condition varied by a loop (e.g. columns like grid_size or density) goes into `setting`; a method that "
        "does not depend on it (a baseline) still gets one row per setting it was run in."
        if extra or repeated else ""
    )
    return f"results.csv {'; '.join(parts)}. {RESULTS_CONTRACT}{hint}"


def metric_not_measured(metric: str) -> str:
    return f"Metric '{metric}' declared in the plan was not measured."


def missing_inputs_hint(missing: list[str]) -> str:
    """A hint, counted by the harness from the code, never a finding: where the data of a 0 may have gone missing."""
    return (
        " A possible cause (counted from the code, check it): the modules read paths that are not in the workspace or are empty "
        f"folders: {'; '.join(missing)}." if missing else ""
    )


def metric_degenerate(metric: str, hint: str = "") -> str:
    return (
        f"Metric '{metric}' is exactly 0 in every run (std_dev 0): the experiment measures nothing. Find the cause in "
        "the modules the experiment uses (a game that never ends, an agent that never learns, a value that is never "
        f"updated) and fix it there, not by changing how the number is written.{hint}"
    )


def method_degenerate(method: str, metrics: list[str], hint: str = "") -> str:
    return (
        f"Method '{method}' is exactly 0 in every run (std_dev 0) for {', '.join(metrics)}: it measures nothing. Find "
        "the cause in the module of this method (a detector that never flags, a model that never predicts) and fix it "
        f"there, not by changing how the number is written.{hint}"
    )


def no_design_factor(suffix: str, minimum: int) -> str:
    return (
        f"NO_DESIGN_FACTOR: the parameters module declares no factor of the experiment. Declare each condition the "
        f"experiment varies as `<NAME>{suffix}: list[...] = [...]` with at least {minimum} levels: the ends of its "
        "meaningful range, zero or the neutral value where it has one, and points in between. The experiment writes "
        f"its rows with `setting` = `name=level` (the name lowercased, without `{suffix}`)."
    )


def few_levels(name: str, count: int, minimum: int) -> str:
    return (
        f"FEW_LEVELS: `{name}` has {count} distinct levels; the experiment needs at least {minimum}: the ends of the "
        "range, the neutral value where there is one, points in between."
    )


def smoke_overrides_problem(name: str, suffix: str, wrong: list[str]) -> str:
    if wrong:
        return (
            f"{name}: {', '.join(wrong)} cannot be overridden: a key is a constant of this module and never a "
            f"`*{suffix}` factor (the smoke run measures every level, on a smaller workload)."
        )
    return (
        f"NO_{name}: declare `{name}: dict = {{...}}` in the parameters module: the constants of the workload "
        "(runs, seeds, episodes, samples) with the smaller values the harness runs after every change of the code (the "
        "smoke run, limit `smoke_time_limit_s`); the full values run once the code is verified (limit "
        "`experiment_time_limit_s`). `{}` when the full experiment already fits the smoke limit."
    )


def no_labels(name: str, missing: list[str]) -> str:
    return (
        f"NO_{name}: declare `{name}: dict[str, str] = {{...}}` in the parameters module with the words the tables and charts "
        f"of the thesis print for a name of the code, in the language of the thesis. Without such words now: {', '.join(missing)}. "
        "Give every metric and every method the experiment writes to results.csv; a value is a phrase, never another identifier."
    )


def levels_not_measured(missing: dict[str, list[Any]]) -> str:
    listed = "; ".join(f"`{k}` = {', '.join(map(str, v))}" for k, v in missing.items())
    return (
        f"The experiment did not measure every planned level ({listed}). Each level of a factor in the parameters "
        "module gets its rows in results.csv with `setting` = `name=level`; run the experiment over all of them."
    )


def flat_results_for_planner(flat: list[dict[str, Any]]) -> str:
    """The numbers of a measurement that shows no difference, for the planner: a fact of the design, not a bug."""
    lines = [
        f"- {f['metric']}: " + (
            f"every method ({', '.join(f['methods'])}) = {f['value']} with std_dev 0" if "methods" in f
            else f"the same value {f['value']} at every level of `{f['factor']}` ({', '.join(map(str, f['levels']))})"
        )
        for f in flat
    ]
    return (
        "FLAT_RESULTS: the experiment ran, but these measurements cannot show any difference:\n" + "\n".join(lines) +
        "\nThe code may be right: the design decides this (the levels of a factor, the resolution of a measurement such "
        "as an evaluation interval, a threshold reached at the first measurement or never). Change the parameters "
        "module so the measurements can differ, or keep it if identical values are the expected finding."
    )


def metric_not_declared(metric: str) -> str:
    return f"Metric '{metric}' was measured but not declared in the plan."


def method_not_measured(method: str, measured: list[str]) -> str:
    return (
        f"Method '{method}' of the plan's hypothesis is no `method` of results.csv (it has: {', '.join(measured)}): "
        f"write its rows under the name '{method}', as declared."
    )


# --- thesis chapters --------------------------------------------------------------------------------------------------
MISSING_CHAPTERS = "Incomplete thesis: missing chapters in thesis.md"


def missing_chapters(labels: list[str]) -> str:
    return f"{MISSING_CHAPTERS}: {labels}. Every planned chapter is required."


def control_character_in_document(file: str, line: int, code: str, near: str) -> str:
    return (
        f"CONTROL_CHARACTER [{file}]: line {line} holds the control character {code} (shown as <CTRL>): `{near}`. A backslash of "
        "the text was read by JSON as an escape (\\b became a backspace, \\t a tab, \\f a form feed), so `\\bar` lost its "
        "`\\b`. Write that passage again with every LaTeX backslash doubled in the JSON string (\\\\bar, \\\\tau, \\\\frac); "
        "the PDF cannot be built while this character is in the file."
    )


def spec_breach(violations: list[str], refusals: list[str]) -> str:
    lines = violations + refusals
    return (
        "Write rejected: the answer breaks the specification of the project (the interfaces in the plan); nothing "
        "was saved. Keep every planned public name and signature, import only names the producer's interface "
        "declares, keep helpers private (`_name`), and write no files outside the plan. A deliberate change of an "
        "interface needs 'contract_change': {'reason': '<why>'}; a name other modules use cannot be removed.\n- "
        + "\n- ".join(lines)
    )


def spec_change_refused(module: str, user: str, names: list[str]) -> str:
    return f"{module}: cannot remove {', '.join(names)} — {user} is planned to use them"


def critic_finding(where: str, problem: str, fix: str, affects: list[str] | None = None) -> str:
    """One critic issue for the author of the part it is about; `affects` = the other places its fix must change together (§XII P1)."""
    text = f"PLAN_CRITIC{f' [{where}]' if where else ''}: {problem}" + (f" Fix: {fix}" if fix else "")
    return text + (f" Change together: {'; '.join(affects)}." if affects else "")


# Planning in stages (§XVI): what the author of each stage is told. `[place]` routes a finding to the stage it is about.
OUTLINE_NO_MODULES = "OUTLINE [modules]: the outline lists no code modules; list every module with `file`, `purpose`, `depends_on`, `provides`."


def outline_call_failed(error: str) -> str:
    """The outline call itself failed (no answer to judge): the model's error, not "no modules" (20.12: a prompt over
    the model's window read as an outline without modules)."""
    return f"OUTLINE [call]: the planner's call failed, no outline was returned: {error}"


OUTLINE_NO_METRICS = "OUTLINE [academic_blueprint.metrics]: declare the metrics the experiment reports in results.csv."
OUTLINE_NO_CHAPTERS = (
    "OUTLINE [academic_blueprint.planned_chapters]: the thesis has the chapters you plan, with `index`, `title`, "
    "`focus` and `role` for each; the harness does not invent a table of contents."
)


def text_problem_in_section(chapter: int, section: str, problem: str, commands: list[str], passage: str, fix: str) -> str:
    where = f"section {section}" if section else "the chapter's lead-in"
    return f"thesis.md, Chapter {chapter}, {where} -- {problem} ({', '.join(commands)}) in «{passage}»: {fix}"


def typed_project_numbers(chapter: int, typed: list[str]) -> str:
    return (
        f"TYPED_PROJECT_NUMBER [thesis.md, Chapter {chapter}]: these numbers are values of the project typed into the text: "
        f"{'; '.join(typed)}. Write the pointer given after each instead of the number: a redesign changes the value and "
        "a typed number goes stale. A number that is not the project's (a count of things, a literature value with its "
        "\\cite) is written as a word or kept with its citation."
    )


def review_section_task(target: str, findings: list[str]) -> str:
    return (
        f"Revise {target} after the final review of the whole thesis. The reviewer read the compiled thesis with its values "
        "and found: " + " | ".join(findings) + ". Rewrite the sections these findings are about, keep what is right "
        "(including existing subsections of the chapter), and keep every rule of your prompt: numbers quoted in the "
        "reviewer's findings come from the compiled preview, so in `thesis.md` never type project or paper numbers "
        "literally — write `\\ref_ast`, `\\ref_csv` and `\\ref_lit` pointers (or words when no pointer exists), cite "
        "only `available_citation_keys`, and name no code files or identifiers."
    )


def author_request_task(target: str, request: str) -> str:
    """A task the author added to the live queue in the viewer (`adk/core/queue_edits.py`)."""
    return (
        f"Revise {target} at the request of the thesis author, who read it and asks: {request.strip()} "
        "Change what the request is about and keep what is right, and keep every rule of your prompt."
    )


def review_method_issue(kind: str, problem: str, fix: str) -> str:
    return (
        f"FINAL_REVIEW [{kind}]: the reviewer of the whole thesis found that the work cannot support its claim as built: "
        f"{problem} What is needed: {fix}"
    )


def review_code_bug_issue(kind: str, problem: str, fix: str) -> str:
    return (
        f"FINAL_REVIEW [{kind}]: the reviewer of the whole thesis found results only a defect of the code explains — the "
        f"method stays, the code computing it is wrong (its tests pass, so check what this module returns and what its "
        f"callers assume it returns): {problem} What is needed: {fix}"
    )


def literature_numbers_without_pointer(chapter: int, cited: list[str]) -> str:
    return (
        f"LITERATURE_NUMBER [thesis.md, Chapter {chapter}]: a sentence that cites a paper types a number: {'; '.join(cited)}. "
        "A number from a paper is written as \\ref_lit{<key>:<claim id>} from that paper's `claims` in `papers` (it prints "
        "the paper's own number with its citation); a paper without that claim is described in words."
    )


def front_matter_in_chapter(chapter: int, hits: list[str]) -> str:
    return (
        f"FRONT_MATTER_IN_CHAPTER [thesis.md, Chapter {chapter}]: the chapter contains LaTeX of the template: "
        f"{', '.join(hits)}. Remove it: a chapter is Markdown, math and figures; the title page, the abstract, the "
        "languages and the packages are made by the template (the abstract goes in the answer's `abstract` field)."
    )


def diagram_missing(target: str) -> str:
    return (
        f"DIAGRAM_MISSING [{target}]: the method chapter has no diagram of the method. Add one: "
        "a line `Schemat: <what it shows> {#fig:<name>}` and under it a ```diagram block with one connection per line, "
        "`<box> -> <box>: <words>` (the components or the steps and how data flows between them; the harness places the "
        "boxes, a TikZ picture of your own does not count), and refer to it in the text as `Rysunek~\\ref{fig:<name>}` (`Figure~\\ref{fig:<name>}` in a paper)."
    )


def diagram_unclear(target: str, label: str, problems: list[str]) -> str:
    return f"DIAGRAM_UNCLEAR [{target}, {label}]: the diagram cannot be drawn clearly: {'; '.join(problems)}."


def literature_table_missing(target: str) -> str:
    return (
        f"LITERATURE_TABLE_MISSING [{target}]: the papers in `papers` come with their tables of results, and the chapter "
        "compares none of them. Add a table (`Tabela: <caption> {#tab:<name>}`, then `| … |` rows) that sets what the most "
        "relevant papers measured side by side — the method, the data, the measure and its value as "
        "`\\ref_lit{<key>:<cell id>}` — and say in the text what follows from it."
    )


def quotes_not_found(quotes: list[str]) -> str:
    listed = "; ".join(f"\"{q}\"" for q in quotes) or "none was given"
    return f"No finding of your previous answer has a quote that stands in `text`. Not found: {listed}. Copy each quote word for word from `text`."


def past_the_margin(where: str, places: list[dict[str, Any]]) -> str:
    listed = "; ".join(f"{p['mm']} mm in section {p['section'] or p['chapter']}, at `{p['text']}`" for p in places[:5])
    return (
        f"PAST_THE_MARGIN [{where}]: the text runs past the margin of the page: {listed}. Names, tables and diagrams are fitted "
        "by the harness; what is left is a formula or an expression too long for one line: split it (`aligned`, two "
        "equations) or say it in words."
    )


def names_of_code(chapter: int, names: dict[str, str]) -> str:
    listed = "; ".join(f"`{k}` is \"{v}\"" for k, v in list(names.items())[:12])
    return (
        f"NAMES_OF_CODE [thesis.md, Chapter {chapter}]: the prose names methods or metrics by their identifiers. Write the words "
        f"in the grammatical form the sentence needs: {listed}. Pointers (`\\ref_…`) and code listings keep the identifiers."
    )


def section_written_twice(numbers: list[str]) -> str:
    return (
        f"The answer leaves section {', '.join(numbers)} in thesis.md twice. A section stands once under its number: change "
        "the text that is there, or return the whole section as Form A, which replaces it."
    )


def abstract_missing(target: str, missing: list[str], language: str = "pl") -> str:
    if language == "en":
        return (
            f"ABSTRACT_MISSING [{target}]: the conclusions chapter also returns `abstract` with {', '.join(missing)}: "
            "`en` (the abstract of this English document, 150–250 words: problem, method, main result, conclusion) and "
            "`keywords_en` (4–6 terms of the research, not of the tooling). There is no Polish abstract."
        )
    return (
        f"ABSTRACT_MISSING [{target}]: the conclusions chapter also returns `abstract` with {', '.join(missing)}: "
        "`pl` (in Polish) and `en` (the same abstract in English), each 150–250 words: problem, method, main result, "
        "conclusion), `keywords_pl` and `keywords_en` (4–6 terms of the research, not of the tooling)."
    )


def abstract_language(target: str, field: str = "en") -> str:
    wrong, right = ("Polish", "English") if field == "en" else ("English", "Polish")
    return (
        f"ABSTRACT_LANGUAGE [{target}]: `abstract.{field}` is written in {wrong}. The {right} abstract is the {right}-language "
        f"one: translate it, with the same content as the other abstract."
    )


def misspelled(chapter: int, words: list[str]) -> str:
    return (
        f"SPELLING [thesis.md, Chapter {chapter}]: the dictionary of the document's language does not know {', '.join(words[:12])}"
        f"{' …' if len(words) > 12 else ''} (a typo, two words written as one, a word of the other language, or a term of the project)."
    )


def foreign_script_rejected(language: str, found: list[str]) -> str:
    name = "Polish" if language == "pl" else "English"
    return (
        f"The new text mixes {name} with letters of another script (Chinese, Cyrillic, ...). Nothing from this answer was saved. "
        f"The document has one language: write each sentence below from its beginning to its end in {name}, every word a "
        f"{name} word in Latin letters. Do not copy the mixed word: say what it means in {name}, or build the sentence "
        "without it. Read your new sentence before you answer; saying it is repaired does not repair it:\n- " + "\n- ".join(found)
    )


def language_mixed(chapter: int, language: str, passages: list[str]) -> str:
    name = "Polish" if language == "pl" else "English"
    quoted = "; ".join(f"«{p}»" for p in passages[:3])
    return (
        f"LANGUAGE [thesis.md, Chapter {chapter}]: the document is in {name} (`language` in the payload) and these passages "
        f"are not: {quoted}. Write them in {name}; a title or a term kept in its original language goes in quotes or `\\emph{{}}`."
    )


def foreign_words_in_chapter(chapter: int, language: str, words: list[str]) -> str:
    name = "Polish" if language == "pl" else "English"
    return (
        f"LANGUAGE_WORDS [thesis.md, Chapter {chapter}]: words of the other language stand in {name} sentences: "
        f"{', '.join(words[:20])}{' …' if len(words) > 20 else ''}. Write each in {name}; a term that has no {name} word "
        "goes in `\\emph{}`. Change only those places."
    )


def outline_parameters_module(parameters: str) -> str:
    return (
        f"OUTLINE [academic_blueprint.parameters]: {parameters or 'nothing'!r} is not a module of the outline. Name the one "
        "module that holds the parameters of the research — every setting the thesis reports and a redesign may change "
        "(steps, repetitions, seeds, sizes, hyperparameters) as named constants that the other modules import; technical "
        "constants (figure style, numeric tolerances) stay in their own modules."
    )


def outline_baseline_source(source: str, keys: list[str]) -> str:
    return (
        f"OUTLINE [academic_blueprint.baseline_source]: {source!r} is not a paper of `literature`. Name the key of the "
        "paper whose method the experiment reproduces as the baseline on the same data, so the thesis compares its method "
        "with published work; or write `none: <why no paper of the list fits>`. Keys: " + ", ".join(keys[:40]) + "."
    )


def outline_ignores_project(modules: int) -> str:
    return (
        f"OUTLINE [modules]: the author brought a working project ({modules} modules, `author_project` and `existing_files`) and no "
        "module of the outline is one of theirs, imports one or names one of their files: the plan simulates beside the "
        "project instead of examining it. Build the experiment on it: put their modules it runs in `depends_on` (or list "
        "them under their own path), and name in the `purpose` the paths of their result files it reads."
    )


def outline_ignores_results(files: list[str]) -> str:
    return (
        f"OUTLINE [modules]: the author marked these files as the results of this work ({', '.join(files)}; all in "
        "`existing_results`) and no module's `purpose` names one of them: the plan would measure again what is already "
        "measured. Plan an experiment that loads and compares them: name in the `purpose` of the module that loads them "
        "the paths it reads."
    )


def outline_not_the_direction(source: str, key: str) -> str:
    return (
        f"OUTLINE [academic_blueprint.baseline_source]: the chosen direction of the work (`research_direction`) builds on "
        f"{key!r}, the baseline names {source!r}. The baseline reproduces the paper the direction builds on: write "
        f"{key!r} and plan the baseline module as that paper's method."
    )


def outline_chapter_role(index: Any, role: Any, roles: tuple[str, ...]) -> str:
    return (
        f"OUTLINE [academic_blueprint.planned_chapters]: chapter {index} has role {role!r}; give each chapter one of "
        f"{', '.join(roles)} (what its writer is given depends on it: results for `experiments` and `conclusions`, "
        "the code's concepts for `method`, the papers for `literature`)."
    )


def outline_chapter_sections(index: Any, count: int) -> str:
    return (
        f"OUTLINE [academic_blueprint.planned_chapters]: chapter {index} declares {count} section(s); give each chapter "
        f"at least {MIN_SECTIONS} `sections`, each with `title` and `focus`. The chapter is written section by section, "
        "so its sections decide how much the thesis says."
    )


MIN_SECTIONS = 2
MODULE_NO_SKETCH = "MODULE: the answer declared nothing: return the sketch of the module (`functions`, `classes` or `constants`)."


def outline_bad_file(rel: str) -> str:
    return f"OUTLINE [{rel}]: not a code module path (`<path>.py`, not a test file; the harness plans the tests)."


def outline_duplicate(rel: str) -> str:
    return f"OUTLINE [{rel}]: listed more than once; list each module once."


def outline_unknown_dependency(rel: str, dep: str) -> str:
    return f"OUTLINE [{rel}]: depends on {dep}, which is neither in `modules` nor an existing file."


def module_drops_existing(rel: str, names: list[str], existing_source: str = "") -> str:
    """Names the lost definitions with their existing signatures: a bare name left the author guessing (2026-11-22, 03)."""
    short = {n.rpartition(".")[2] for n in names}
    lines = [s.strip() for s in existing_source.splitlines() if s.lstrip().startswith(("def ", "class ")) and any(f" {n}(" in s or f" {n}:" in s for n in short)]
    shown = f" Existing signatures, copy them exactly: {' | '.join(lines)}" if lines else ""
    return f"MODULE [{rel}]: the existing code defines {', '.join(names)}; an extension keeps them with their signatures.{shown}"


def outline_cycle(rels: list[str]) -> str:
    return f"OUTLINE [{', '.join(rels)}]: these modules depend on each other in a cycle; dependencies must form a hierarchy."


def outline_declared_call(field: str, value: str, problem: str) -> str:
    return f"OUTLINE [{field}]: `{value}` {problem}; it is a function in the `provides` of a planned module, called without arguments."


def outline_unreached(rel: str, entry: str) -> str:
    return (
        f"OUTLINE [{rel}]: the experiment ({entry}) never depends on it, directly or through other modules. The experiment "
        "runs every planned module except the figures module: add it to the `depends_on` of a module the experiment uses, or drop it."
    )


def module_misses_provides(rel: str, names: list[str]) -> str:
    return f"MODULE [{rel}]: the outline promises {', '.join(names)} from this module (`provides`); the interface does not declare them."


def module_breaks_consumer(rel: str, consumer: str, names: list[str]) -> str:
    return f"MODULE [{rel}]: {consumer} already imports {', '.join(names)} from this module; keep them with their signatures."


def module_reopened(rel: str, reasons: list[str]) -> list[str]:
    return [f"The accepted interface of {rel} has to change:", *reasons]


def outline_changed(rel: str) -> str:
    return f"OUTLINE [{rel}]: the outline changed this module (purpose, dependencies or provides); adapt the interface to it."


def dependency_needs(consumer: str, need: str) -> str:
    return f"MODULE: {consumer}, which depends on this module, needs: {need}"


def needs_granted(deps: list[str]) -> str:
    return f"Your request was met: {', '.join(deps)} now declares what you asked for. Finish your interface with it."


def module_critic_objection(objection: str) -> str:
    return f"CRITIC OBJECTION the module author had to answer: {objection[:600]}"


def module_cannot_settle(rel: str, problems: list[str]) -> str:
    return (
        f"OUTLINE [{rel}]: this module could not be designed as outlined; its last problems: " + " | ".join(problems[:6])
        + " -- If an objection of the critic asks for other public names or another shape than `provides` says, change `provides` "
        "(and the entries that depend on it) in the outline; the harness accepts no interface without the names the outline promises."
    )


# --- tasks rebuilt from the factual audit (recovery) -----------------------------------------------------------------
def fix_file_task(rel: str, errors: list[str]) -> str:
    return f"Fix the file {rel}. Errors: {'; '.join(errors)}"


PYTEST_FAILS = "pytest fails"
RESULTS_TASK = "The experiment produced no results file. Fix the code so that the experiment entrypoint writes the results."


def write_section_task(description: str, number: str, title: str, focus: str, first: bool, last: bool) -> str:
    """One call of a chapter written section by section (§LV): the section it writes, and what goes with the first
    and the last section."""
    parts = [
        f"{description}\nThis call writes ONLY section {number} ({title}){f': {focus}' if focus else ''}, under the "
        f"title \"{number} {title}\". The sections before it are in `existing_content`: continue them, do not repeat them."
    ]
    if first:
        parts.append("As this is the first section, also return the chapter heading with a short lead-in (Form B).")
    if last:
        parts.append("This is the last section of the chapter: everything the chapter still owes (see `done_when`) goes here.")
    return " ".join(parts)


def write_function_task(description: str, symbol: str, k: int, n: int) -> str:
    """One call of a module written one function per answer, the way a chapter is written by section: the function
    it implements and that the other stubs stay."""
    return (
        f"{description}\nThis call implements ONLY `{symbol}` (function {k} of {n} still to implement in this module). "
        f"The module as it is now is in `existing_content`: return one 'ast_edits' entry for `{symbol}` with its whole "
        "implementation, keeping its signature and docstring. You may add private helper functions it needs (each its "
        "own 'ast_edits' entry). Leave every other stub as it is: each is implemented in its own call; calling one is "
        "fine, its signature already holds."
    )


def revise_section_task(description: str, number: str, title: str, author_edited: bool = False) -> str:
    """One call of a repair or a review round, for one section its findings name (§LVI P1/P7)."""
    return (
        f"{description}\nThis call revises ONLY section {number} ({title}). Its current text is in `existing_content`, "
        "each paragraph numbered `[¶n]`: change in it what the findings above say about this section and keep the rest "
        "of it word for word. Return the edits of the paragraphs you change ('edits': [{paragraph: n, text}] to replace "
        "one, text '' to delete it, [{after: n, text}] to insert one; Form C), or the whole revised section under "
        f"the title \"{number} {title}\" when it needs content it does not have. The other sections are not yours in this call."
        + (AUTHOR_EDITED_SECTION if author_edited else "")
    )


AUTHOR_EDITED_SECTION = (
    "\nThe author edited this section by hand: keep the author's wording; change only the paragraphs the findings name, "
    "with edits (Form C), never the whole section."
)


REVISE_CHANGED_SECTIONS_ONLY = (
    "\nReturn only the sections you change, each whole under its own title in 'sections' (Form B); the sections you "
    "do not return stay as they are. Never return the whole chapter: one answer is cut off at about 25 000 characters."
)


def write_chapter_task(number: Any) -> str:
    return f"Write Chapter {number} in thesis.md. Replace the section, do not append a second copy."


def critic_task(numbered: str) -> str:
    return (
        "Fix thesis.md so that every finding of the critic and of the pointer audit is removed (only pointers to "
        "targets in 'may_cite' stay). Address every identifier; if a finding cannot be removed, "
        f"describe it plainly as a limitation of the work.\n{numbered}"
    )


def text_edit_malformed(i: int) -> str:
    return f"edit {i}: needs 'find' (a passage of thesis.md, copied exactly) and 'replace' (its new text, may be empty)"


def text_edit_not_unique(i: int, find: str, count: int, numbered: bool = False) -> str:
    quoted = find if len(find) <= 80 else find[:77] + "..."
    instead = "edit its paragraph by number instead ({'paragraph': n, 'text': ...} with n from the [¶n] marks)"
    if count == 0:
        return f"edit {i}: 'find' {quoted!r} is not in thesis.md; " + (instead if numbered else "copy the passage exactly as it stands in 'existing_content'")
    return f"edit {i}: 'find' {quoted!r} occurs {count} times in thesis.md; " + (instead if numbered else "quote more of the passage around it so it occurs once")


def paragraph_edit_without_section(i: int) -> str:
    return (
        f"edit {i}: this call shows no paragraph numbers ([¶n]), so an edit by number has nothing to point at; edit with "
        "{\"find\", \"replace\"} (a passage copied from existing_content), or return the section whole"
    )


def text_edit_drops_heading(i: int, heading: str) -> str:
    return f"edit {i}: 'replace' drops the heading {heading!r} that 'find' holds; keep every heading line"


def text_edits_rejected(problems: list[str]) -> str:
    return "Nothing of the answer was saved: " + "; ".join(problems) + "."


def thesis_rewrite_drops_chapters(lost: list[int]) -> str:
    return (
        f"The answer replaced the whole thesis.md and dropped chapter(s) {', '.join(map(str, lost))}; nothing was saved. "
        "Return only the section you change, as 'section_title' and 'section_content' (or 'sections')."
    )


def restored_before_redesign(snapshot: str, unfinished: dict[str, list[str]]) -> str:
    """§LXXIII.6: the gap of a redesign that did not get back to verified code before the run ended."""
    why = "; ".join(f"{v}: {errors[0][:200]}" if errors else v for v, errors in sorted(unfinished.items()))
    return (
        f"Przebudowa kodu nie doprowadziła do zweryfikowanego stanu przed końcem pracy, więc oddano ostatni stan, w którym "
        f"cały kod, jego testy i wyniki były zweryfikowane ({snapshot}). Nie ukończono: {why}."
    )


def chapter_left_stale(vertex: str) -> str:
    number = vertex.rpartition("#ch")[2]
    return (
        f"Rozdział {number} został napisany pod wcześniejsze wyniki eksperymentu i nie został przepisany po ich zmianie: "
        "jego opis wyników może się z nimi nie zgadzać."
    )


def review_not_held(readers: list[str]) -> dict[str, str]:
    """A gap of the final review: a reading that got no answer is no acceptance (02 of 6.12: seven 502s accepted it)."""
    return {
        "type": "edit_section", "where": "thesis.md",
        "problem": f"Końcowa recenzja pracy nie odbyła się w całości: {', '.join(readers)} bez odpowiedzi modelu.",
        "fix": "Wznów przebieg z tego stanu, gdy model odpowiada; praca nie została przez nikogo przeczytana w całości.",
    }


def section_title_not_planned(title: str, allowed: list[str]) -> str:
    return (
        f"The section '{title}' is no chapter of the plan and no numbered subsection (N.k); nothing was saved. "
        f"'section_title' is one of: {'; '.join(allowed) or 'a planned chapter'}, or a numbered subsection such as "
        "'3.2 …' of one of them. Subsections without a number go inside 'section_content' as `### ` headings."
    )


FINAL_GATE_FAILED = "the final gate did not pass"


# --- verification report issues --------------------------------------------------------------------------------------
def contract_mismatch(task_id: Any, node_id: str) -> str:
    return f"Contract mismatch in task {task_id} on node {node_id}."


def code_audit_finding(kind: str, file: str, function: str, problem: str, fix: str) -> str:
    return (
        f"CODE_AUDIT {kind} [{file} > {function}]: {problem} Fix: {fix} "
        "(the tests pass; this is what they do not check — keep the planned interface and make the code compute what it claims)"
    )


def code_audit_unanswered(file: str) -> str:
    return (
        f"CODE_AUDIT_UNANSWERED [{file}]: the code auditor gave no answer, so this module is not verified yet; it is read "
        "again at the next attempt. Nothing in the code is reported: keep it as it is unless another finding here asks for a change."
    )


PDF_FAILED = "PDF compilation failed"


def pdf_error_in_chapter(chapter: int, line: str, error: str) -> str:
    return (
        f"The LaTeX error '{error}' is in thesis.md#ch{chapter} (Chapter {chapter}), at the text that compiles to: "
        f"«{line}». Fix that passage of the chapter: write Markdown and math only; no preamble or front-matter "
        "commands (abstract, language switches, \\documentclass, \\usepackage, \\title)."
    )


def pdf_error_outside_chapters(line: str, error: str) -> str:
    return f"The LaTeX error '{error}' is outside the chapters (title page, abstract or bibliography), at: «{line}»."


def chapter_does_not_compile(chapter: int, located: str, error: str) -> str:
    """B3: the chapter compiled on its own, with the other chapters' text left out."""
    return f"CHAPTER_DOES_NOT_COMPILE thesis.md#ch{chapter}: compiled on its own, Chapter {chapter} fails LaTeX. {located}\n{error}".rstrip()
NO_THESIS_FOR_PDF = "There is no thesis.md, nothing to compile to PDF."
NO_TECTONIC_LOG = "no logs/tectonic.log"


def replan_failed_instruction(failed: list[str], uncovered: list[str] | None = None) -> str:
    """The re-plan of a failed part of the project (§XI A): new tasks, written knowing what went wrong."""
    skipped = (
        f" The previous re-plan left {', '.join(uncovered)} without a task or a gap: each of them needs one now."
        if uncovered else ""
    )
    return (
        f"These parts of the project failed after all their repairs: {', '.join(failed)}. `repair_dossier` lists, for "
        "each of them, the planned interface, its current content, `latest_errors` (what blocks it NOW: answer these "
        "first, `history` is the older context), `counterpart_files` (the module a failed test checks, "
        "the tests a failed module did not pass), every attempt with its errors and every rejected "
        "answer, what waits for it, and `dependencies` and `dependents` (the state and code of the modules it uses and of the neighbours its errors name); "
        "`verified_do_not_touch` works and stays as it is, with one exception: when the cause is visibly in a "
        "`verified` module listed in `dependencies` or `dependents` (or in the module a failed test checks), give ONE task for that "
        "module and it is reopened. Find why the attempts "
        "failed (a wrong interface or example in the plan, a task too large for one answer, a dependency, a wrong "
        "test) and return "
        "new work for the failed parts only: `tasks` (new tasks: `target_node`, `description`, `assigned_agent`; a "
        "description says exactly what to write and what the previous attempts got wrong), `interfaces` with the full "
        "new source of a failed module whose interface itself is wrong (names other modules use must stay), and "
        "`gaps` (`[{\"vertex\", \"reason\"}]`) for a part that cannot be done. Every failed part whose own "
        "dependencies did not fail gets a task or a gap. Return nothing else."
        + skipped
    )


def replan_latest_errors(errors: list[str]) -> str:
    """Appended by the harness to a re-planned task: the findings it has to clear, whatever the planner wrote."""
    return "\n\nThe last verification of this file reported (all of it must be fixed):\n- " + "\n- ".join(errors)


def chapter_pointers_broken(findings: list[str]) -> str:
    """Appended by the harness to a chapter sent back because a pointer in it does not resolve now (written before
    its file existed, the check waited; a later chapter's verification found it)."""
    return (
        "\n\nA check of the whole thesis found these in this chapter (a pointer that does not resolve, or text LaTeX "
        "cannot compile). Fix these and keep the rest of the text:\n" + "\n".join(f"- {f}" for f in findings)
    )


def cited_value_change(pointer: str, was: str | None, now: str) -> str:
    return f"{pointer}: {was if was is not None else '(no value yet when written)'} -> {now}"


def cited_values_changed(changes: list[str], pointers_broken: bool = False) -> str:
    """Appended by the harness to a chapter sent back because values it cites changed after it was written (02 of
    2026-11-28: 'the proposed method wins' while its F1 had fallen to 0.0; 02 of 6.12: the text explained an AUC of
    0.047 that had become 0.95)."""
    pointers = "repoint the broken pointers listed above" if pointers_broken else "keep the pointers"
    return (
        "\n\nValues this chapter cites changed after it was written (the pointers show the new values by themselves):\n"
        + "\n".join(f"- {c}" for c in changes)
        + "\nRead every sentence that describes, compares or explains these values and make it true for the new ones "
        f"(what `results.comparisons` says now); leave the sentences that do not depend on them as they are; {pointers}."
    )


def replan_exhausted(failed: list[str]) -> str:
    return f"PRZEPLANOWANIE BEZ POSTEPU. NIEUDANE: {', '.join(failed)}. KONCZE PRACE Z JAWNA LISTA BRAKOW."


# --- redesign (§XXVIII.8): the designer's guidelines when the queue ended with failed vertices ------------------------
REDESIGN_NOTHING_CHANGES = (
    "REVISION: every module is `keep`, none changed, none was added or removed. The failed modules are rebuilt by the "
    "re-plan anyway; a revision exists to change the design: say which module changes, which is new or which goes."
)


def redesign_reason(failed: list[str]) -> str:
    return (
        "The queue ended and these vertices failed after every repair: " + ", ".join(failed) + ". Everything that passed its "
        "tests is only that: it passed its own tests. Read `implementation` (what the files really do) with "
        "`unresolved_errors` and decide what to change in the design."
    )


def redesign_missing_status(rel: str) -> str:
    return f"REVISION [{rel}]: no status in `revision.modules`; every module of the old and of the new outline needs one of keep, change, new, remove."


def redesign_bad_status(rel: str, status: str) -> str:
    return f"REVISION [{rel}]: status {status!r} is not one of keep, change, new, remove."


def redesign_status_mismatch(rel: str, status: str, reason: str) -> str:
    return f"REVISION [{rel}]: status {status} does not fit the outline: {reason}."


def redesign_keep_changed(rel: str) -> str:
    return f"REVISION [{rel}]: status keep, but its entry in the outline differs from the old one (purpose, depends_on or provides); say change, or restore the entry."


def redesign_task_constant(field: str) -> str:
    return (
        f"REVISION [academic_blueprint.{field}]: a fixed part of the task — the topic, the claim, the compared methods and "
        "the metrics stay as planned whatever the results; copy it unchanged. A hypothesis the results do not confirm is a "
        "valid result of the thesis, not a reason to change the question. Only the author may ask for another: then quote "
        "their words from `author_notes` in `revision.asked_by_author` under this field."
    )


def redesign_keep_asks_for_work(rel: str, why: str) -> str:
    return (
        f"REVISION [{rel}]: status keep, but its reason asks for work ({why!r}); a kept module is not rewritten, so that "
        "work would never be done. Say change and put the new responsibility in its outline entry, or give a reason "
        "why the module stays as it is."
    )


def redesign_change_involves_kept(rel: str, other: str, why: str) -> str:
    return (
        f"REVISION [{rel}]: its reason gives work to {other} ({why!r}), but {other} has status keep and will not be "
        f"rewritten. Say change for {other} and put that responsibility in its outline entry, or keep it in {rel}."
    )


def redesign_name_taken(rel: str) -> str:
    return f"REVISION [{rel}]: the workspace already has a file of this name that the outline does not plan; choose another path."


def redesign_change_feedback(rel: str, why: str) -> str:
    return f"REVISION [{rel}]: the designer changes this module: {why or 'the implementation does not do what the interface says'}."


def redesign_implementation_failed(rel: str) -> str:
    return f"The description of {rel} is missing: the auditor did not answer; judge it by its declarations and its errors."


def author_decisions(answers: list[tuple[str, str]]) -> str:
    """The author's answers to the interviewer's questions, appended to the topic the planner reads."""
    lines = "\n".join(f"- {question} -> {choice}" for question, choice in answers)
    return f"\n\nDecisions of the thesis author (answers to questions before planning; follow them):\n{lines}"


def author_marks(marks: dict[str, str]) -> str:
    """What the author said the folders of their project are, for the topic every agent reads."""
    meaning = {
        "project": "the project itself: the code the thesis is about",
        "results": "results, measured already: read and compare them, never measure them again; code in them is not the project's",
        "earlier_run": "earlier runs: old outputs, their code is not the project's",
    }
    lines = [f"  - {text}: {', '.join(f'{f}/' for f, m in sorted(marks.items()) if m == mark)}" for mark, text in meaning.items() if mark in marks.values()]
    return "- what the author says the folders are (the nearest named folder decides):\n" + "\n".join(lines)


def author_results(found: list[str]) -> str:
    """What the author's project says about its results, appended to the topic the planner reads: results it has are
    described, analysed and drawn from the files, results it lacks are measured by the project's own run."""
    if not found:
        return (
            "- results: the project has none of its own. The plan includes a measurement run that produces them "
            "(the entrypoint writes `results.csv`)."
        )
    return (
        "- results the project already has (its own measurements; the thesis describes, analyses and draws these):\n"
        + "\n".join(f"  - {line}" for line in found)
        + "\n  Do not measure again what they already show: the experiment module loads and aggregates these files into "
        "`results.csv` (the declared metrics are computed from them), and the thesis cites that table. Measure anew only "
        "what they lack, and only when the topic asks for it."
    )


def author_decision_during_run(question: str, choice: str) -> str:
    """The author's answer to a question asked during the build (the architect's `HITL`), appended to the topic."""
    return f"\n\nDecision of the thesis author during the work (follow it): {question} -> {choice}"


GATE_APPROVE = "Zatwierdzam"
GATE_NOTES = "Mam uwagi"
_GATE_STAGES = {
    "GATE_1_OUTLINE_APPROVAL": "zarys planu (teza, hipoteza, rozdziały, moduły)",
    "GATE_2_METHODOLOGY_APPROVAL": "interfejsy modułów, według których powstanie kod",
    "GATE_3_DEFENSE_APPROVAL": "gotową pracę, którą recenzent przyjął",
}


def gate_question(gate: str, unused_notes: bool = False) -> str:
    """The author is asked at a promotor gate; notes go back into the work, they never stop the run."""
    again = " Twoje poprzednie uwagi nie przełożyły się na zmiany — napisz, czego dokładnie dotyczą." if unused_notes else ""
    return f"Promotor: czy zatwierdzasz {_GATE_STAGES.get(gate, gate)}? Uwagi wrócą do pracy, przebieg idzie dalej.{again}"


def gate_notes_question(gate: str) -> str:
    return f"Co zmienić w: {_GATE_STAGES.get(gate, gate)}? Napisz swoimi słowami — im konkretniej, tym lepiej."


def author_gate_notes(notes: list[str]) -> list[str]:
    """The author's notes at a promotor gate, as findings for the stage they judged."""
    return [f"The thesis author (promotor gate) asks for a change; it outranks any critic: {n}" for n in notes]


PAUSE_QUESTION = "Przebieg wstrzymany. Pobierz pracę, popraw ją u siebie i wgraj z powrotem albo wpisz uwagi."
PAUSE_CONTINUE = "Kontynuuj bez uwag"
PAUSE_SEND = "Wysyłam poprawki"
PAUSE_DETAILS = (
    "Praca w LaTeX-u (`praca.zip`: `thesis.tex`, bibliografia, rysunki, klasa szablonu) jest do pobrania. "
    "Wartości z wyników są wpisane liczbami; komentarzy `%% adk:3.2` nie usuwaj — po nich harness wie, który "
    "podrozdział poprawiłeś. Twoje poprawki trafią do pracy wiernie, uwagi ocenia agent i kieruje do tekstu albo "
    "do metody (przeprojektowanie)."
)
PAUSE_NO_EXPORT = "Pracy jeszcze nie ma albo nie dała się złożyć do LaTeX-a: możesz wpisać uwagi."


def author_comment(section: str, passage: str, comment: str) -> str:
    """The author's comment on a passage they selected in the viewer (comment mode), in their words."""
    where = f"section {section}" if "." in section else f"the opening of chapter {section}"
    quoted = f" on the passage “{passage}”" if passage else ""
    return f"The author commented on {where}{quoted}: “{comment}”"


def author_changed_part(part: str) -> str:
    where = f"section {part}" if "." in part else f"the opening of chapter {part} (before its first section)"
    return f"The author replaced passages of {where} with their own words"


def _author_change(c: dict[str, str]) -> str:
    if c.get("source") == "markup":
        return f"[{c['id']}] the LaTeX “{c['passage']}” became “{c['replacement']}” (carry it as the Markdown it was rendered from)"
    if not c["replacement"]:
        return f"[{c['id']}] delete “{c['passage']}”"
    return f"[{c['id']}] “{c['passage']}” -> “{c['replacement']}”"


def author_changes_fix(changes: list[dict[str, str]]) -> str:
    return (
        "put each of the author's changes into thesis.md, with edits (Form C) of those passages. The author's text is "
        "not up for discussion: you may not refuse it, leave it out or change what it says. You may only polish it so "
        "it fits the sentence: punctuation, capital letters, typos, an ending; a value of the results stays its "
        "`\\ref_*` pointer. The changes: " + " ; ".join(_author_change(c) for c in changes)
    )


def author_changes_dropped(missing: list[dict[str, str]]) -> str:
    return (
        "Nothing of the answer was saved: the author's changes are not in the text, and the author's text must be "
        "taken (only punctuation, capital letters, typos and endings may differ): "
        + " ; ".join(_author_change(c) for c in missing) + "."
    )


AUTHOR_COMMENT_FIX = (
    "change that passage as the comment asks, and only what it asks; the rest of the section stays as it is"
)


def author_task_retry(issues: list[str]) -> str:
    """The second run of an author task that failed: why the first was not saved."""
    why = " | ".join(issues) or "the change was not verified"
    return (
        f"This request failed once: {why}. Its edits did not apply, so this time send no 'edits': return the section "
        "whole, rewritten under its title (Form B), with what the author asks carried out in it. Keep its content, its "
        "pointers and every word the author wrote; drop what the section repeats of itself."
    )


def draws_figures(files: list[str]) -> str:
    """The figures module's role, for the author feedback triage."""
    return f"Draws every figure of the results ({', '.join(files) or 'figures/*.png'}): how a figure looks and what it shows is changed here."


def on_figure(figure: str, problem: str) -> str:
    """An author's note on a figure, sent to the module that draws it."""
    return f"The author's note on the figure {figure}: {problem}"


def runs_experiment(outputs: list[str]) -> str:
    """The entrypoint's role, for the author feedback triage."""
    return f"Runs the experiment and writes {', '.join(outputs) or 'its results'}."


def author_guidance(items: list[str]) -> str:
    """The author's preferences for the whole thesis, appended to the topic every agent reads."""
    return "\n\nThe thesis author's guidance for the whole thesis (follow it in every chapter, also those written later):\n" + "\n".join(f"- {g}" for g in items)


def author_request_not_applied(description: str) -> str:
    """A request of the author that two runs of its task did not carry out: for the final review."""
    request = description.partition("The author outranks every critic: ")[2] or description
    return f"Prośba autora nie została naniesiona przez pisarza (dwie próby): {request[:1500]}"


AUTHOR_REQUEST_LEAD = "The author outranks every critic: "
AUTHOR_REQUEST_END = ". Keep every rule of your prompt: "


def author_request_words(description: str) -> str:
    """The author's request inside the description of their task (`author_section_task`)."""
    return description.partition(AUTHOR_REQUEST_LEAD)[2].partition(AUTHOR_REQUEST_END)[0] or description


def author_request_unmet(missing: str) -> str:
    """The author request critic's answer: the revision did not do what the author asked."""
    return f"AUTHOR_REQUEST_UNMET: the text does not yet do what the thesis author asked: {missing or 'the request is not carried out'}"


def author_section_task(target: str, findings: list[str]) -> str:
    return (
        f"Revise {target} as the thesis author asks: they paused the run, read the thesis and edited it or wrote "
        "notes. The author outranks every critic: " + " | ".join(findings) + ". Keep every rule of your prompt: "
        "results only through `\\ref_ast`, `\\ref_csv` and `\\ref_lit` pointers, cite only `available_citation_keys`, "
        "name no code files or identifiers."
    )


def author_unmarked_change(exported: str, edited: str, limit: int = 6000) -> str:
    """The author's change of a LaTeX without section marks (a run older than 9.12): the whole diff as one note."""
    import difflib

    diff = "\n".join(difflib.unified_diff(exported.splitlines(), edited.splitlines(), "wyeksportowany", "autor", lineterm="", n=1))
    return "Autor poprawił pracę w LaTeX-u (bez znaczników podrozdziałów); przenieś te zmiany do właściwych podrozdziałów:\n" + diff[:limit]


def author_import_unreadable(name: str, error: str) -> str:
    return f"Plik autora {name} nie dał się odczytać ({error[:200]}); jego poprawki nie weszły do pracy."


def architect_question_details(failed_agent: str, rationale: str) -> str:
    """What the author reads beside the architect's question: who keeps failing and why no rule fixes it."""
    why = rationale or "sprzeczność w temacie, której żadna reguła nie rozstrzygnie."
    return f"**Kto nie daje rady:** agent `{failed_agent}`, mimo poprawek.\n\n**Dlaczego pytam:** {why}"


def research_direction_question(count: int) -> str:
    return f"Kierunek pracy: badacz literatury proponuje {count} kierunki na podstawie stanu wiedzy. Który wybierasz?"


NO_AUTHOR_RESULTS = "Nie mam tych wyników: pomiń tę metrykę"


def author_results_question(metric: str) -> str:
    return (
        f"Wybrany kierunek mierzy „{metric}”, a w Twoich plikach tych wyników nie ma, a system ich tu nie zmierzy. "
        "Podaj ścieżkę pliku z wynikami w projekcie albo same wyniki."
    )
