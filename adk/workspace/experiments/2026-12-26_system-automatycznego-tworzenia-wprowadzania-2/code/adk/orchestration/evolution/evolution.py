"""Layer 4: evolution decisions, dependency installs, harness-bug reports."""

from __future__ import annotations


import json
import re
from typing import Any

from adk.core.models import read_json_state, write_json_state
from pathlib import Path

from adk.tools.evolution import (
    create_specialized_agent,
    evaluate_and_promote_validator,
    mutate_agent_prompt,
    split_agent,
)
from adk.tools.evolution.agent_mutator import learned_rules_of, rule_rejection_reason
from adk.orchestration import agent_texts as texts
from adk.orchestration.evolution.agent_load import agent_load, read_events
from adk.orchestration.common import (
    _KNOWN_EVOLUTION_ACTIONS,
    _NON_GENERAL_RULE,
)

# Planners that are not in the agent registry but whose prompt may still learn (rules from the planning critics).
_PLANNING_AUTHORS = ("task_planner", "plan_outline", "plan_module")
AGENT_PROMPT_CHARS = 12000
MAX_SPLIT_CHILDREN = 5  # one agent per chapter role at most (introduction … conclusions)
MAX_AUTHOR_OPTIONS = 4
_PY_PATH = re.compile(r"[\w./\\-]+\.py\b")

# Role words every prompt may use; naming them is not naming a file of this project.
_GENERIC_NAMES = {"__init__", "main", "test", "tests", "config", "core", "utils", "init", "setup"}


def _looks_like_identifier(name: str) -> bool:
    """`q_learner`, `TicTacToeGame`, `game.py`, `UPPER_CONST`, `env2` — not a plain word like `model` or `Agent`."""
    return (
        "_" in name
        or name.endswith(".py")
        or any(ch.isdigit() for ch in name)
        or any(ch.isupper() for ch in name[1:])
    )


class EvolutionMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _forbidden_rule_names(self) -> set[str]:
        """Identifiers of this project (module names, contracted symbols): a learned rule that names one
        describes an incident, not a way of working, and is rejected (§IV.6.3 B1)."""
        names: set[str] = set()
        if self.workspace_dir.exists():
            for p in self.workspace_dir.rglob("*.py"):
                if "__pycache__" not in p.parts:
                    names.update({p.name, p.stem})
        for rel, symbols in self._specification_symbols().items():
            names.add(Path(rel).name)
            for symbol in symbols or {}:
                names.update(symbol.split("."))
        # Only names that look like identifiers. A module called `model.py`, `agent.py` or `game.py` must not
        # ban the ordinary words "model", "agent", "game" from every rule (§VI.9 P3); `q_learner`, `TicTacToeGame`,
        # `tictoc_game.py` stay forbidden.
        return {n for n in names if n.lower() not in _GENERIC_NAMES and _looks_like_identifier(n)}

    def _ask_author_on_pattern(self, decision: dict[str, Any], failed_agent: str) -> dict[str, Any]:
        """The architect's `HITL`: a contradiction no agent can settle goes to the author as a question with options; the
        answer joins the topic every later agent reads (§LIX.2 pt 5). Before, the question went to a file the viewer
        never read, and the run either ended paused with nobody asked or went on as if nothing was asked."""
        question = str(decision.get("question") or "").strip()
        options = list(dict.fromkeys(str(o).strip() for o in decision.get("options") or [] if str(o).strip()))[:MAX_AUTHOR_OPTIONS]
        if not question or len(options) < 2:
            self._record_evolution_event({"type": "HITL_UNUSABLE", "failed_agent": failed_agent, "decision": decision})
            return {"action": "HITL", "decision": "HITL", "answered": False}
        why = str(decision.get("rationale") or "").strip()
        choice = self._ask_author(
            question, options, asked_by="evolution_architect", context={"failed_agent": failed_agent}, free_text=True,
            details=texts.architect_question_details(failed_agent, why),
        )
        if choice is None:
            self._record_evolution_event({"type": "HITL_NO_AUTHOR", "failed_agent": failed_agent, "question": question})
            return {"action": "HITL", "decision": "HITL", "answered": False}
        self._set_user_prompt(self.current_user_prompt + texts.author_decision_during_run(question, choice))
        self._record_evolution_event({"type": "HITL_ANSWERED", "failed_agent": failed_agent, "question": question, "choice": choice})
        return {"action": "HITL", "decision": "HITL", "answered": True, "question": question, "choice": choice}

    def _run_evolution_step(
        self,
        payload: dict[str, Any],
        tasks_in_memory: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Invoke Layer 4 Evolution Architect to create/split/mutate agents, promote validators, or ask the author."""
        # Only the current failure (in `payload`) is sent: past decisions already live in agents' LEARNED RULES;
        # failure_ledger.json stays on disk as an audit log only (re-sending it cost ~20k tokens per call).
        agent_registry = (
            read_json_state(self.registry_path)
            if self.registry_path.exists()
            else {"agents": {}}
        )
        failed_agent = str(payload.get("failed_agent", "seed_coder"))

        enriched_payload: dict[str, Any] = {
            # The planners of a critic's pattern are not in the registry, and the registry is only read to find an agent.
            **({} if payload.get("source") == "planning_critic" else {"agent_registry": agent_registry}),
            "agent_failure_count": int(payload.get("agent_failure_count", 1)),
            # A contradiction only the author can settle is asked (`HITL`) when someone answers: the topic shows what was asked.
            "author_available": self.ask_author is not None,
            **({"user_prompt": self.current_user_prompt} if self.ask_author is not None else {}),
            **payload,
        }
        # The agent it is to give a rule sees its prompt as it is now, with the rules it already learned: without it the
        # architect wrote rules against `plan_module.md`'s own line 22 (§XXXVII.4, §XXXVIII.3).
        listed = (agent_registry.get("agents", {}).get(failed_agent) or {}).get("path")
        agent_path = self.adk_root / str(listed) if listed else next(iter(self.agents_dir.rglob(f"{failed_agent}.md")), None)
        if agent_path is not None and agent_path.is_file():
            prompt = agent_path.read_text(encoding="utf-8", errors="replace")
            enriched_payload["agent_prompt"] = prompt[:AGENT_PROMPT_CHARS]
            # How loaded the agent is (§LXXIII): a rule lengthens every call, a split can shorten them; the facts decide.
            if load := agent_load(read_events(self.logger.events_path), failed_agent, prompt, learned_rules_of(agent_path)):
                enriched_payload["load"] = load

        self.logger.log_step("EVOLUTION", "Uruchomienie Architekta Ewolucji (W4)", enriched_payload)
        arch_md = self.agents_dir / "evolution" / "evolution_architect.md"
        decision_out = self._call_agent(arch_md, enriched_payload, model_tier="LRM", provider=self.provider)["output"]

        def _extract_agent_str(val: Any, default_id: str) -> str:
            if isinstance(val, dict):
                val = val.get("agent_id") or val.get("name") or val.get("agent") or val.get("id") or default_id
            s = str(val or default_id).strip()
            if not s or any(ch in s for ch in ("{", "}", ":", "'", '"', "/", "\\", " ")):
                return default_id
            return s

        # Defensive normalization of LLM keys
        if isinstance(decision_out, dict):
            if "decision" in decision_out and "action" not in decision_out:
                decision_out["action"] = decision_out["decision"]
            if "agent" in decision_out and "agent_id" not in decision_out:
                decision_out["agent_id"] = _extract_agent_str(decision_out["agent"], failed_agent)
            elif "agent_id" in decision_out:
                decision_out["agent_id"] = _extract_agent_str(decision_out["agent_id"], failed_agent)
            if "injected_rule" in decision_out and "rule" not in decision_out:
                decision_out["rule"] = decision_out["injected_rule"]

        action = str(decision_out.get("action") or decision_out.get("decision") or "MUTATE_AGENT")

        if action == "REPORT_HARNESS_BUG":
            details = {
                "file": str(decision_out.get("file") or ""),
                "line": decision_out.get("line"),
                "reason": str(decision_out.get("reason") or "architekt wskazał błąd harnessu"),
                "source": "evolution_architect",
            }
            self._record_evolution_event({"type": "HARNESS_BUG_REPORTED", "details": details})
            return {"action": "REPORT_HARNESS_BUG", "decision": "REPORT_HARNESS_BUG", "details": details}

        if action not in _KNOWN_EVOLUTION_ACTIONS:
            self._record_evolution_event({"type": "UNKNOWN_ACTION", "requested": action, "decision": decision_out})
            return {"action": "UNKNOWN", "decision": "UNKNOWN", "requested": action}

        if action == "HITL":
            return self._ask_author_on_pattern(decision_out, failed_agent)

        if action == "CREATE_AGENT":
            raw_spec = (
                decision_out.get("specialization")
                or enriched_payload.get("missing_specialization")
                or "custom_specialist"
            )
            if isinstance(raw_spec, dict):
                raw_spec = raw_spec.get("specialization") or raw_spec.get("name") or "custom_specialist"
            spec = re.sub(r"[^a-zA-Z0-9_]", "_", str(raw_spec)).strip("_").lower() or "custom_specialist"
            created = create_specialized_agent(
                specialization=spec,
                domain=str(decision_out.get("domain") or decision_out.get("layer") or "building"),
                registry_path=self.registry_path,
                agents_root=self.agents_dir,
                base_agent=_extract_agent_str(decision_out.get("base_agent"), "") or None,
                roles=[str(r) for r in decision_out.get("roles") or [] if str(r).strip()],
            )
            new_agent_id = created["agent_id"]
            target_task_id = enriched_payload.get("target_task_id")
            if tasks_in_memory is not None:
                for t in tasks_in_memory:
                    if isinstance(t, dict) and (
                        t.get("assigned_agent") in (spec, "missing", None)
                        or (target_task_id and t.get("task_id") == target_task_id)
                    ):
                        t["assigned_agent"] = new_agent_id
                write_json_state(self.task_queue_path, tasks_in_memory)
            elif self.task_queue_path.exists():
                q_tasks = read_json_state(self.task_queue_path)
                if isinstance(q_tasks, list):
                    for t in q_tasks:
                        if isinstance(t, dict) and (
                            t.get("assigned_agent") in (spec, "missing", None)
                            or (target_task_id and t.get("task_id") == target_task_id)
                        ):
                            t["assigned_agent"] = new_agent_id
                    write_json_state(self.task_queue_path, q_tasks)

            self._record_evolution_event({"type": "AGENT_CREATED", "details": created})
            return {"action": "CREATE_AGENT", "decision": "CREATE_AGENT", "details": created}

        if action == "SPLIT_AGENT":
            raw_split_target = _extract_agent_str(
                decision_out.get("agent_id") or enriched_payload.get("split_agent_id"),
                failed_agent,
            )
            target_agent = self._resolve_active_agent(raw_split_target, fallback=failed_agent)
            raw_sub_specs = decision_out.get("sub_specializations") or enriched_payload.get(
                "sub_specializations", ("unit_testing", "edge_case_testing")
            )
            # A sub-specialization is a name, or {name, roles}: the task roles its agent takes (§XLI.5).
            split_roles: dict[str, list[str]] = {}
            # What each child reads and which of the parent's sections it does without (§LXXIII): a narrower agent.
            split_inputs: dict[str, list[str]] = {}
            split_drops: dict[str, list[str]] = {}
            if isinstance(raw_sub_specs, (list, tuple)) and len(raw_sub_specs) >= 2:
                clean_subs = []
                for idx_s, s_item in enumerate(raw_sub_specs[:MAX_SPLIT_CHILDREN]):
                    item = s_item if isinstance(s_item, dict) else {}
                    if isinstance(s_item, dict):
                        s_item = s_item.get("name") or s_item.get("specialization") or f"sub_{idx_s + 1}"
                    clean_s = re.sub(r"[^a-zA-Z0-9_]", "_", str(s_item)).strip("_").lower() or f"sub_{idx_s + 1}"
                    clean_subs.append(clean_s)
                    for key, into in (("roles", split_roles), ("inputs", split_inputs), ("drop_sections", split_drops)):
                        if isinstance(item.get(key), list):
                            into[clean_s] = [str(r) for r in item[key] if str(r).strip()]
                sub_specs: tuple[str, ...] | list[str] = clean_subs
            else:
                sub_specs = ("unit_testing", "edge_case_testing")
            split_res = split_agent(
                agent_id=target_agent,
                sub_specializations=sub_specs,
                registry_path=self.registry_path,
                agents_root=self.agents_dir,
                roles=split_roles or None,
                inputs=split_inputs or None,
                drop_sections=split_drops or None,
            )
            self._reassign_tasks_after_split(
                parent_agent=target_agent,
                created_agents=split_res["created_agents"],
                tasks_in_memory=tasks_in_memory,
            )
            self._record_evolution_event({"type": "AGENT_SPLIT", "details": split_res})
            return {"action": "SPLIT_AGENT", "decision": "SPLIT_AGENT", "details": split_res}

        if action == "CREATE_TOOL":
            v_name = str(
                decision_out.get("validator_name")
                or decision_out.get("tool_name")
                or enriched_payload.get("validator_name")
                or enriched_payload.get("tool_name")
                or "custom_validator.py"
            )
            v_code = str(
                decision_out.get("validator_code")
                or decision_out.get("tool_code")
                or enriched_payload.get("validator_code")
                or enriched_payload.get("tool_code")
                or ""
            )
            bad_s = str(
                decision_out.get("bad_sample_input")
                or decision_out.get("bad_sample")
                or enriched_payload.get("bad_sample_input")
                or enriched_payload.get("bad_sample")
                or "BAD"
            )
            good_s = str(
                decision_out.get("good_sample_input")
                or decision_out.get("good_sample")
                or enriched_payload.get("good_sample_input")
                or enriched_payload.get("good_sample")
                or "GOOD"
            )
            promo = evaluate_and_promote_validator(
                validator_name=v_name,
                validator_code=v_code,
                bad_sample_input=bad_s,
                good_sample_input=good_s,
                verification_dir=self.adk_root / "tools" / "verification",
                evolution_history_path=self.evolution_history_path,
            )
            # 03 of 10.12: a rejected validator left no trace (§LXVII.8). A promoted one is already in the history file.
            if promo.get("status") == "PROMOTED":
                self.logger.log_event("VALIDATOR_PROMOTED", details=promo)
            else:
                self._record_evolution_event({"type": "VALIDATOR_REJECTED", "details": promo})
            return {"action": "CREATE_TOOL", "decision": "CREATE_TOOL", "details": promo}

        target_mut_agent = _extract_agent_str(decision_out.get("agent_id"), failed_agent)
        registry = read_json_state(self.registry_path).get("agents", {})
        # The architect may name an agent other than the one that failed (e.g. the planner). Only an unresolvable
        # name falls back to the failed agent, and that override is logged.
        if target_mut_agent in ("unknown", "") or (
            target_mut_agent not in registry and target_mut_agent not in _PLANNING_AUTHORS
        ):
            self.logger.log_step(
                "EVOLUTION_OVERRIDE",
                f"Architekt wskazał '{target_mut_agent}', którego nie ma w rejestrze -> mutacja agenta {failed_agent}.",
            )
        if target_mut_agent not in registry and target_mut_agent not in _PLANNING_AUTHORS:
            target_mut_agent = self._resolve_active_agent(target_mut_agent, fallback=failed_agent)
        elif target_mut_agent in registry and not registry[target_mut_agent].get("active", True):
            for cand_id, cand_meta in registry.items():
                if cand_meta.get("parent_agent") == target_mut_agent and cand_meta.get("active", True):
                    target_mut_agent = cand_id
                    break

        rel_md = registry.get(target_mut_agent, {}).get("path", f"agents/building/{target_mut_agent}.md")
        target_md_path = self.adk_root / rel_md
        if not target_md_path.exists():
            alt_planning = self.adk_root / "agents" / "planning" / f"{target_mut_agent}.md"
            if alt_planning.exists():
                target_md_path = alt_planning
            else:
                fallback_ag = self._resolve_active_agent(failed_agent, fallback="seed_coder")
                fallback_rel = registry.get(fallback_ag, {}).get("path", "agents/building/seed_coder.md")
                target_md_path = self.adk_root / fallback_rel
                if not target_md_path.exists():
                    target_md_path = self.adk_root / "agents" / "building" / "seed_coder.md"

        raw_rule = decision_out.get("rule")
        if isinstance(raw_rule, (dict, list)):
            raw_rule = json.dumps(raw_rule, ensure_ascii=False)
        rule_text = str(raw_rule or "").strip()
        if not rule_text:
            self._record_evolution_event({"type": "MUTATION_SKIPPED_NO_RULE", "agent": target_mut_agent})
            return {"action": "MUTATION_SKIPPED", "decision": "MUTATION_SKIPPED", "reason": "no_rule"}
        if _NON_GENERAL_RULE.search(rule_text):
            self._record_evolution_event(
                {"type": "MUTATION_REJECTED_NOT_GENERAL", "agent": target_mut_agent, "rule": rule_text}
            )
            return {"action": "MUTATION_SKIPPED", "decision": "MUTATION_SKIPPED", "reason": "rule_names_an_incident"}
        # The gate the prompt alone could not hold (2026-11-13: rules about closing quotes, `src.` prefixes and
        # `sys.path`, five near-copies of "write perfect syntax"): project identifiers, symptoms, harness-enforced
        # topics and near-duplicates are refused deterministically.
        rejection = rule_rejection_reason(
            rule_text, self._forbidden_rule_names(), learned_rules_of(Path(target_md_path))
        )
        if rejection:
            self._record_evolution_event(
                {"type": "MUTATION_REJECTED", "agent": target_mut_agent, "rule": rule_text, "reason": rejection}
            )
            return {"action": "MUTATION_SKIPPED", "decision": "MUTATION_SKIPPED", "reason": rejection}

        pattern = payload.get("pattern") if isinstance(payload.get("pattern"), dict) else {}
        mut_res = mutate_agent_prompt(
            agent_md_path=target_md_path,
            new_rule=rule_text,
            failure_context=json.dumps(payload, ensure_ascii=False),
            failure_ledger_path=self.failure_ledger_path,
            provider=self.provider,
            category=str(pattern.get("category") or ""),
            cycle=int(payload.get("cycle_index") or 0),
        )
        self._record_evolution_event({"type": "AGENT_MUTATED", "details": mut_res})
        if mut_res.get("compacted"):
            self._record_evolution_event({"type": "PROMPT_CONSOLIDATED", "details": mut_res["compaction_details"]})
        return {"action": "MUTATE_AGENT", "decision": "MUTATE_AGENT", "details": mut_res}

    def _report_harness_bug(self, signature: str, task_id: str) -> dict[str, Any]:
        """Record a failure that survived prompt evolution as a suspected defect of the harness itself. A wrong result
        that survived it (only failed assertions) is the agent's code or the test's expectation, not the harness
        (01 of 29.11: four `HARNESS_BUG_REPORTED` for a minimax that did not prefer the shorter win): repairs stop
        all the same, and the record says so."""
        lines = [line for line in signature.splitlines() if ":" in line]
        # Only paths: a traceback's head is no file (01 of 6.12 reported `Traceback (most recent call last)` as one).
        files = sorted(set(_PY_PATH.findall(signature)))
        # A text check that survived a writer's rule is not the writer's by definition: in 10.12 it was the check itself
        # ("Theorem 2" taken for `WEIGHT_VALUES = 2`, §LXVII.3), so it is reported like any other suspect of the harness.
        wrong_result = bool(lines) and all(line.rsplit(":", 1)[-1].strip() in ("assert", "AssertionError") for line in lines)
        details = {
            "files_in_error": files,
            "signature": signature,
            "task_id": task_id,
            "reason": (
                "Ten sam zły wynik testu przetrwał zmianę promptu agenta: agent nie znajduje przyczyny (algorytm albo "
                "oczekiwanie testu); to nie błąd harnessu."
                if wrong_result else
                "Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie)."
            ),
            "source": "agent" if wrong_result else "harness",
        }
        self._record_evolution_event({"type": "REPAIR_STUCK" if wrong_result else "HARNESS_BUG_REPORTED", "details": details})
        print(
            f"  [{'NAPRAWA BEZ POSTĘPU' if wrong_result else 'PODEJRZENIE BŁĘDU HARNESSU'}] Zadanie {task_id}: błąd "
            f"{files or signature[:80]} przetrwał ewolucję promptu. Przerywam naprawy tego zadania.",
            flush=True,
        )
        return details
