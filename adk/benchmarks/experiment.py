"""An experiment: a thesis topic the author pasted in the viewer, and the author in the loop.

The viewer writes `adk/workspace/experiments/<name>/experiment.json` and starts `main.py --experiment <name>`; the run
goes through the benchmark runner like any task, with results in the same folder. With `--ask-human` (an experiment or
a benchmark task) two places ask the author (`adk.core.human.ask_human`): the interviewer before planning, when it
decides a question is worth asking, and the promotor gates."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from adk.benchmarks.tasks import BenchmarkTaskSpec
from adk.core.human import ask_human
from adk.core.llm import call_agent
from adk.core.models import read_json_state
from adk.orchestration.agent_texts import author_decisions
from adk.tools.building.template_manager import parse_template_flag

EXPERIMENTS_DIR = Path(__file__).resolve().parent.parent / "workspace" / "experiments"
DEFINITION_FILE = "experiment.json"
MAX_QUESTIONS = 3
MAX_OPTIONS = 4
GATE_APPROVE = "Zatwierdzam"
GATE_REJECT = "Wstrzymaj przebieg"


def experiment_spec(name: str, root: Path = EXPERIMENTS_DIR) -> BenchmarkTaskSpec:
    """The task of an experiment, from its `experiment.json` (`title`, `topic`, `document`)."""
    definition = read_json_state(root / name / DEFINITION_FILE)
    template, thesis_type = parse_template_flag(str(definition.get("document") or "inzynierska"))
    title = str(definition.get("title") or name)
    return BenchmarkTaskSpec(
        task_id=name,
        slug=name,
        title_pl=title,
        title_en=title,
        domain="Eksperyment",
        prompt=f"{title}\n\n{definition.get('topic') or ''}".strip(),
        thesis_type=thesis_type or "inzynierska",
        template_name=template,
    )


def _questions(answer: dict[str, Any]) -> list[tuple[str, list[str]]]:
    """The interviewer's questions the harness can ask: a text and 2..MAX_OPTIONS distinct options; at most MAX_QUESTIONS."""
    found = []
    for item in answer.get("questions") or []:
        if not isinstance(item, dict):
            continue
        question = str(item.get("question") or "").strip()
        options = list(dict.fromkeys(str(o).strip() for o in item.get("options") or [] if str(o).strip()))[:MAX_OPTIONS]
        if question and len(options) >= 2:
            found.append((question, options))
    return found[:MAX_QUESTIONS]


def interview(spec: BenchmarkTaskSpec, adk_root: Path, provider: str | None = None) -> str:
    """The topic the planner reads: the prompt, plus the author's answers when the interviewer asked anything."""
    payload = {"title": spec.title_pl, "topic": spec.prompt, "document_type": spec.thesis_type, "max_questions": MAX_QUESTIONS}
    answer = call_agent(adk_root / "agents" / "planning" / "topic_interviewer.md", payload, "LRM", provider)
    questions = _questions(answer.get("output") or {})
    answers = [(q, ask_human(adk_root / "state", q, options, asked_by="topic_interviewer")) for q, options in questions]
    return spec.prompt + author_decisions(answers) if answers else spec.prompt


def gate_by_human(adk_root: Path) -> Callable[[str, dict[str, Any]], bool]:
    """A promotor gate (`_check_hitl_gate`) answered by the author instead of the console."""

    def approve(gate: str, context: dict[str, Any]) -> bool:
        question = f"Bramka promotora {gate}: czy zatwierdzasz ten etap? Wstrzymanie kończy przebieg."
        return ask_human(adk_root / "state", question, [GATE_APPROVE, GATE_REJECT], asked_by=gate, context=context) == GATE_APPROVE

    return approve
