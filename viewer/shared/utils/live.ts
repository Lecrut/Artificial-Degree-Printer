import type { QueueTask } from '../types/live'
import type { RunEvent } from '../types/run'
import { list, num, str } from './events'

export interface OpenCall {
  step: number
  agent: string
  model: string
  tier: string
  taskId: string
  since: string
}

/** The agent calls that have started and not finished yet, the latest first: more than one when agents work at once. */
export function openCalls(events: RunEvent[]): OpenCall[] {
  const ended = new Set(events.filter(e => e.event === 'LLM_CALL_END').map(e => num(e, 'step')))
  const starts = events.filter(e => e.event === 'LLM_CALL_START' && !ended.has(num(e, 'step'))).reverse()
  return starts.map(start => ({ step: num(start, 'step'), agent: str(start, 'agent'), model: str(start, 'model'), tier: str(start, 'tier'), taskId: str(start, 'task_id'), since: start.ts }))
}

/** What the harness is waiting for right now. */
export function openCall(events: RunEvent[]): OpenCall | null {
  return openCalls(events)[0] ?? null
}

/** The calls at once the run was started with, as far as its events tell: 1 when no task was written ahead. */
export function runParallel(events: RunEvent[]): number {
  const ahead = events.findLast(e => e.event === 'TASKS_WRITTEN_AHEAD')
  return ahead ? num(ahead, 'limit') || 1 : 1
}

export function lastVerdict(events: RunEvent[]): RunEvent | null {
  return [...events].reverse().find(e => e.event === 'VERDICT') ?? null
}

export const BOARD_COLUMNS = ['TODO', 'WAITING', 'IN_PROGRESS', 'DONE', 'FAILED'] as const
export type BoardColumn = typeof BOARD_COLUMNS[number]

const TASK_END = new Set(['TASK_DONE', 'TASK_FAILED', 'TASK_WAITING'])

/** The task the harness is working on: started and not yet done, failed or put off. Its repairs run inside it. */
export function activeTask(events: RunEvent[]): string | null {
  for (let i = events.length - 1; i >= 0; i--) {
    const e = events[i]!
    if (TASK_END.has(e.event)) return null
    if (e.event === 'TASK_START') return str(e, 'task_id') || null
  }
  return null
}

/**
 * The queue as columns of a board; an unknown status counts as to do. The task being worked on is in progress
 * whatever the queue says: during its repairs the harness has already marked it FAILED.
 */
export function boardColumns(queue: QueueTask[], active: string | null = null): Record<BoardColumn, QueueTask[]> {
  const columns = Object.fromEntries(BOARD_COLUMNS.map(c => [c, [] as QueueTask[]])) as Record<BoardColumn, QueueTask[]>
  for (const task of queue) {
    if (task.status === 'REMOVED') continue // removed by the author: the queue panel lists it
    const status = task.task_id === active ? 'IN_PROGRESS' : task.status
    columns[(BOARD_COLUMNS as readonly string[]).includes(status) ? status as BoardColumn : 'TODO'].push(task)
  }
  return columns
}

/** Why each waiting task waits: the reasons of its last `TASK_WAITING` (a chapter waits for results.csv, ...). */
export function waitingReasons(events: RunEvent[]): Record<string, string[]> {
  const reasons: Record<string, string[]> = {}
  for (const e of events) {
    if (e.event === 'TASK_WAITING') reasons[str(e, 'task_id')] = list(e, 'reasons')
  }
  return reasons
}

/** Statuses of a run that stopped before its end and can go on from its saved state. */
export const STOPPED_STATUSES = new Set(['STOPPED', 'CRASHED', 'INTERRUPTED'])

/** The model provider the run used (its last agent call), to finish it with the same one. */
export function runProvider(events: RunEvent[]): string | null {
  const call = [...events].reverse().find(e => e.event === 'LLM_CALL_START' && str(e, 'provider'))
  return call ? str(call, 'provider') : null
}
