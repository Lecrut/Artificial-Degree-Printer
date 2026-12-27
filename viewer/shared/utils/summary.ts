import type { RunEvent, TaskSummary } from '../types/run'
import { count, num, str } from './events'
import { runParallel } from './live'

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

/** Prompt characters per token of a whole call, answer included; within 6% of the counted tokens on the runs of December. */
const CHARS_PER_CALL_TOKEN = 3.5

/** Tokens of the answered calls: as counted, or estimated from the prompt where an older log has no count. */
export function tokensOf(events: RunEvent[]): Pick<TaskSummary, 'tokens' | 'tokensEstimated'> {
  const promptChars = new Map(events.filter(e => e.event === 'LLM_CALL_START').map(e => [num(e, 'step'), num(e, 'prompt_chars')]))
  let counted = 0
  let estimated = 0
  for (const e of events) {
    if (e.event !== 'LLM_CALL_END' || e.ok === false) continue
    if (num(e, 'prompt_tokens')) counted += num(e, 'prompt_tokens') + num(e, 'completion_tokens')
    else estimated += (promptChars.get(num(e, 'step')) ?? 0) / CHARS_PER_CALL_TOKEN
  }
  return { tokens: Math.round(counted + estimated) || null, tokensEstimated: estimated > 0 }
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
    ...tokensOf(events),
    failedVerdicts: events.filter(e => e.event === 'VERDICT' && str(e, 'status') === 'FAIL').length,
    rejectedWrites: count(events, 'SPEC_WRITE_REJECTED') + count(events, 'BUILDER_ANSWER_REJECTED'),
    planVersions: count(events, 'PLAN_CHECKED'),
    replans: count(events, 'REPLANNED') + count(events, 'QUEUE_REBUILT') + count(events, 'FINDINGS_ROUTED') + count(events, 'REDESIGN_APPLIED'),
    parallel: runParallel(events),
  }
}
