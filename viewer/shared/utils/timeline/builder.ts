import type { RunEvent } from '../../types/run'
import type { DetailLine, EntryKind, EntryStatus, PhaseId, TaskAttempt, TimelineEntry } from '../../types/timeline'
import { num, str } from '../events'

/** The state of one pass over the events. */
export interface Builder {
  entries: TimelineEntry[]
  tasks: Map<string, TimelineEntry>
  openTask: TimelineEntry | null
  lastPlan: TimelineEntry | null
  /** The planner's step and the plan check in progress, and how many plans the planner has written. */
  planner: TimelineEntry | null
  check: TimelineEntry | null
  plans: number
  pendingReview: RunEvent | null
  graphBuilt: boolean
  /** Planning in stages: the entry of each part (`outline`, `module:<file>`) and the stage calls not yet assigned. */
  stages: Map<string, TimelineEntry>
  stageLlm: TimelineEntry['llm']
  stageSteps: number[]
  pendingModule: TimelineEntry | null
  inRedesign: boolean
  redesignStart: TimelineEntry | null
  redesignAudit: TimelineEntry | null
  defense: TimelineEntry | null
  defenses: number
  review: TimelineEntry | null
  lastReview: TimelineEntry | null
  reviews: number
  evolution: TimelineEntry | null
  orphanCall: TimelineEntry | null
}

export type Handler = (b: Builder, e: RunEvent) => void

export function newBuilder(): Builder {
  return {
    entries: [], tasks: new Map(), openTask: null, lastPlan: null, planner: null, check: null, plans: 0,
    pendingReview: null, graphBuilt: false, stages: new Map(), stageLlm: { calls: 0, seconds: 0, agents: [] },
    stageSteps: [], pendingModule: null, inRedesign: false, redesignStart: null, redesignAudit: null,
    defense: null, defenses: 0, review: null, lastReview: null, reviews: 0, evolution: null, orphanCall: null,
  }
}

interface NewEntry {
  id: string
  kind: EntryKind
  phase: PhaseId
  ts: string
  status: EntryStatus
  title: string
  subtitle?: string
  details?: DetailLine[]
}

export function push(b: Builder, entry: NewEntry): TimelineEntry {
  const full: TimelineEntry = {
    subtitle: '',
    details: [],
    ...entry,
    attempts: [],
    llm: { calls: 0, seconds: 0, agents: [] },
    step: null,
    steps: [],
  }
  b.entries.push(full)
  return full
}

export function line(label: string, text: string, status: EntryStatus = 'info'): DetailLine {
  return { label, text, status }
}

export function recordLlm(entry: TimelineEntry, e: RunEvent): void {
  const step = num(e, 'step')
  const steps = (entry.steps ??= [])
  if (step && !steps.includes(step)) steps.push(step)
  const agent = str(e, 'agent')
  if (agent && !entry.llm.agents.includes(agent)) entry.llm.agents.push(agent)
  if (e.event === 'LLM_CALL_END') {
    entry.llm.calls += 1
    entry.llm.seconds += num(e, 'elapsed_s')
  }
}

export function flushStage(b: Builder, entry: TimelineEntry): void {
  entry.llm.calls += b.stageLlm.calls
  entry.llm.seconds += b.stageLlm.seconds
  for (const agent of b.stageLlm.agents) if (!entry.llm.agents.includes(agent)) entry.llm.agents.push(agent)
  const steps = (entry.steps ??= [])
  for (const step of b.stageSteps) if (!steps.includes(step)) steps.push(step)
  b.stageLlm = { calls: 0, seconds: 0, agents: [] }
  b.stageSteps = []
}

export function phaseNow(b: Builder): PhaseId {
  if (b.openTask) return b.openTask.phase
  if (b.inRedesign) return 'replans'
  if (b.defense || b.review) return 'defense'
  return b.graphBuilt ? 'repairs' : 'planning'
}

/** Phase of a task from its id: planned tasks, repair queues (`Q<n>_…`, `RC<n>_…`), re-plans/redesigns (`R<n>_…`, `D<n>_…`), thesis review (`V<n>_…`). */
function phaseOfTask(taskId: string): PhaseId {
  if (/^V\d+_/.test(taskId)) return 'defense'
  if (/^[RD]\d+_/.test(taskId)) return 'replans'
  if (/^(Q\d+_|GATE_|RC\d+_)/.test(taskId)) return 'repairs'
  return 'building'
}

/** The planned task an id belongs to: `T5_FIX1` is a fast repair of `T5`, but `Q3_FIX1` is a task of its own. */
export function resolveTask(b: Builder, taskId: string): TimelineEntry | null {
  let id = taskId
  while (!b.tasks.has(id) && /_FIX\d+$/.test(id)) id = id.replace(/_FIX\d+$/, '')
  return b.tasks.get(id) ?? null
}

export function taskEntry(b: Builder, taskId: string, ts: string): TimelineEntry {
  const known = resolveTask(b, taskId)
  if (known) return known
  const entry = push(b, { id: `task:${taskId}`, kind: 'task', phase: phaseOfTask(taskId), ts, status: 'waiting', title: taskId })
  b.tasks.set(taskId, entry)
  return entry
}

export function attempt(entry: TimelineEntry | null, item: TaskAttempt): void {
  entry?.attempts.push(item)
}
