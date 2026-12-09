import type { OwnThesis } from './experiment'
import type { Hypergraph } from './hypergraph'
import type { RunEvent, SourceKind } from './run'

/** One task of `task_queue.json`. */
export interface QueueTask {
  task_id: string
  description: string
  target_node: string
  assigned_agent: string
  status: string
  /** Repairs of this task so far; the harness keeps the status FAILED while it repairs (`T7_FIX1`, `T7_FIX2`, …). */
  repair_attempts?: number
}

/** An edit of the live queue by the author, applied by the harness between two tasks (`adk/core/queue_edits.py`). */
export interface QueueEdit {
  op: 'remove' | 'first' | 'add'
  task_id?: string
  /** `add`: the file or chapter (`thesis.md#ch3`) the request is about, and the request. */
  target_node?: string
  description?: string
}

/** Messages of the live stream (`/api/live/stream`). */
export type LiveMessage =
  | { type: 'run', task: string | null }
  | { type: 'events', events: RunEvent[] }
  | { type: 'state', hypergraph: Hypergraph | null, queue: QueueTask[] }
  | { type: 'trace', stamp: string }

export type LaunchTask = '1' | '2' | '3' | '4'
export type LaunchProvider = 'mock' | 'ollama' | 'cabbage' | 'google'

/** The run whose saved state a new run continues from (`main.py --resume-from`): one task, no planning, nothing verified is redone. */
export interface ResumeFrom {
  source: SourceKind
  ref: string
  /** A file of the run's `logs/snapshots/`: continue from the moment after that task instead of the end state. */
  snapshot?: string
}

export interface LaunchRequest {
  /** One or more tasks of the suite, run one after another by a single `main.py`. */
  tasks: LaunchTask[]
  provider: LaunchProvider
  template: 'thesis_plodz' | 'paper_ieee' | null
  /** Needs exactly one task. */
  resume?: ResumeFrom | null
  /** The author answers in the viewer: the interviewer before planning and the promotor gates (`main.py --ask-human`). */
  askHuman?: boolean
  /** An own thesis instead of the suite tasks: saved as an experiment and run with `main.py --experiment`. */
  thesis?: OwnThesis | null
  /** An experiment that exists already, resumed (with `resume`) instead of a suite task. */
  experiment?: string | null
  /** With `resume`: the author's edited LaTeX (`POST /api/feedback` gave its id) and notes, taken in as the run resumes. */
  feedback?: AuthorFeedback | null
}

/** „Wznów z poprawkami” (`main.py --author-feedback`): the dropped file, if any, and the author's notes. */
export interface AuthorFeedback {
  id: string | null
  notes: string
}

export interface LaunchStatus {
  running: boolean
  pid: number | null
  args: string[]
  startedAt: string | null
  exitCode: number | null
  lines: string[]
}

/** A run waiting in the viewer's run queue; it starts when the run before it ends. */
export interface QueuedRun {
  id: string
  request: LaunchRequest
  addedAt: string
}

/** A run the queue started (or could not start: `error`). `stopped`: stopped by the author, which pauses the queue. */
export interface FinishedRun extends QueuedRun {
  startedAt: string | null
  endedAt: string
  exitCode: number | null
  stopped: boolean
  error?: string
  /** The last console lines of a run that ended with an error. */
  tail?: string[]
}

export interface RunQueueState {
  /** The request of the run going on now, when the queue started it. */
  current: QueuedRun | null
  items: QueuedRun[]
  paused: boolean
  /** Newest first, the last few. */
  finished: FinishedRun[]
}
