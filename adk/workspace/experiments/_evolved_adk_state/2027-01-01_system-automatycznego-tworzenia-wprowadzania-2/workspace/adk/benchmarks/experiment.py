"""An experiment: a thesis topic the author pasted in the viewer, and the author in the loop.

The viewer writes `adk/workspace/experiments/<name>/experiment.json` and starts `main.py --experiment <name>`; the run
goes through the benchmark runner like any task, with results in the same folder. With `--ask-human` (an experiment or
a benchmark task) the author is asked (`adk.core.human.ask_human`): by the interviewer before planning, round after
round until it understands what the author wants, and at the promotor gates during the run (`run/gates.py`)."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from adk.benchmarks.intake import REPORT_FILE, audit, author_material, large_data_files, workspace_files
from adk.benchmarks.parameters import DEFAULT_THESIS_TYPE
from adk.benchmarks.tasks import BenchmarkTaskSpec
from adk.core.human import ask_human
from adk.core.language import LANGUAGES
from adk.core.llm import call_agent
from adk.core.models import read_json_state
from adk.core.workspace_files import MARKS, MARKS_FILE, RESULTS, mark_of, read_json_or
from adk.orchestration.agent_texts import author_decisions
from adk.tools.building.template_manager import parse_template_flag

EXPERIMENTS_DIR = Path(__file__).resolve().parent.parent / 'workspace' / 'experiments'
DEFINITION_FILE = 'experiment.json'
INPUT_DIR = 'input'
MAX_QUESTIONS: int = 3
MAX_OPTIONS: int = 4
MAX_ROUNDS: int = 8
_MIN_QUESTION_OPTIONS: int = 2
_BENCHMARK_SUMMARY = Path('adk') / 'workspace' / 'benchmarks' / 'benchmark_summary.json'
_ABLATION_SUMMARY = Path('adk') / 'workspace' / 'ablation' / 'benchmark_summary.json'
_METRIC_SOURCE_MAP: dict[str, str] = {'total_tokens': str(_BENCHMARK_SUMMARY), 'prompt_tokens': str(_BENCHMARK_SUMMARY), 'completion_tokens': str(_BENCHMARK_SUMMARY), 'total_llm_calls': str(_BENCHMARK_SUMMARY), 'total_elapsed_ms': str(_BENCHMARK_SUMMARY), 'wall_clock_time': str(_BENCHMARK_SUMMARY), 'median_total_tokens': str(_BENCHMARK_SUMMARY), 'pass_rate': str(_BENCHMARK_SUMMARY), 'success_rate': str(_BENCHMARK_SUMMARY), 'task_count': str(_BENCHMARK_SUMMARY), 'repair_count': str(_BENCHMARK_SUMMARY), 'avg_repair_count': str(_BENCHMARK_SUMMARY), 'ablation_total_tokens': str(_ABLATION_SUMMARY), 'ablation_prompt_tokens': str(_ABLATION_SUMMARY), 'ablation_completion_tokens': str(_ABLATION_SUMMARY), 'ablation_total_elapsed_ms': str(_ABLATION_SUMMARY), 'ablation_pass_rate': str(_ABLATION_SUMMARY)}

def experiment_spec(name: str, root: Path=EXPERIMENTS_DIR) -> BenchmarkTaskSpec:
    """The task of an experiment, from its `experiment.json` (`title`, `topic`, `document`, `input`). `input` names
    the folder with the author's own project (§LXIV): its code and data start the workspace (brownfield), its notes
    and audit join the topic."""
    definition = read_json_state(root / name / DEFINITION_FILE)
    template, thesis_type = parse_template_flag(str(definition.get('document') or DEFAULT_THESIS_TYPE))
    title = str(definition.get('title') or name)
    prompt = f"{title}\n\n{definition.get('topic') or ''}".strip()
    files: dict[str, str] = {}
    copies: dict[str, str] = {}
    project = root / name / str(definition['input']) if definition.get('input') else None
    if project is not None and (not project.is_dir()):
        print(f'[UWAGA] Brak projektu autora w {project}: przebieg nie zobaczy jego danych ani kodu.', flush=True)
    if project is not None and project.is_dir():
        excluded = [str(e) for e in definition.get('exclude') or [] if isinstance(e, str)]
        thesis = definition['author_thesis'] if isinstance(definition.get('author_thesis'), str) else None
        marks = {str(f).rstrip('/'): str(m) for f, m in (definition.get('marks') or {}).items() if m in MARKS}
        report = (None if excluded or thesis or marks else read_json_or(project.parent / REPORT_FILE, None)) or audit(project, excluded, thesis, marks)
        files = workspace_files(project, excluded, thesis, marks)
        copies = large_data_files(project, excluded, marks)
        if files and marks:
            measured = sorted((rel for rel in report['files']['data'] if mark_of(rel, marks) == RESULTS))
            files[MARKS_FILE] = json.dumps({'folders': marks, 'results': measured}, ensure_ascii=False, indent=1)
        prompt += author_material(project, report)
    return BenchmarkTaskSpec(task_id=name, slug=name, title_pl=title, title_en=title, domain='Eksperyment', prompt=prompt, thesis_type=thesis_type or DEFAULT_THESIS_TYPE, template_name=template, initial_workspace_files=files, initial_workspace_copies=copies, language=str(definition.get('language')) if definition.get('language') in LANGUAGES else '')

def delegate_to_scripts(name: str, root: Path=EXPERIMENTS_DIR) -> dict[str, Any]:
    """Build the experiment spec and map every declared metric to the script or
    benchmark_summary.json path that can compute it directly.

    Returns a dict with keys ``spec`` (BenchmarkTaskSpec), ``metrics`` (dict[str, str]
    mapping metric name to its source path), and ``summary_paths`` (list of known
    benchmark_summary.json paths that exist).
    """
    spec = experiment_spec(name, root)
    metrics: dict[str, str] = {}
    for metric_name, source in _METRIC_SOURCE_MAP.items():
        metrics[metric_name] = source
    summary_paths = [str(_BENCHMARK_SUMMARY), str(_ABLATION_SUMMARY)]
    existing = [p for p in summary_paths if Path(p).is_file()]
    result: dict[str, Any] = {'spec': spec, 'metrics': metrics, 'summary_paths': existing}
    print(f"[delegate_to_scripts] Experiment '{name}' loaded.", flush=True)
    print(f'  Title: {spec.title_pl}', flush=True)
    print(f'  Available metric sources:', flush=True)
    for metric_name, source in metrics.items():
        exists = '✓' if Path(source).is_file() else '✗'
        print(f'    {metric_name} -> {source} [{exists}]', flush=True)
    return result

def _questions(answer: dict[str, Any]) -> list[tuple[str, list[str], str, bool]]:
    """The interviewer's questions the harness can ask: a text, MIN_QUESTION_OPTIONS..MAX_OPTIONS distinct options
    (yes/no is two), why it is asked (shown to the author) and whether several options may be ticked; at most
    MAX_QUESTIONS. The author may always answer in their own words."""
    found = []
    for item in answer.get('questions') or []:
        if not isinstance(item, dict):
            continue
        question = str(item.get('question') or '').strip()
        options = list(dict.fromkeys((str(o).strip() for o in item.get('options') or [] if str(o).strip())))[:MAX_OPTIONS]
        if question and len(options) >= _MIN_QUESTION_OPTIONS:
            found.append((question, options, str(item.get('why') or '').strip(), item.get('multiple') is True))
    return found[:MAX_QUESTIONS]

def interview(spec: BenchmarkTaskSpec, adk_root: Path, provider: str | None=None) -> str:
    """The topic the planner reads: the prompt, plus everything the author answered. The interviewer sees the whole
    conversation each round and asks again until it says it understands (or asks nothing)."""
    conversation: list[dict[str, str]] = []
    for _ in range(MAX_ROUNDS):
        payload = {'title': spec.title_pl, 'topic': spec.prompt, 'document_type': spec.thesis_type, 'max_questions': MAX_QUESTIONS, 'conversation': conversation}
        output = call_agent(adk_root / 'agents' / 'planning' / 'topic_interviewer.md', payload, 'LRM', provider).get('output') or {}
        questions = _questions(output if isinstance(output, dict) else {})
        if not questions or output.get('understood') is True:
            break
        for question, options, why, multiple in questions:
            details = f'**Dlaczego pytam:** {why}' if why else ''
            choice = ask_human(adk_root / 'state', question, options, asked_by='topic_interviewer', free_text=True, details=details, multiple=multiple)
            conversation.append({'question': question, 'answer': choice})
    answers = [(c['question'], c['answer']) for c in conversation]
    return spec.prompt + author_decisions(answers) if answers else spec.prompt
