import type { RunEvent } from '../../types/run'
import type { EntryStatus, PhaseId, PhaseSummary, RunTimeline, TimelineEntry } from '../../types/timeline'
import { authorHandlers } from './author'
import { newBuilder, type Handler } from './builder'
import { evolutionCall, evolutionHandlers } from './evolution'
import { miscHandlers } from './misc'
import { planCall, planHandlers } from './plan'
import { stageCall, stageHandlers } from './planStages'
import { redesignCall, redesignHandlers } from './redesign'
import { reviewCall, reviewHandlers } from './review'
import { taskHandlers } from './tasks'

export { isPlanStep } from './plan'

const PHASES: PhaseId[] = ['planning', 'building', 'repairs', 'replans', 'defense', 'end']

const HANDLERS: Record<string, Handler> = {
  ...planHandlers,
  ...stageHandlers,
  ...taskHandlers,
  ...miscHandlers,
  ...redesignHandlers,
  ...reviewHandlers,
  ...evolutionHandlers,
  ...authorHandlers,
}

function phaseStatus(entries: TimelineEntry[]): EntryStatus {
  if (entries.some(e => e.status === 'running')) return 'running'
  if (entries.some(e => e.status === 'fail')) return 'fail'
  if (entries.some(e => e.status === 'warn' || e.status === 'waiting')) return 'warn'
  return 'ok'
}

function summarizePhases(entries: TimelineEntry[]): PhaseSummary[] {
  return PHASES.map((id) => {
    const inPhase = entries.filter(e => e.phase === id)
    return { id, entries: inPhase.length, status: inPhase.length ? phaseStatus(inPhase) : 'info' }
  })
}

function claimCall(b: ReturnType<typeof newBuilder>, event: RunEvent): boolean {
  return planCall(b, event) || stageCall(b, event) || redesignCall(b, event) || reviewCall(b, event) || evolutionCall(b, event)
}

/** The run as a timeline: what a person needs to follow the plan and its execution, in the order it happened. */
export function buildTimeline(events: RunEvent[]): RunTimeline {
  const b = newBuilder()
  for (const event of events) {
    if (event.event.startsWith('LLM_CALL_') && claimCall(b, event)) continue
    HANDLERS[event.event]?.(b, event)
  }
  return { phases: summarizePhases(b.entries), entries: b.entries }
}
