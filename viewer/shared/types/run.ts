import type { Hypergraph } from './hypergraph'

export type SourceKind = 'git' | 'results' | 'live'

/** One line of `events.jsonl`: `ts`, `event` and the fields of that event. */
export interface RunEvent {
  ts: string
  event: string
  [field: string]: unknown
}

export interface RunRef {
  source: SourceKind
  ref: string
  task: string
}

export interface TaskSummary {
  task: string
  status: string
  title: string | null
  started: string | null
  ended: string | null
  durationSeconds: number | null
  tasksTotal: number
  tasksDone: number
  llmCalls: number
  /** Tokens read and written by the models; null when the log says nothing about them. */
  tokens: number | null
  /** Part of `tokens` is estimated from the prompt's characters (the harness logs counts since 2026-12-22). */
  tokensEstimated: boolean
  failedVerdicts: number
  rejectedWrites: number
  planVersions: number
  replans: number
  /** The agents that worked at once (`--parallel`), as far as the log tells; absent in older snapshots. */
  parallel?: number
  /** In a commit: the git tree of the run's folder, the same for as long as the run did not change. */
  tree?: string
}

export interface CommitSummary {
  sha: string
  short: string
  date: string
  message: string
  tasks: TaskSummary[]
  /** The tasks whose files this commit changed against its parent; absent = unknown (first commit): all count. */
  changed?: string[]
}

export interface RunFiles {
  thesis: string | null
  thesisCompiled: string | null
  results: string | null
  pdf: string | null
  figures: string[]
  /** The thesis has text and LaTeX to download (`GET …/latex`); false before a writer wrote anything. */
  latex: boolean
}

export interface RunBundle {
  ref: RunRef
  summary: TaskSummary
  events: RunEvent[]
  hypergraph: Hypergraph | null
  blueprint: Record<string, unknown> | null
  files: RunFiles
}
