"""Simulated agents: they answer instead of a model, through the one seam the harness offers (`set_llm_handler`).
Everything else in a simulated run is the real harness. For a benchmark scenario the agents make the mistakes a
small model makes on its first try (`scenarios.FLAWS`) and correct them from the harness's feedback, so a run
exercises plan validation, the plan critic, the spec gate, hypergraph extensions and the repair loop."""

from __future__ import annotations

import ast
import re
import textwrap
from pathlib import Path
from typing import Any

from adk.mocks.scenarios import ENTRYPOINT, MockScenario
from adk.mocks.staged import outline_from_plan, staged_answer
from adk.tools.verification.contract_check import stub_source

_CHAPTER = re.compile(r"(?:chapter|rozdzia[lł])\s*(\d+)", re.I)
_NUMBERED_TITLE = re.compile(r"^\s*(?:(?:chapter|rozdzia[lł])\s*\d+|\d+[.:)]|[ivx]+[.:)]\s)", re.I)
# A note or comment that holds for the whole thesis (the triage's `guidance`): „nigdzie nie pisz…”, „w całej pracy…”.
_STANDING = re.compile(r"\b(?:nigdzie|nigdy|zawsze|wsz\u0119dzie|w ca\u0142ej pracy)\b", re.I)
_RENAME_ASKED = re.compile(r"(?:powinno|powinien|ma)\s+si\u0119\s+nazywa\u0107\s+[\u201e\"]?([^,.;\"\u201d]+?)(?=\s+i\s|[,.;\"\u201d]|$)", re.I)
_HELPER = 'FIGURE_DPI: int = 150\n"""Resolution of every saved figure."""\n'
_PLOTS_DEF = re.compile(r"^def generate_plots(\(.*?\)(?: -> [^:\n]+)?):[ \t]*$", re.M)


_LATER_SECTION = re.compile(r"(writes|revises) ONLY section (\d+\.(\d+)) \(([^)]*)\)")
# The sections every simulated plan declares for each chapter (§LV: a chapter is written section by section).
MOCK_SECTIONS = [{"title": "Zakres", "focus": "o czym jest rozdział"}, {"title": "Omówienie", "focus": "rozwinięcie"}]


# `\\frac` takes arguments, so the harness cannot wrap it alone (`text_autofix`, §LXXIII.2): the repair stays the writer's.
_BARE_MATH = " Łącznie daje to \\frac{15}{3} pomiarów na metodę."


def later_section(payload: dict[str, Any]) -> dict[str, Any] | None:
    """A writer's answer to a call for section N.k with k > 1: that section only, in a few plain sentences. The first
    section's call is answered with the whole chapter, so a planted mistake stays until the verification."""
    found = _LATER_SECTION.search(str((payload.get("task") or {}).get("description") or ""))
    # A revision of one section (§LVI) is answered with that section, the first one too.
    if not found or (found.group(3) == "1" and found.group(1) == "writes"):
        return None
    title = f"{found.group(2)} {found.group(4)}"
    body = "Rozdział rozwija tu omówione wcześniej zagadnienia i wiąże je z celem pracy."
    return {"section_title": title, "section_content": body, "summary": f"Wrote {title}."}


_NUMBERED = re.compile(r"\[¶(\d+)\] (.*?)(?=\n\n|\Z)", re.DOTALL)
_ON_FIGURES = re.compile(r"rysun|wykres|figure|plot", re.IGNORECASE)


def _numbered_paragraph(existing: str, passage: str) -> tuple[int, str] | None:
    """(number, text) of the numbered paragraph `[¶n]` of `existing` that holds `passage`, as a writer reads it."""
    return next(((int(m.group(1)), m.group(2)) for m in _NUMBERED.finditer(existing) if passage in m.group(2)), None)


def with_author_changes(payload: dict[str, Any]) -> dict[str, Any] | None:
    """A writer's answer to a revision carrying the author's changes (`author_changes`, 12.12): the section written
    anew with the author's words in it, so the old passages are gone and each replacement stands, as the write
    checks. None without changes or without a section named in the call."""
    changes = payload.get("author_changes") or []
    found = _LATER_SECTION.search(str((payload.get("task") or {}).get("description") or ""))
    if not changes or not found:
        return None
    title = f"{found.group(2)} {found.group(4)}"
    kept = [str(c.get("replacement") or "") for c in changes if c.get("source") != "markup" and c.get("replacement")]
    body = " ".join(kept) or "Rozdział rozwija tu omówione wcześniej zagadnienia."
    return {"section_title": title, "section_content": body, "summary": f"Took the author's changes in {title}."}


def _broken_plots(script: str) -> str:
    """The figures script whose declared function (same signature) raises when the harness runs it."""
    found = _PLOTS_DEF.search(script)
    signature = found.group(1) if found else "() -> None"
    renamed = script.replace("generate_plots(", "_generate_plots_impl(")  # the definition and its calls (`__main__`)
    return renamed + (
        f"\n\ndef generate_plots{signature}:\n"
        '    """Figures."""\n'
        '    raise ValueError("simulated: the figure data is missing")\n'
    )


def _with_keyword(promise: str) -> str:
    """A promise as a model writes it: a class as `class X: <Class>`, a function as `def f() -> None`."""
    if "." in promise or promise.isupper():
        return promise
    return f"class {promise}: <Class>" if promise[:1].isupper() else f"def {promise}() -> None"


def _chapter_role(index: int, count: int) -> str:
    """The role a simulated planner gives a chapter by its place: framing first, results and conclusions last."""
    if index == 1:
        return "introduction"
    if index == count:
        return "conclusions"
    if index == count - 1:
        return "experiments"
    return "literature" if index == 2 else "method"


_ONLY_FUNCTION = re.compile(r"implements ONLY `([\w.]+)`")


def _symbol_source(code: str, symbol: str) -> str | None:
    """The source of a top-level function or a `Class.method` of `code` (None when it has none)."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None
    owner, _, name = symbol.rpartition(".")
    scope: list[ast.stmt] = tree.body
    if owner:
        cls = next((n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == owner), None)
        scope = cls.body if cls else []
    node = next((n for n in scope if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name), None)
    if node is None:
        return None
    segment = ast.get_source_segment(code, node) or ""
    return textwrap.dedent(segment) + "\n" if segment else None


def _first_answer(payload: dict[str, Any]) -> bool:
    """The agent's first attempt at a task: no rejected answer, no repair, no planner feedback."""
    task = payload.get("task") if isinstance(payload.get("task"), dict) else {}
    return not payload.get("rejected_answer") and not task.get("repair_of") and not payload.get("error_feedback")


METHOD_DIAGRAM = (
    "\n\n\\begin{figure}[htbp]\\centering\n"
    "\\begin{tikzpicture}[node distance=1.2cm, every node/.style={draw, rounded corners, align=center}]\n"
    "\\node (in) {Dane wej\u015bciowe};\n\\node (m) [below=of in] {Metoda};\n\\node (out) [below=of m] {Wyniki};\n"
    "\\draw[-{Stealth}] (in) -- (m);\n\\draw[-{Stealth}] (m) -- (out);\n"
    "\\end{tikzpicture}\n\\caption{Przep\u0142yw danych w metodzie.}\\label{fig:method_flow}\n\\end{figure}\n\n"
    "Przep\u0142yw danych przedstawia Rysunek~\\ref{fig:method_flow}."
)


def with_method_diagram(answer: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
    """A writer that follows its prompt draws the diagram of the method in the `method` chapter (§L)."""
    def drawn(text: str) -> str:
        return text if "\\begin{tikzpicture}" in text else text + METHOD_DIAGRAM

    if "section_content" in answer and (payload.get("chapter") or {}).get("role") == "method":
        return {**answer, "section_content": drawn(answer["section_content"])}
    planned = [c for c in payload.get("planned_chapters") or [] if isinstance(c, dict)]
    method = next((int(c["index"]) for c in planned if c.get("role") == "method" and str(c.get("index", "")).isdigit()), None)
    sections = answer.get("sections")
    if isinstance(sections, list) and method and method <= len(sections):
        sections = [{**s, "section_content": drawn(s["section_content"])} if i == method else s for i, s in enumerate(sections, 1)]
        return {**answer, "sections": sections}
    return answer


class SimulatedAgents:
    """Callable installed with `set_llm_handler`: (agent, system prompt, payload, tier) -> answer."""

    def __init__(self, scenario: MockScenario) -> None:
        self.scenario = scenario
        self.flaws_left = set(scenario.flaws)
        self.calls: dict[str, int] = {}
        self.blocked_modules: set[str] = set()  # modules whose critic has blocked (the second flaw needs another one)

    def _flaw(self, name: str) -> bool:
        """Make this mistake once."""
        if name in self.flaws_left:
            self.flaws_left.discard(name)
            return True
        return False

    def __call__(self, agent: str, _system_prompt: str, payload: dict[str, Any], _tier: str) -> dict[str, Any]:
        self.calls[agent] = self.calls.get(agent, 0) + 1
        if agent == "task_planner":
            return self._replan(payload.get("repair_dossier") or {})
        if agent == "plan_outline":
            return self._revision(payload) if "revision" in payload else self._outline(payload)
        if agent == "implementation_auditor":
            return self._described(payload)
        if agent == "plan_module":
            return self._module(payload)
        if agent == "module_critic_guard":
            rel = str((payload.get("module") or {}).get("file") or "")
            if self._flaw("module_critic_blocks_once") or (
                rel not in self.blocked_modules and self.blocked_modules and self._flaw("second_module_critic_blocks")
            ):
                self.blocked_modules.add(rel)
                return {"status": "FAIL", "issues": [{
                    "blocking": True, "where": rel, "problem": "the interface does not say what its values mean",
                    "fix": "state the meaning of every value in the docstrings",
                }]}
            return {"status": "PASS", "issues": []}
        if agent == "outline_critic_guard":
            return staged_answer(self._plan(payload), agent, payload) or {}
        if agent == "plan_critic_guard":
            if self._flaw("critic_blocks_once"):
                return {"status": "FAIL", "issues": [{
                    "blocking": True, "where": "academic_blueprint", "problem": "the success criterion is not stated",
                    "fix": "state the criterion in thesis_statement",
                }]}
            return {"status": "PASS", "issues": []}
        if agent == "plan_change_guard":
            return {"decision": "KEEP", "reason": "simulated: the interface stands"}
        if agent == "topic_interviewer":
            if payload.get("conversation"):  # one round of questions, then it understands
                return {"understood": True, "questions": []}
            return {"understood": False, "questions": [{
                "question": "Z jaką metodą bazową porównać wynik?", "options": ["Losowy przeciwnik", "Strategia heurystyczna"],
                "why": "simulated: the baseline decides the experiment",
            }]}
        if agent == "evolution_architect":
            return self._architect(payload)
        if agent == "prompt_consolidator":
            rules = payload.get("accumulated_rules", [])
            return {
                "agent_id": payload.get("agent_id", "seed_coder"),
                "consolidated_invariant": f"Consolidated directive from {len(rules)} rules: "
                + " | ".join(str(r).strip() for r in rules[:4]),
                "redacted_base_prompt": None,
                "discarded_redundant_rules_count": max(0, len(rules) - 1),
                "summary": f"Consolidated {len(rules)} prompt rules.",
            }
        if agent == "code_auditor":
            return {"findings": []}
        if agent == "author_request_critic":
            # The revision did what the author asked unless the flaw says otherwise once (§LXX).
            if self._flaw("author_request_unmet"):
                return {"applied": False, "missing": "Fragment wskazany przez autora jest nadal bez zmian."}
            return {"applied": True, "missing": ""}
        if agent == "author_feedback_triage":
            # Each note to the first chapter written so far, as the author asked (§LXIII).
            first = min((int(n) for n in payload.get("chapters") or {}), default=0)
            # A comment is about the text of its own section (the harness keeps its place). One that names a new title
            # (C2 of 02, 13.12: „to powinno się nazywać metodologia i też …”) is a rename and, for the rest, an edit.
            # A note on the figures goes to a figure of `figures` (H), whose module draws it (§LXX).
            figures = sorted(payload.get("figures") or {})
            findings = [
                {"type": "code_bug", "where": figures[0], "problem": f"Autor: „{note}”", "fix": "Poprawić rysunek."}
                if figures and _ON_FIGURES.search(note) else
                {"type": "edit_section", "where": f"thesis.md#ch{first}", "problem": f"Autor: „{note}”", "fix": "Zrobić, o co prosi autor."}
                for note in payload.get("author_notes") or [] if first
            ]
            for c in payload.get("author_comments") or []:
                text, edit = str(c.get("comment") or ""), True
                if title := _RENAME_ASKED.search(text):
                    findings.append({"type": "rename_section", "title": title.group(1).strip().capitalize(), "comment": c.get("id")})
                    edit = bool(_RENAME_ASKED.sub("", text).strip(" ,.-—"))
                if edit:
                    findings.append({"type": "edit_section", "where": f"thesis.md#ch{str(c.get('section')).split('.')[0]}",
                                     "problem": f"Autor: „{text}”", "fix": "Zmienić ten fragment.", "comment": c.get("id")})
            asked = [*(payload.get("author_notes") or []), *(str(c.get("comment") or "") for c in payload.get("author_comments") or [])]
            return {"findings": findings, "guidance": [str(a) for a in asked if _STANDING.search(str(a))]}
        if agent == "redteam_critic_guard":
            return {"verdict": "ACCEPT", "findings": [], "summary": "The code, the results and the text agree."}
        if agent == "thesis_reviewer":
            # Accepts; with `reviewer_sends_back` the first reading returns the last chapter once (§XLI.5 C). What it
            # asked before is fixed by the revision (with `reviewer_never_converges` the next finding is elsewhere).
            fixed = [{"id": f["id"], "status": "fixed", "reason": "Revised."} for f in payload.get("open_findings") or []]
            return {**self._thesis_review(payload), "open_findings_status": fixed}
        if agent == "background_researcher":
            return self._state_of_the_art(payload)
        if agent == "discoverer_researcher":
            return self._directions(payload)
        return self._builder(payload)

    def _thesis_review(self, payload: dict[str, Any]) -> dict[str, Any]:
        """The reviewer's findings of one reading (§XLI.5 C, §LVI P7/P9)."""
        last = max((int(n) for n in payload.get("words_per_chapter") or {}), default=0)
        if last and "reviewer_never_converges" in self.scenario.flaws:
            # 02 of 4.12: every reading finds as much as the one before, in other places (§LVI P7/P9).
            self._flaw("reviewer_never_converges")
            self.review_readings = getattr(self, "review_readings", 0) + 1
            chapter = (self.review_readings - 1) % last + 1
            finding = {"type": "edit_section", "where": f"thesis.md#ch{chapter}",
                       "problem": f"W podrozdziale {chapter}.2 wniosek nie wynika z wyników.", "fix": "Oprzeć wniosek na tabeli wyników.",
                       "severity": "blocking", "blocking_kind": "unsupported_claim"}
            return {"verdict": "REVISE", "findings": [finding], "summary": "Jedna uwaga."}
        if last and self._flaw("reviewer_sends_back"):
            finding = {"type": "edit_section", "where": f"thesis.md#ch{last}", "problem": "The conclusions do not settle the thesis statement.", "fix": "Settle the thesis statement.",
                       "severity": "blocking", "blocking_kind": "missing_element"}
            return {"verdict": "REVISE", "findings": [finding], "summary": "One chapter to revise."}
        return {"verdict": "ACCEPT", "findings": [], "summary": "The thesis can be defended."}

    # --- planning ---------------------------------------------------------------------------------------------

    def _plan(self, payload: dict[str, Any]) -> dict[str, Any]:
        """The plan a good planner would make for the scenario (answered stage by stage through `staged_answer`)."""
        sc = self.scenario
        chapters = [
            {"index": i, "title": title, "focus": title.partition(":")[2].strip() or title, "role": _chapter_role(i, len(sc.thesis_chapters)),
             "sections": MOCK_SECTIONS}
            for i, (title, _body) in enumerate(sc.thesis_chapters, 1)
        ]
        return {
            "thesis_type": str((payload.get("detected_template") or {}).get("thesis_type") or "inzynierska"),
            "interfaces": sc.interfaces(),
            "entrypoint": ENTRYPOINT,
            "plots": "plot_results.py:generate_plots" if sc.plot_script else "",
            "academic_blueprint": {
                "thesis_title": str(payload.get("user_prompt", ""))[:80],
                "thesis_statement": sc.thesis_statement,
                "baseline_comparison": "The proposed method against the baseline on the declared metrics.",
                # The baseline reproduces the paper the chosen direction builds on (§LIX); without one, a classic method.
                "parameters": next((rel for rel in sc.interfaces() if rel.endswith("config.py")), ENTRYPOINT.partition(":")[0]),
                "baseline_source": str((payload.get("research_direction") or {}).get("builds_on") or "none: no papers were found"),
                "metrics": list(sc.metrics),
                # F6: the mock experiments write `proposed` and `baseline` rows; the first metric decides.
                **({"hypothesis": {"method": "proposed", "baseline": "baseline", "metric": sc.metrics[0], "better": "higher"}} if sc.metrics else {}),
                "planned_chapters": chapters if sc.name != "default" else [
                    {"index": 1, "title": "Wstęp i formalizacja problemu", "role": "introduction", "sections": MOCK_SECTIONS},
                    {"index": 2, "title": "Przegląd literatury i stan wiedzy", "role": "literature", "sections": MOCK_SECTIONS},
                    {"index": 3, "title": "Architektura i implementacja algorytmu", "role": "method", "sections": MOCK_SECTIONS},
                    {"index": 4, "title": "Ewaluacja empiryczna i analiza porównawcza wyników", "role": "experiments", "sections": MOCK_SECTIONS},
                    {"index": 5, "title": "Wnioski i podsumowanie badań", "role": "conclusions", "sections": MOCK_SECTIONS},
                ],
            },
            "missing_agent_specialization": self.scenario.missing_specialization,
        }

    def _module(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Stage 2. The first interface of the entrypoint's module may lack the function it was to provide."""
        answer = staged_answer(self._plan(payload), "plan_module", payload) or {}
        file, _, func = ENTRYPOINT.partition(":")
        if (payload.get("module") or {}).get("file") == file and not payload.get("feedback") and self._flaw("module_misses_promise"):
            for item in answer.get("functions", []):
                if item["signature"].startswith(f"{func}("):
                    item["signature"] = f"_{item['signature']}"
        return answer

    def _outline(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Stage 1. The first outline may carry a module the experiment never uses; a correction changes only what
        the feedback is about."""
        current = payload.get("current_outline")
        if isinstance(current, dict):
            fixed = {**current, "modules": [m for m in current.get("modules") or [] if m.get("file") != "metrics_helpers.py"]}
            if any("PLAN_CRITIC" in str(f) for f in payload.get("feedback") or []):
                blueprint = dict(fixed.get("academic_blueprint") or {})
                blueprint["thesis_statement"] = str(blueprint.get("thesis_statement") or "") + (
                    " Success: the proposed method beats the baseline on every declared metric."
                )
                fixed["academic_blueprint"] = blueprint
            if any("author_project" in str(f) for f in payload.get("feedback") or []):
                self._flaw("planner_ignores_project")  # the plan beside the author's project (22.12): now it uses their code
                entry = str(fixed.get("entrypoint") or "").partition(":")[0]
                theirs = getattr(self.rp, "AUTHOR_MODULES", [])
                fixed["modules"] = [{**m, "depends_on": [*m["depends_on"], *theirs]} if m["file"] == entry else m for m in fixed["modules"]]
            if any("existing_results" in str(f) for f in payload.get("feedback") or []):
                self._flaw("planner_ignores_results")  # it planned to measure again what the author marked as measured
                entry, read = str(fixed.get("entrypoint") or "").partition(":")[0], payload["existing_results"][0]
                fixed["modules"] = [{**m, "purpose": f"{m['purpose']} Reads {read}."} if m["file"] == entry else m for m in fixed["modules"]]
            return fixed
        outline = outline_from_plan(self._plan(payload))
        if self._flaw("outline_promises_with_keywords"):
            for module in outline["modules"]:
                module["provides"] = [_with_keyword(p) for p in module["provides"]]
        if self._flaw("outline_promises_nested_member"):
            # 01 of 13.12: a member of a member, which no interface can declare (§LXXII); the function is what counts.
            for module in outline["modules"]:
                if "train_and_evaluate" in module["provides"]:
                    module["provides"] = [*module["provides"], "train_and_evaluate.result.mean"]
        if self.scenario.flaws and self._flaw("planner_unrunnable_plan"):
            outline["modules"].append({"file": "metrics_helpers.py", "purpose": "Metric helpers.", "depends_on": [], "provides": ["normalized"]})
        return outline

    def _revision(self, payload: dict[str, Any]) -> dict[str, Any]:
        """The designer after a failed queue: the outline as it is, every failed module `change`, the rest `keep`."""
        current = payload["current_outline"]
        failed = {str(v) for v in payload["revision"].get("failed") or []}
        modules = {}
        for module in current.get("modules") or []:
            rel = str(module["file"])
            rebuilt = rel in failed or f"tests/test_{Path(rel).stem}.py" in failed
            modules[rel] = {"status": "change" if rebuilt else "keep", "why": "its implementation failed" if rebuilt else "it works"}
        return {**current, "revision": {"modules": modules, "diagnosis": {}}}

    def _described(self, payload: dict[str, Any]) -> dict[str, Any]:
        """The auditor: every function of the card does what its signature says."""
        card = payload.get("card") or {}
        if str(payload.get("file")).endswith("*.py"):  # a package of the author's code, read before the plan
            return {"role": "code", "summary": f"Simulated: {card.get('files')} module(s) of the author.", "measures": [{"what": "result of one run", "how": "countable"}]}
        if "files" in card and "functions" not in card:  # a file of the author that is no code
            return {"role": "parameters" if str(payload.get("file")).endswith(".json") else "documentation", "summary": f"Holds {card.get('files')} file(s): {card.get('shape') or 'text'}."}
        functions = card.get("functions") or []
        return {"functions": {f["name"]: f"Does what its signature says: {f['signature']}." for f in functions}, "matches_interface": True, "suspicious": []}

    def _replan(self, dossier: dict[str, Any]) -> dict[str, Any]:
        """New tasks for the failed vertices, one each."""
        tasks = []
        for entry in dossier.get("failed") or []:
            vertex, kind = str(entry.get("vertex")), str(entry.get("kind"))
            if kind == "chapter":
                number = vertex.rpartition("#ch")[2]
                tasks.append({"target_node": "thesis.md", "description": f"Chapter {number}: rewrite it", "assigned_agent": "seed_writer"})
            else:
                agent = "seed_tester" if kind == "test" else "seed_coder"
                tasks.append({"target_node": vertex, "description": f"Rewrite {vertex}: the earlier attempts failed", "assigned_agent": agent})
        return {"tasks": tasks}

    def _architect(self, payload: dict[str, Any]) -> dict[str, Any]:
        if payload.get("missing_specialization"):
            return {
                "action": "CREATE_AGENT", "decision": "CREATE_AGENT", "specialization": payload["missing_specialization"],
                "layer": payload.get("target_layer", "building"), "domain": payload.get("target_layer", "building"),
            }
        if (payload.get("pattern") or {}).get("category") == "critic":
            # Blockers of a planning critic on one planner in several places (plan_evolution): a rule for that planner.
            return {
                "action": "MUTATE_AGENT", "decision": "MUTATE_AGENT", "agent_id": payload.get("failed_agent", "plan_module"),
                "rule": "When you design an interface, state what every value means and who uses it, because the critic judges only what the interface states.",
            }
        # A well-behaved architect (evolution_architect.md): roles it fails beside roles it does at the first try → split
        # the failing roles off to a child of their own (§XLIX).
        record = (payload.get("pattern") or {}).get("role_record") or {}
        failing = sorted(r for r, c in record.items() if c.get("failed") or c.get("after_repair", 0) > c.get("first_try", 0))
        doing_well = sorted(r for r in record if r not in failing and record[r].get("first_try"))
        if failing and doing_well and not payload.get("split_agent_id"):
            return {
                "action": "SPLIT_AGENT", "decision": "SPLIT_AGENT", "agent_id": payload.get("failed_agent"),
                "sub_specializations": [{"name": f"{failing[0]}_specialist", "roles": failing}, {"name": "generalist", "roles": doing_well}],
                "rationale": f"fails at {', '.join(failing)}, does {', '.join(doing_well)} at the first try",
            }
        # Its longer calls fail more than its shorter ones (`load`, §LXXIII.1): a rule would lengthen them all, so
        # split into a writer that reads only the inputs it needs and a child for the repairs.
        load = payload.get("load") or {}
        longer, shorter = load.get("failed_share_longer_half"), load.get("failed_share_shorter_half")
        if longer is not None and shorter is not None and longer >= shorter + 0.2 and not payload.get("split_agent_id"):
            roles = sorted(record) or ["module"]
            inputs = list(load.get("inputs") or {})
            return {
                "action": "SPLIT_AGENT", "decision": "SPLIT_AGENT", "agent_id": payload.get("failed_agent"),
                "sub_specializations": [
                    {"name": "focused_writer", "roles": roles, "inputs": inputs[1:]},
                    {"name": "repairer", "roles": ["repair"]},
                ],
                "rationale": f"longer calls fail {longer}, shorter {shorter}",
            }
        if (payload.get("pattern") or {}).get("category") == "author":
            # The author's requests at several places of one writer (`_learn_from_author`): a way of writing.
            return {
                "action": "MUTATE_AGENT", "decision": "MUTATE_AGENT", "agent_id": payload.get("failed_agent", "seed_writer"),
                "rule": "When you describe the method, name each step in the terms the topic gives before its details, because the author reads the text for the method first.",
            }
        if payload.get("split_agent_id") or int(payload.get("agent_failure_count", 0)) >= 2:
            return {
                "action": "SPLIT_AGENT", "decision": "SPLIT_AGENT",
                "agent_id": payload.get("split_agent_id") or payload.get("failed_agent", "seed_tester"),
                "sub_specializations": payload.get("sub_specializations", ["unit_testing", "edge_case_testing"]),
            }
        if payload.get("synthesize_tool") or payload.get("validator_code") or payload.get("tool_code"):
            name = payload.get("validator_name") or payload.get("tool_name") or "custom_validator.py"
            code = payload.get("validator_code") or payload.get("tool_code") or ""
            bad = payload.get("bad_sample_input") or payload.get("bad_sample") or "BAD"
            good = payload.get("good_sample_input") or payload.get("good_sample") or "GOOD"
            return {
                "action": "CREATE_TOOL", "decision": "CREATE_TOOL", "validator_name": name, "validator_code": code,
                "bad_sample_input": bad, "good_sample_input": good, "tool_name": name, "tool_code": code,
                "bad_sample": bad, "good_sample": good,
            }
        return {
            "action": "MUTATE_AGENT", "decision": "MUTATE_AGENT", "agent_id": payload.get("failed_agent", "seed_coder"),
            "rule": "When implementing a planned function, keep its declared signature, because callers and tests rely on it.",
        }

    # --- building -----------------------------------------------------------------------------------------------

    def _state_of_the_art(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Every paper on the topic, with the first of its claims; its own searches only when the harness found nothing."""
        return {
            "state_of_the_art": [
                {"key": p["key"], "approach": str(p.get("methodology") or p.get("title") or ""), "evaluated_on": str(p.get("dataset") or ""),
                 "reported": [c["id"] for c in (p.get("claims") or [])[:1]], "limits": str(p.get("limitation") or "")}
                for p in payload.get("papers") or [] if p.get("key")
            ],
            "off_topic": [], "more_queries": [] if payload.get("papers") else ["tabular q-learning games"],
        }

    def _directions(self, payload: dict[str, Any]) -> dict[str, Any]:
        """One direction that builds on the first paper of the state of the art."""
        first = next((str(e["key"]) for e in payload.get("state_of_the_art") or [] if e.get("key")), "")
        return {"directions": [{
            "title": "Porównanie proponowanej metody z metodą bazową", "gap": f"{first} leaves the comparison open",
            "builds_on": self._builds_on(first), "proposal": self.scenario.thesis_statement or "the proposed method",
            "hypothesis": "the proposal against the baseline", "metric": (self.scenario.metrics or ["score"])[0],
        }]}

    def _builds_on(self, first_key: str) -> str:
        return first_key or "none: no papers were found"

    def _builder(self, payload: dict[str, Any]) -> dict[str, Any]:
        sc = self.scenario
        target = str(payload.get("target_file") or "")
        first = _first_answer(payload)
        # Answers follow the target file, not the agent: a repair of core.py may be handed to the tester.
        if Path(target).name.startswith("test_"):
            code = sc.test_code
            if first and self._flaw("tester_uses_undeclared_name"):
                code = "from core import not_in_the_interface  # noqa: F401\n" + code
            return {"test_file": target, "test_code": code, "summary": "Unit tests through the declared API."}
        if target.endswith(".py") and "config" in Path(target).stem:
            return {"ast_edits": [{"symbol": sym, "code": code} for sym, code in sc.config_ast_nodes], "summary": "Configuration constants."}
        if target.endswith("plot_results.py") and sc.plot_script:
            plot_script = sc.plot_script
            if first and self._flaw("plot_run_fails"):
                plot_script = _broken_plots(plot_script)
            if self._flaw("coder_adds_helper"):
                lines = plot_script.splitlines(keepends=True)
                at = 1 if lines and lines[0].startswith("from __future__") else 0
                script = "".join(lines[:at]) + "from plot_style import FIGURE_DPI  # noqa: F401\n" + "".join(lines[at:])
                return {"files": [{"filename": "plot_style.py", "content": _HELPER}, {"filename": target, "content": script}], "summary": "Plots with a style helper."}
            return {"source_code": plot_script, "summary": "Plots of the results."}
        if target.endswith(".py"):
            code = sc.core_code
            entry_func = ENTRYPOINT.partition(":")[2]
            only = _ONLY_FUNCTION.search(str(payload["task"].get("description")))
            writes_entry = not only or only.group(1) == entry_func  # the call that writes the entrypoint function
            if first and target == ENTRYPOINT.partition(":")[0] and writes_entry and self._flaw("coder_breaks_signature"):
                code = code.replace(f"def {entry_func}(", f"def {entry_func}_all(", 1)
            elif first and target == ENTRYPOINT.partition(":")[0] and self._flaw("coder_leaves_stub"):
                code = stub_source(code) or code
            # A module written one function per answer: like the real coder, only the function the call names.
            if only and (part := _symbol_source(code, only.group(1))):
                return {"ast_edits": [{"symbol": only.group(1), "code": part}], "summary": f"Implemented {only.group(1)}."}
            return {"source_code": code, "summary": f"Implemented {target}."}
        return self._writer(payload, first)

    def _writer(self, payload: dict[str, Any], first: bool) -> dict[str, Any]:
        if taken := with_author_changes(payload):
            return taken
        if section := later_section(payload):
            # 02 of 4.12: a later section of a chapter with `	imes` outside math; the check of the whole thesis must
            # place it (chapter, section, passage) and the repair revise that section alone (§LVI P3/P4).
            chapter = section["section_title"].partition(".")[0]
            if chapter != "1" and "writes ONLY" in str(payload["task"]["description"]) and self._flaw("writer_bare_math_in_section"):
                section = {**section, "section_content": section["section_content"] + _BARE_MATH}
            if "revises ONLY" in str(payload["task"]["description"]) and _BARE_MATH in str(payload.get("existing_content") or ""):
                # F2: the repair edits the one passage the finding names instead of writing the section again; by the
                # number of its paragraph when the section is numbered (§LXX)
                fixed = " Łącznie daje to $\\frac{15}{3}$ pomiarów na metodę."
                if self._flaw("writer_flat_edit"):  # 02 of 13.12: the one edit not wrapped in `edits` (§LXXII)
                    return {"find": _BARE_MATH, "replace": fixed, "summary": "Math in $...$."}
                if hit := _numbered_paragraph(str(payload.get("existing_content") or ""), _BARE_MATH):
                    return {"edits": [{"paragraph": hit[0], "text": hit[1].replace(_BARE_MATH, fixed)}], "summary": "Math in $...$."}
                return {"edits": [{"find": _BARE_MATH, "replace": fixed}], "summary": "Math in $...$."}
            return section
        return with_method_diagram(self._writer_answer(payload, first), payload)

    def _writer_answer(self, payload: dict[str, Any], first: bool) -> dict[str, Any]:
        sc = self.scenario
        task = payload.get("task") if isinstance(payload.get("task"), dict) else {}
        # A repair of a chapter targets thesis.md: its chapter is only in `task_context`.
        description = f"{task.get('task_context', '')} {task.get('description', '')}"
        match = _CHAPTER.search(description)
        chapters = sc.thesis_chapters
        if match and 1 <= int(match.group(1)) <= len(chapters):
            title, body = chapters[int(match.group(1)) - 1]
            if not _NUMBERED_TITLE.match(title) and isinstance(payload.get("chapter"), dict):
                # The fixture's own unnumbered title is no planned chapter; the write gate rejects it (§LIII).
                title = f"Rozdział {match.group(1)}: {payload['chapter'].get('title')}"
            if first and self._flaw("writer_bad_pointer"):
                body = body + "\n\nZob. \\ref_ast{core.py:no_such_symbol}."
            if first and self._flaw("writer_mechanical_slips"):
                # 12-13.12: the right symbol under a wrong file, a doubled backslash, a symbol outside math (§LXXIII.2)
                const = sc.config_ast_nodes[0][0]
                body = body + f"\n\nWspółczynnik \\\\gamma i \\alpha zależą od \\ref_ast{{settings.py:{const}}}."
            answer: dict[str, Any] = {"section_title": title, "section_content": body, "summary": f"Wrote {title}."}
        elif (anchor := str(task.get("target_node") or "").partition("#ch")[2]).isdigit() and isinstance(payload.get("chapter"), dict) and chapters:
            # A planned chapter the fixture has no text of (the default scenario plans five, has one): the chapter asked
            # for, under its planned title — answering with the fixture's own chapter put an unnumbered heading in its place.
            title = f"Rozdział {anchor}: {payload['chapter'].get('title')}"
            answer = {"section_title": title, "section_content": chapters[-1][1], "summary": f"Wrote {title}."}
        else:
            answer = {
                "sections": [{"section_title": t, "section_content": c} for t, c in chapters],
                "summary": f"Wrote {len(chapters)} chapter(s).",
            }
        if (payload.get("chapter") or {}).get("role") == "conclusions":  # the conclusions carry the abstract (§XLI.5 B4)
            answer["abstract"] = {
                "pl": "Praca porównuje proponowaną metodę z metodą bazową i opisuje wyniki przeprowadzonego eksperymentu.",
                "en": sc.thesis_statement,
                "keywords_pl": ["eksperyment", "metoda bazowa"], "keywords_en": ["experiment", "baseline"],
            }
        return answer
