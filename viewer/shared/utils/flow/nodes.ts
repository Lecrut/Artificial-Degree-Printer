import type { FlowKind, FlowNode } from '#shared/types/flow'

const node = (id: string, kind: FlowKind, col: number, row: number): FlowNode => ({ id, kind, col, row })

/**
 * The blocks of the diagram. A hand-made description of the harness (`orchestrator.run`, `planning/stages`, `building/builder`,
 * `verification/step`, `recovery/repair`, `recovery/replan`): a change of the flow there is a change here (flow.test.ts keeps the agents in step).
 * Columns: 0 is the main line, -1 and -2 the re-plan side, 1 to 4 the repair side.
 */
export const FLOW_NODES: FlowNode[] = [
  node('start', 'start', 0, 0),
  // Only an experiment from the viewer (benchmarks/experiment): the interviewer may ask the author before planning.
  node('topic_interviewer', 'agent', 1, 0),
  node('recon', 'step', 0, 1),
  // Stage 0 of planning (planning/literature): the state of the art, the directions, the author's choice.
  node('background_researcher', 'agent', 0, 2),
  node('discoverer_researcher', 'agent', 0, 3),
  node('s_direction', 'step', 0, 4),
  // Planning, stage by stage (planning/stages): outline, one interface per module, tasks derived by code, the main critic.
  node('plan_outline', 'agent', 0, 5),
  node('outline_critic_guard', 'agent', 0, 6),
  node('d_outline', 'decision', 0, 7),
  node('j_outline', 'jump', 1, 7),
  node('plan_module', 'agent', 0, 8),
  node('module_critic_guard', 'agent', 0, 9),
  node('d_module', 'decision', 0, 10),
  node('j_module', 'jump', 1, 10),
  node('s_tasks', 'step', 0, 11),
  node('plan_critic_guard', 'agent', 0, 12),
  node('d_plan', 'decision', 0, 13),
  node('j_plan', 'jump', 1, 13),
  node('s_gates', 'step', 0, 14),
  // Building: the next ready task goes to the agent of its file, then to the checks; a module whose tests pass to the code auditor.
  node('s_queue', 'step', 0, 15),
  // Between two tasks, when the author asked (run/pause): the thesis as LaTeX, their edits and notes back into the queue.
  node('s_pause', 'step', 1, 15),
  node('author_feedback_triage', 'agent', 2, 15),
  node('j_pause', 'jump', 3, 15),
  node('d_type', 'decision', 0, 16),
  node('seed_coder', 'agent', -1, 17),
  node('seed_tester', 'agent', 0, 17),
  node('seed_writer', 'agent', 1, 17),
  node('s_verify', 'step', 0, 19),
  node('code_auditor', 'agent', 0, 20),
  // Only a revision the author asked for: does the text now do what they wrote (run/author_requests).
  node('author_request_critic', 'agent', 1, 20),
  node('d_pass', 'decision', 0, 21),
  node('d_more', 'decision', 0, 22),
  node('j_queue1', 'jump', -1, 22),
  node('d_failed', 'decision', 0, 23),
  // The end of the queue with failed vertices: the first round is the re-plan of the failed; the designer revises the design (redesign) once that round did not help.
  node('d_redesign', 'decision', -1, 23),
  node('implementation_auditor', 'agent', -3, 23),
  node('s_revise', 'step', -3, 24),
  node('d_guidelines', 'decision', -3, 25),
  node('j_replan', 'jump', -4, 25),
  node('s_redesign_modules', 'step', -3, 26),
  node('s_redesign_apply', 'step', -3, 27),
  node('j_queue4', 'jump', -3, 28),
  node('task_planner', 'agent', -1, 24),
  node('d_progress', 'decision', -1, 25),
  node('j_queue2', 'jump', -2, 25),
  node('e_gaps1', 'end', -1, 26),
  // The repair of a failed task (repair): fast attempts, the interface judge, evolution; then the re-plan (§LX).
  node('s_fast', 'step', 2, 21),
  node('d_fastok', 'decision', 2, 22),
  node('d_spec', 'decision', 2, 23),
  node('plan_change_guard', 'agent', 3, 23),
  node('j_fast', 'jump', 4, 23),
  node('d_pattern', 'decision', 2, 24),
  node('evolution_architect', 'agent', 3, 24),
  node('prompt_consolidator', 'agent', 3, 25),
  node('s_failed', 'step', 2, 26),
  node('j_next', 'jump', 2, 27),
  // Gate 3, the defense of the whole work: the checks of code, results and text, no model (§LX).
  node('s_defense', 'step', 0, 25),
  node('d_defense', 'decision', 0, 26),
  node('s_rebuild', 'step', -1, 27),
  node('j_queue3', 'jump', -2, 27),
  node('e_gaps2', 'end', -1, 28),
  node('s_pdf', 'step', 0, 27),
  // The final review (§XLI.5 C): the whole thesis read with its values, then the red team (§LX); findings send a
  // chapter or the method back.
  node('thesis_reviewer', 'agent', 0, 28),
  node('redteam_critic_guard', 'agent', 0, 29),
  node('d_review', 'decision', 0, 30),
  node('j_review', 'jump', 1, 30),
  node('s_hitl', 'step', 0, 31),
  node('end', 'end', 0, 32),
]
