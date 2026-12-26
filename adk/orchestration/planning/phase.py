"""Layer 1: the literature, the plan, the blueprint and promotor gates 1-2."""

from __future__ import annotations


import ast
import json
import re
from pathlib import Path
from typing import Any, Callable

from adk.tools.building.literature_engine import LITERATURE_FILE, REVIEW_FILE, planner_view

from adk.core.language import resolve_language
from adk.core.models import read_json_state, write_json_state
from adk.core.workspace_files import AUTHOR_BIB_FILE, PROJECT, folder_marks, is_test_file, mark_of
from adk.tools.verification.contract_check import public_api
from adk.tools.building.template_manager import (
    detect_template_from_prompt,
    prompt_user_for_template,
    resolve_template_name,
)
from adk.tools.building.experiment_runner import EXPERIMENT_TIMEOUT_S, SMOKE_TIMEOUT_S
from adk.tools.planning import bibliography, scout_literature
from adk.orchestration.planning.author_files import author_files_view, measures_view, results_view
from adk.tools.building.author_thesis import outline_of
from adk.orchestration.common import (
    _looks_like_workspace_path,
    available_package_imports,
)

def _existing_code(workspace: Path) -> dict[str, str]:
    """Python files the workspace already has before planning (a brownfield project), by relative path."""
    found: dict[str, str] = {}
    marks = folder_marks(workspace)
    for path in sorted(workspace.rglob("*.py")) if workspace.is_dir() else []:
        rel = path.relative_to(workspace)
        if {"logs", "__pycache__", "figures"} & set(rel.parts) or mark_of(rel.as_posix(), marks) != PROJECT:
            continue
        found[rel.as_posix()] = path.read_text(encoding="utf-8", errors="replace")
    return found


def existing_code_cards(existing: dict[str, str]) -> dict[str, str]:
    """What the outline and the main critic read of the existing code: per module the first line of its docstring and
    its public names with their parameters, counted by code. The sources go one at a time to the module stage that
    plans that file; all of them at once were 1.6M characters of a whole repository in one prompt (20.12, the model
    takes 262k tokens). Tests are left out, as in H (`add_existing_code`)."""
    cards: dict[str, str] = {}
    for rel, source in existing.items():
        if is_test_file(rel):
            continue
        api = public_api(source)
        if api is None:
            cards[rel] = "(does not parse)"
            continue
        tree = ast.parse(source)
        doc = (ast.get_docstring(tree) or "").strip().partition("\n")[0]
        classes = {node.name for node in tree.body if isinstance(node, ast.ClassDef)}
        names = [f"class {name}" if name in classes else f"{name}({', '.join(params)})" for name, params in api.items()]
        cards[rel] = "\n".join([doc, *names] if doc else names)
    return cards


def _custom_chapter_titles(planned_chapters: list[Any] | None) -> dict[int, str]:
    """Chapter number -> title from the blueprint's planned chapters (dicts or plain titles)."""
    titles: dict[int, str] = {}
    for idx, chapter in enumerate(planned_chapters or [], 1):
        if isinstance(chapter, dict):
            number = int(chapter.get("index") or chapter.get("chapter_index") or chapter.get("id") or idx)
            title = str(chapter.get("title") or chapter.get("chapter_title") or "").strip()
            if title:
                titles[number] = title
        elif isinstance(chapter, str) and chapter.strip():
            titles[idx] = chapter.strip()
    return titles


class PlanningMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _planned_chapter_titles(self) -> dict[int, str]:
        """Chapter number -> title of the plan's `planned_chapters` (the only chapters the harness knows)."""
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        chapters = blueprint.get("planned_chapters") if isinstance(blueprint, dict) else None
        return _custom_chapter_titles(chapters if isinstance(chapters, list) else None)

    def _plan_phase(
        self,
        user_prompt: str,
        missing_agent_specialization: str | None,
        interactive_gates: bool | None,
        gate_approval_callback: Callable[[str, dict[str, Any]], bool] | None,
        template_name: str | None,
        thesis_type: str | None,
        language: str | None = None,
    ) -> dict[str, Any]:
        """Layer 1: reconnaissance, task decomposition, blueprint and promotor gates 1-2.

        Returns {"tasks": [...]} for execution, or {"stop": payload} when a promotor gate pauses the run."""
        # 1. Planning (Layer 1): Domain Reconnaissance + TOC Synthesis + Task Decomposition. The plan creates the
        # hypergraph; before it there is none to scope (the old matrix gave the planner an empty seed and 'v1').
        print("\n[WARSTWA 1: PLANOWANIE]", flush=True)

        tpl_detection = detect_template_from_prompt(
            user_prompt,
            thesis_type=thesis_type,
            requested_template=template_name,
        )
        detected_thesis_type = str(tpl_detection.get("thesis_type") or "inzynierska")
        detected_template = str(tpl_detection.get("template_name") or "thesis_plodz")
        template_is_certain = bool(tpl_detection.get("is_certain", False))

        # Only what was detected about the request; domain, metrics, baselines and chapters are the plan's (§XIII F3).
        domain_summary = {
            "detected_thesis_type": detected_thesis_type,
            "detected_template_name": detected_template,
            "template_is_certain": template_is_certain,
        }
        write_json_state(self.blueprint_path, {
            "thesis_type": detected_thesis_type,
            "template_name": detected_template,
            "template_certain": template_is_certain,
            "thesis_title": user_prompt,
            "language": resolve_language(language, detected_thesis_type),
        })
        # What the experiment and so a direction of the work must fit.
        bounds = {"available_packages": sorted(available_package_imports().values()), "experiment_time_limit_s": EXPERIMENT_TIMEOUT_S, "smoke_time_limit_s": SMOKE_TIMEOUT_S, **results_view(self.workspace_dir)}

        # Stage 0 (§LIX.2 pt 2): the papers for the topic, the state of the art and the direction of the work. A run
        # without a thesis cites nothing and needs none of it.
        source, found_papers = scout_literature(user_prompt) if self.include_docs else ("", [])
        # The author's files are read before the literature: the discoverer chooses the metric knowing what they let
        # the work measure (2026-12-21).
        self._record_author_code()
        cards = existing_code_cards(_existing_code(self.workspace_dir))
        author_code = self._audit_author_code(cards)
        author_items = self._audit_author_files()
        author_project = author_files_view(author_code)  # what the packages of their code do (22.12)
        literature = self._literature_stage(user_prompt, found_papers, bounds, measures_view({**author_code, **author_items}), author_project)
        papers = literature["papers"]

        plan_payload: dict[str, Any] = {
            "user_prompt": user_prompt,
            "agent_registry": read_json_state(self.registry_path),
            "include_docs": self.include_docs,
            "missing_agent_specialization": missing_agent_specialization,
            "domain_context": domain_summary,
            "detected_template": tpl_detection,
            "language": resolve_language(language, detected_thesis_type),  # of the thesis: its title and chapter titles
            # What the planner cannot see otherwise (2026-11-20: 04 planned on torch, 03 never saw its baseline).
            **bounds,
            "existing_files": cards,
            **({"author_project": author_project} if author_project else {}),
            **({"author_files": view} if (view := author_files_view(author_items)) else {}),  # what their other files are (§LXXVI)
            **({"data_samples": samples} if (samples := self._data_samples()) else {}),  # what is in them, record by record (§LXXIX)
            **({"author_thesis": outline_of(thesis)} if (thesis := self._author_thesis()) else {}),  # the thesis they brought, to continue (§LXXVIII)
            # The papers on the topic: the baseline is a method of one of them, reproduced on our data (§XLI.5 A2);
            # what the researchers made of them, and the direction the work takes (§LIX).
            **({"literature": planner_view(papers)} if papers else {}),
            **{k: literature[v] for k, v in (("state_of_the_art", "state_of_the_art"), ("research_direction", "direction")) if literature.get(v)},
        }
        # Planning in stages (§XVI): outline, then each module's interface, then the tasks, then the whole plan under
        # the main critic. A finding reopens only the part it is about; an unexecutable plan stops the run.
        plan_out, interfaces, spec_violations = self._staged_plan(plan_payload)
        if spec_violations:
            return self._plan_rejected(spec_violations, plan_out.get("tasks") or [])
        write_json_state(self.plan_outline_path, plan_out.get("outline") or {})  # the design in force, for a redesign (§XXVIII.8)

        planned_thesis_type = str(
            (detected_thesis_type if template_is_certain else None)
            or plan_out.get("thesis_type")
            or detected_thesis_type
        )
        self.planned_thesis_type = planned_thesis_type
        planned_template = resolve_template_name(
            thesis_type=planned_thesis_type,
            requested_template=(
                (detected_template if template_is_certain else None)
                or plan_out.get("template_name")
            ),
        )
        self.planned_template = planned_template
        if not template_is_certain and not plan_out.get("template_name"):
            tpl_question = str(tpl_detection.get("question") or "Którego szablonu użyć: 'thesis_plodz' czy 'paper_ieee'?")
            self.logger.log_step(
                "TEMPLATE_UNCERTAIN_HITL",
                f"Brak jednoznacznego określenia szablonu w zapytaniu -> zapytanie użytkownika: {tpl_question}",
                {"detected_template": tpl_detection},
            )
            if gate_approval_callback is None and self.gate_approval_callback is None:
                planned_template, planned_thesis_type = prompt_user_for_template(
                    default_template=planned_template,
                    default_thesis_type=planned_thesis_type,
                )

        blueprint_raw = dict(plan_out.get("academic_blueprint") or {})
        blueprint_raw["interfaces"] = interfaces
        # The verified bibliography and the cards go to disk, not into every prompt; the blueprint keeps only the keys.
        author_bib = self.workspace_dir / AUTHOR_BIB_FILE  # the entries of the author's own thesis keep their keys (§LXXVIII)
        own_entries = author_bib.read_text(encoding="utf-8", errors="replace").strip() if author_bib.is_file() else ""
        if papers or own_entries:
            self.workspace_dir.mkdir(parents=True, exist_ok=True)
            (self.workspace_dir / "references.bib").write_text((bibliography(papers).strip() + "\n\n" + own_entries).strip() + "\n", encoding="utf-8")
            (self.workspace_dir / LITERATURE_FILE).write_text(json.dumps(papers, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"  [LITERATURA] {source}: {len(papers)} zweryfikowanych pozycji zapisanych w references.bib.", flush=True)
        if literature.get("state_of_the_art"):  # what the literature chapter is written from (`writer_context.papers_view`)
            review = {k: literature[k] for k in ("state_of_the_art", "directions", "direction", "disagreements")}
            (self.workspace_dir / REVIEW_FILE).write_text(json.dumps(review, ensure_ascii=False, indent=1), encoding="utf-8")
        blueprint_raw["literature_recon"] = {"citation_source": source, "available_citation_keys": [*(str(p["key"]) for p in papers), *re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", own_entries)]}
        if literature.get("direction"):
            blueprint_raw["research_direction"] = literature["direction"]
        blueprint_raw["thesis_type"] = planned_thesis_type
        blueprint_raw["language"] = resolve_language(language, planned_thesis_type)
        blueprint_raw["template_name"] = planned_template
        blueprint_raw["template_certain"] = bool(template_is_certain or plan_out.get("template_name"))
        # The plan declares how the experiment is run (P14); a value that is not `path.py[:function]` is dropped
        # (plan validation already required a planned entrypoint; nothing is guessed by file name, §XIII F5).
        declared_entry = str(blueprint_raw.get("entrypoint") or plan_out.get("entrypoint") or "").strip()
        if declared_entry and _looks_like_workspace_path(declared_entry.partition(":")[0]):
            blueprint_raw["entrypoint"] = declared_entry
        else:
            blueprint_raw.pop("entrypoint", None)
        declared_plots = str(blueprint_raw.get("plots") or plan_out.get("plots") or "").strip()
        if declared_plots:
            blueprint_raw["plots"] = declared_plots

        # Dynamiczne rozdziały zaplanowane przez task_planner
        toc_candidate = blueprint_raw.get("table_of_contents") or plan_out.get("table_of_contents")
        if isinstance(toc_candidate, dict):
            toc_chapters_candidate = toc_candidate.get("chapters", [])
        elif isinstance(toc_candidate, list):
            toc_chapters_candidate = toc_candidate
        else:
            toc_chapters_candidate = None

        # No fallback table of contents: a plan without chapters does not pass validation (§XIII F4).
        planned_chapters = (
            blueprint_raw.get("planned_chapters")
            or plan_out.get("planned_chapters")
            or toc_chapters_candidate
            or []
        )

        toc_structure = {"chapters": planned_chapters} if isinstance(planned_chapters, list) else planned_chapters
        blueprint_raw["table_of_contents"] = toc_structure
        blueprint_raw["planned_chapters"] = planned_chapters
        if warned := {m: w for m, w in self.__dict__.get("_critic_warnings", {}).items() if w}:
            blueprint_raw["critic_warnings"] = warned
        plan_out["academic_blueprint"] = blueprint_raw
        write_json_state(self.blueprint_path, blueprint_raw)

        toc_structure = blueprint_raw.get("table_of_contents", {})
        toc_chapters = toc_structure.get("chapters", []) if isinstance(toc_structure, dict) else toc_structure
        self.logger.log_step(
            "PLANNING_RECON_TOC",
            f"Rekonesans literatury ({len(papers)} pozycji) i spis tresci planu ({len(toc_chapters)} rozdzialow, typ={planned_thesis_type})",
            {
                "thesis_type": planned_thesis_type,
                "citations": len(papers),
                "chapters_count": len(toc_chapters),
            },
        )
        print(
            f"  [WARSTWA 1: REKONESANS LITERATURY I SPIS TRESCI] Typ: {planned_thesis_type} | "
            f"Rozdzialy w planie: {len(toc_chapters)} | Metryki planu: {', '.join(blueprint_raw.get('metrics') or [])}",
            flush=True,
        )

        raw_tasks: list[dict[str, Any]] = plan_out.get("tasks", [])
        created_specialist_id: str | None = None
        missing_spec_to_create = plan_out.get("missing_agent_specialization") or missing_agent_specialization
        if missing_spec_to_create and self.enable_layer4:
            missing_spec = str(missing_spec_to_create)
            print(
                f"  [WARSTWA 1 -> WARSTWA 4: KREACJA AGENTA] Brak specjalizacji '{missing_spec}' -> tworzenie nowego agenta...",
                flush=True,
            )
            evo_create = self._run_evolution_step(
                {"missing_specialization": missing_spec},
                tasks_in_memory=raw_tasks,
            )
            created_specialist_id = evo_create.get("details", {}).get("agent_id")
            if created_specialist_id:
                for t in raw_tasks:
                    if isinstance(t, dict) and t.get("assigned_agent") in (missing_spec, "missing", None):
                        t["assigned_agent"] = created_specialist_id

        if not self.include_docs:
            tasks = [
                t
                for t in raw_tasks
                if isinstance(t, dict)
                and not str(t.get("target_node", "")).partition("#")[0].endswith((".md", ".tex"))
                and t.get("assigned_agent") != "seed_writer"
            ]
        else:
            tasks = [t for t in raw_tasks if isinstance(t, dict)]

        write_json_state(self.task_queue_path, tasks)
        self.hypergraph = self._build_project_hypergraph(interfaces, blueprint_raw, tasks)

        # Gate 1 Promotor Checkpoint (Scope & Thesis Statement Approval)
        if not self._check_hitl_gate(
            gate_name="GATE_1_OUTLINE_APPROVAL",
            context_payload={"tasks_count": len(tasks), "academic_blueprint": plan_out.get("academic_blueprint")},
            interactive_gates=interactive_gates,
            gate_approval_callback=gate_approval_callback,
        ):
            return {"stop": {
                "status": "HITL_PAUSED",
                "gate": "GATE_1_OUTLINE_APPROVAL",
                "hitl": read_json_state(self.hitl_flag_path),
                "tasks": tasks,
                "replan_count": 0,
            }}

        # The critics already judged this plan stage by stage (`plan_stages`), before H and the stubs existed.
        # Gate 2 Promotor Checkpoint (Methodology & Architecture Approval)
        if not self._check_hitl_gate(
            gate_name="GATE_2_METHODOLOGY_APPROVAL",
            context_payload={"interfaces": sorted(interfaces), "entrypoint": blueprint_raw.get("entrypoint")},
            interactive_gates=interactive_gates,
            gate_approval_callback=gate_approval_callback,
        ):
            return {"stop": {
                "status": "HITL_PAUSED",
                "gate": "GATE_2_METHODOLOGY_APPROVAL",
                "hitl": read_json_state(self.hitl_flag_path),
                "tasks": tasks,
                "replan_count": 0,
            }}
        return {"tasks": tasks}


