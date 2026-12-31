"""Evolution after the planning critics (§XVIII): a blocking finding is a failure of the agent that wrote the part.

The critics (`outline_critic_guard`, `module_critic_guard`, `plan_critic_guard`) are the best source of what the
planners do wrong, but their findings used to be spent on one correction and forgotten. Each blocker is now logged as
a failure of its author (`plan_outline` / `plan_module`) in the ledger's `category_log` (the data the consolidation
uses to drop a rule that did not make its failures rarer). When the same author has been blocked in at least two
different places since its last rule, the Evolution Architect is called for it and its rule is written into the
author's prompt, which every later planning call reads: the next module already benefits, and the planner keeps
learning as long as the critics keep finding new patterns."""

from __future__ import annotations

from typing import Any

from adk.orchestration.common import _RunState, _fit_items

CRITIC_CATEGORY = "critic"
AUTHOR_CATEGORY = "author"  # a finding of the author's review (pause, comments, changes)
CRITIC_PATTERN_MIN = 2  # different places (modules / outline rounds) blocked for one author


class PlanEvolutionMixin:
    """Part of NeuroSymbolicOrchestrator; relies on `_critic_log` and `_critic_cursor` set in its __init__."""

    def _learn_from_critic(self, agent: str, target: str, findings: list[str]) -> None:
        """Log blocking `findings` against `agent` (about `target`); on a pattern, evolve that agent."""
        if not findings:
            return
        self._log_against(agent, target, findings, CRITIC_CATEGORY)
        self._evolve_on_new_places(agent, CRITIC_CATEGORY, {"source": "planning_critic"})

    def _learn_from_author(self, state: _RunState, findings: list[dict[str, Any]]) -> None:
        """The author's review (§LXIX.4): each finding is a failure of the agent that wrote its place (`last_writer` of
        the section, the chapter or the module). 13.12: the author's comments fixed one passage each and taught nobody,
        so the next chapter repeated them. A pattern (two places of one agent) calls the architect, who may give a rule,
        split the agent or create one; one comment alone writes nothing."""
        places: dict[str, dict[str, list[str]]] = {}  # agent -> vertex -> what the author asked there
        for f in findings:
            for vertex, agent in self._writers_of(f):
                places.setdefault(agent, {}).setdefault(vertex, []).append(_author_example(f))
        for agent, asked in places.items():
            for vertex, examples in asked.items():
                self._log_against(agent, vertex, examples, AUTHOR_CATEGORY)
            extra = {
                "source": "author_review",
                "roles": {v: role for v in asked if (role := self._place_role(v))},
                "role_record": self._role_record(state, agent),
            }
            self._evolve_on_new_places(agent, AUTHOR_CATEGORY, extra)

    def _writers_of(self, finding: dict[str, Any]) -> list[tuple[str, str]]:
        """(place, the agent that last wrote it) for an author's finding: each section it names; else its chapter or
        module as one place, written by its own writer or, for a chapter, the writer of most of its sections (a note on
        the whole chapter is one request, not one per section)."""
        h = self._project_h()
        vertex = self._task_vertex({"target_node": str(finding.get("where") or "")}) if h is not None else None
        if h is None or vertex is None or vertex not in h.vertices:
            return []
        writer = lambda v: str((h.vertices[v].last_writer or {}).get("agent") or "")  # noqa: E731
        sections = h.sections_of(vertex) if h.vertices[vertex].kind == "chapter" else []
        named = [sections[int(k) - 1] for k in finding.get("sections") or [] if str(k).isdigit() and 0 < int(k) <= len(sections)]
        if named:
            return [(v, agent) for v in named if (agent := writer(v))]
        agents = [a for a in [writer(vertex)] + [writer(v) for v in sections] if a]
        return [(vertex, max(set(agents), key=agents.count))] if agents else []

    def _place_role(self, place: str) -> str | None:
        """The role of a place for the architect: a section takes its chapter's (`introduction`, `method`, ...)."""
        h = self._project_h()
        if h is not None and place in h.vertices and h.vertices[place].kind == "section":
            place = next((c for c in h.vertices if h.vertices[c].kind == "chapter" and place in h.sections_of(c)), place)
        return self._task_role({"vertex": place})

    def _log_against(self, agent: str, target: str, findings: list[str], category: str) -> None:
        self._critic_log.append({"agent": agent, "target": target, "findings": findings})
        self._log_failure_category(len(self._critic_log), agent, category, target)

    def _evolve_on_new_places(self, agent: str, category: str, extra: dict[str, Any]) -> None:
        """Evolve `agent` when its log since its last evolution spans `CRITIC_PATTERN_MIN` places."""
        # Only evidence newer than the agent's last evolution counts: a pattern is again two new places, so the
        # agent keeps learning through the run, but one blocked place never writes a rule.
        fresh = [e for e in self._critic_log[self._critic_cursor.get(agent, 0):] if e["agent"] == agent]
        targets = sorted({e["target"] for e in fresh})
        if not self.enable_layer4 or len(targets) < CRITIC_PATTERN_MIN:
            return
        self._critic_cursor[agent] = len(self._critic_log)
        who = "UWAGI AUTORA" if category == AUTHOR_CATEGORY else "KRYTYK PLANU"
        print(f"  [WARSTWA 4: {who} -> EWOLUCJA] {agent}: uwagi w {len(targets)} nowych miejscach, uruchamiam Architekta...", flush=True)
        examples = _fit_items(list(dict.fromkeys(f for e in fresh for f in e["findings"]))[:3])
        pattern = {"category": category, "occurrences": len(targets), "tasks": targets, "examples": examples}
        if roles := extra.pop("roles", None):
            pattern["roles"] = roles
        if (record := extra.pop("role_record", None)) is not None:
            pattern["role_record"] = record
        self._run_evolution_step({
            "pattern": pattern,
            "failed_agent": agent,
            "agent_failure_count": sum(1 for e in self._critic_log if e["agent"] == agent),
            "cycle_index": len(self._critic_log),
            **extra,
        })


def _author_example(finding: dict[str, Any]) -> str:
    """What the author asked at one place, for the architect: their words, or their own text in place of the writer's."""
    changes = finding.get("author_changes") or []
    if changes:
        return "; ".join(f"autor zamienił „{c.get('passage', '')}” na „{c.get('replacement', '')}”" for c in changes[:3])
    return str(finding.get("problem") or "")
