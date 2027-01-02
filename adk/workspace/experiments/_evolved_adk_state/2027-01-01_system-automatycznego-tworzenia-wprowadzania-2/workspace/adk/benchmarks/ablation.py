"""The ablation study: a benchmark task run with a part of the harness switched off (`main.py --ablation`).

Two factors, four variants: the choices made from the hypergraph (`h`) and the self-evolution of the agents (`evo`,
layer 4). Agents, prompts, critics, repairs and literature are the same in all of them. A run is kept under a name of its
own, `<task>__<variant>_r<n>` with the next free `n`, so no run overwrites another and the name says what ran.

Without `h` the harness does not choose from H:
- context: a coder and a tester get the interface of every module (not of those theirs uses), a writer the material of
  every chapter role (not of their own chapter's);
- order: tasks run as the plan lists them, nothing waits for what it depends on;
- verification: every finished file and every test is checked after every code task, not those the change reaches.
H still records states; the plan's contracts, the blame read from a traceback and the return of chapters whose cited
values changed still work, so the measured difference is of these three choices, not of the whole structure."""
from __future__ import annotations
import hashlib
import re
from dataclasses import replace
from pathlib import Path
from typing import Any
from adk.benchmarks.tasks import BenchmarkTaskSpec
from adk.core.models import read_json_state
from adk.core.workspace_files import is_test_file
from adk.hypergraph import Hypergraph
from adk.hypergraph.oracles import is_stub
from adk.orchestration.building.context import _spec_view
from adk.orchestration.building.interface_view import interface_for_test
from adk.orchestration.building.plan_facts import planned_interfaces
from adk.orchestration.building.writer_context import writer_material
from adk.orchestrator import NeuroSymbolicOrchestrator
ABLATIONS: dict[str, tuple[bool, bool]] = {'none': (False, False), 'h': (True, False), 'evo': (False, True), 'h-evo': (True, True)}
_CODE = ('agents', 'benchmarks', 'core', 'hypergraph', 'orchestration', 'tools')

def ablation_spec(spec: BenchmarkTaskSpec, variant: str, *folders: Path) -> BenchmarkTaskSpec:
    """`spec` under the name of its next run of `variant`; `folders` hold the earlier ones (results, sandboxes)."""
    name = f'{spec.slug}__{variant}_r'
    found = [re.fullmatch(re.escape(name) + '(\\d+)', p.name) for folder in folders if folder.is_dir() for p in folder.iterdir()]
    label = f'{name}{max((int(m.group(1)) for m in found if m), default=0) + 1}'
    return replace(spec, task_id=label, slug=label)

def base_task(task_id: str) -> str:
    """The suite task of a run's name."""
    return task_id.partition('__')[0]

def code_version() -> str:
    """A short hash of the harness's code and prompts: the runs of one study need the same. Not the commit: saving the
    results on the VM makes a new one between two runs. Line endings aside, it is the same on Windows and Linux."""
    root = Path(__file__).resolve().parents[1]
    digest = hashlib.sha256()
    for path in sorted((p for folder in _CODE for p in (root / folder).rglob('*') if p.suffix in ('.py', '.md'))) + [root / 'orchestrator.py']:
        digest.update(path.relative_to(root).as_posix().encode() + path.read_bytes().replace(b'\r\n', b'\n'))
    return digest.hexdigest()[:12]

class WithoutHypergraph(NeuroSymbolicOrchestrator):

    def _waits_for(self, _h: Hypergraph, _vertex: str) -> list[str]:
        return []

    def _verification_scope(self, node_path: str, written: set[str], h: Hypergraph | None) -> dict[str, list[str]]:
        """Every planned Python file that has been written (a stub is not written yet), and what the task wrote."""
        planned = {f for v in h.vertices for f in h.files_of(v)} if h is not None else set()
        done = {node_path, *written}
        for rel in planned:
            path = self.workspace_dir / rel
            if rel.endswith('.py') and path.is_file() and (not is_stub(path.read_text(encoding='utf-8', errors='replace'))):
                done.add(rel)
        python = sorted((p for p in done if p.endswith('.py')))
        return {'files': [p for p in python if not is_test_file(p)], 'tests': [p for p in python if is_test_file(p)]}

    def _context_for(self, vertex: str | None, node_path: str) -> dict[str, Any]:
        context = super()._context_for(vertex, node_path)
        h = self._project_h()
        if h is None or not context:
            return context
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        if node_path.endswith('.py'):
            interfaces = planned_interfaces(h, blueprint)
            modules = sorted((e.id.removeprefix('I:') for e in h.edges.values() if e.type == 'I'))
            context['specification'] = {m: {**_spec_view(h, m), **self._with_interface(interface_for_test(interfaces, m))} for m in modules}
            if 'tested_by' in context:
                context['tested_by'] = sorted((v for v, x in h.vertices.items() if x.kind == 'test'))
        elif 'chapter' in context:
            outputs = sorted({m for e in h.edges.values() if e.type == 'R' for m, role in e.members.items() if role == 'O'})
            merged_material: dict[str, Any] = {}
            for role in sorted({str(e.spec.get('role') or '') for e in h.edges.values() if e.type == 'N'} - {''}):
                material = writer_material(self.workspace_dir, h, blueprint, role, outputs, context['may_cite']['available_figures'])
                merged_material.update(material)
            merged_material.update(context)
            context = merged_material
        return context

def export_ablation_data(summary_path: str, output_path: str) -> None:
    """Read ablation benchmark_summary.json, group tasks by variant and agent-count tier, write aggregated JSON."""
    import json
    import statistics
    from typing import Any
    from adk.benchmarks.parameters import SINGLE_AGENT_THRESHOLD
    summary_data = read_json_state(summary_path)
    tasks = summary_data.get('tasks', [])
    groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for task in tasks:
        task_id = task.get('task_id', '')
        parts = task_id.partition('__')
        variant = parts[2].rsplit('_r', 1)[0] if parts[2] else 'unknown'
        agent_count = task.get('agent_count') or task.get('num_agents') or task.get('agents_used')
        if agent_count is not None:
            tier = 'single_agent' if int(agent_count) <= SINGLE_AGENT_THRESHOLD else 'multi_agent'
        else:
            tier = 'all'
        groups.setdefault((variant, tier), []).append(task)
    groups_out: list[dict[str, Any]] = []
    for (variant, tier), group_tasks in sorted(groups.items()):
        tokens_list = [t.get('total_tokens', 0) for t in group_tasks]
        calls_list = [t.get('agent_call_count', t.get('total_llm_calls', 0)) for t in group_tasks]
        clock_list = [t.get('elapsed_seconds', t.get('clock_minutes', 0) * 60.0) for t in group_tasks]
        groups_out.append({'variant': variant, 'agent_tier': tier, 'tasks': [t.get('task_id', '') for t in group_tasks], 'total_tokens_sum': sum(tokens_list), 'agent_call_count_sum': sum(calls_list), 'clock_minutes_sum': sum(clock_list) / 60.0, 'median_tokens': statistics.median(tokens_list) if tokens_list else 0.0, 'median_clock_minutes': statistics.median(clock_list) / 60.0 if clock_list else 0.0})
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(groups_out, indent=2, ensure_ascii=False), encoding='utf-8')
