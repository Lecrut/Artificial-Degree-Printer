import type { RunEvent, TaskSummary } from '../types/run'
import { count, str } from './events'

const END_EVENTS = new Set(['RUN_END', 'RUN_STOPPED'])

/** The end of the run, or null while it goes on: a resumed run carries the history of the one before, end included. */
export function runEnd(events: RunEvent[]): RunEvent | null {
  const last = [...events].reverse().find(e => END_EVENTS.has(e.event) || e.event === 'RUN_RESUMED')
  return last && END_EVENTS.has(last.event) ? last : null
}

const HALT_EVENTS = new Set([...END_EVENTS, 'RUN_PAUSED'])

/** Seconds the run worked: a pause or an end until the next RUN_RESUMED, and any gap ending at RUN_RESUMED (a killed
 * process), is waiting, not work. 13.12: 01 showed 20.8 h, 18.1 h of it the author's time between RUN_END and the resume. */
export function workSeconds(events: RunEvent[]): number | null {
  if (events.length < 2) return null
  let ms = 0
  let halted = false
  events.slice(1).forEach((e, i) => {
    const prev = events[i]!
    halted ||= HALT_EVENTS.has(prev.event)
    if (!halted && e.event !== 'RUN_RESUMED') ms += Date.parse(e.ts) - Date.parse(prev.ts)
    if (e.event === 'RUN_RESUMED') halted = false
  })
  return ms / 1000
}

/** The headline numbers of one benchmark task, from its events. */
export function summarizeRun(task: string, events: RunEvent[], title: string | null = null): TaskSummary {
  const end = runEnd(events)
  const started = new Set(events.filter(e => e.event === 'TASK_START').map(e => str(e, 'task_id')))
  const done = new Set(events.filter(e => e.event === 'TASK_DONE').map(e => str(e, 'task_id')))
  return {
    task,
    status: end ? str(end, 'status') || str(end, 'reason') : events.length ? 'RUNNING' : 'NO_EVENTS',
    title,
    started: events[0]?.ts ?? null,
    ended: events.at(-1)?.ts ?? null,
    durationSeconds: workSeconds(events),
    tasksTotal: started.size,
    tasksDone: done.size,
    llmCalls: count(events, 'LLM_CALL_END'),
    failedVerdicts: events.filter(e => e.event === 'VERDICT' && str(e, 'status') === 'FAIL').length,
    rejectedWrites: count(events, 'SPEC_WRITE_REJECTED') + count(events, 'BUILDER_ANSWER_REJECTED'),
    planVersions: count(events, 'PLAN_CHECKED'),
    replans: count(events, 'REPLANNED') + count(events, 'QUEUE_REBUILT') + count(events, 'FINDINGS_ROUTED') + count(events, 'REDESIGN_APPLIED'),
  }
}
