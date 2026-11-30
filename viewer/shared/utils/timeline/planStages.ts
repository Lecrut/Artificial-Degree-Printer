import type { RunEvent } from '../../types/run'
import type { PhaseId, TimelineEntry } from '../../types/timeline'
import { list, num, str } from '../events'
import { flushStage, line, push, type Builder, type Handler } from './builder'

// Planning in stages (harness §XVI, since 2026-11-21): the outline, then each module's interface, then the fused plan
// under the main critic. One entry per part; a finding reopens only its part, so a part may come back to life.
const STAGE_AGENTS = new Set(['plan_outline', 'outline_critic_guard', 'plan_module', 'module_critic_guard'])
const OUTLINE_AGENTS = new Set(['plan_outline', 'outline_critic_guard'])

const stagePhase = (b: Builder): PhaseId => (b.graphBuilt ? 'replans' : 'planning')

function part(b: Builder, e: RunEvent, key: string, title: string): TimelineEntry {
  const known = b.stages.get(key)
  if (known && known.status !== 'ok') {
    if (key.startsWith('module:') && b.pendingModule && b.pendingModule !== known) {
      const idx = b.entries.indexOf(b.pendingModule)
      if (idx >= 0) b.entries.splice(idx, 1)
      b.pendingModule = null
    }
    return known
  }
  if (key.startsWith('module:') && b.pendingModule) {
    const entry = b.pendingModule
    b.pendingModule = null
    entry.title = title
    entry.phase = stagePhase(b)
    b.stages.set(key, entry)
    return entry
  }
  const entry = push(b, { id: `plan-stage:${b.entries.length}`, kind: 'plan', phase: stagePhase(b), ts: e.ts, status: 'running', title })
  b.stages.set(key, entry)
  return entry
}

/** The stage agents' calls (no task id): shown immediately on `LLM_CALL_START` and flushed when their part is checked. */
export function stageCall(b: Builder, e: RunEvent): boolean {
  const agent = str(e, 'agent')
  if (str(e, 'task_id') || !STAGE_AGENTS.has(agent)) return false
  b.orphanCall = null
  const step = num(e, 'step')
  if (step && !b.stageSteps.includes(step)) b.stageSteps.push(step)
  if (!b.stageLlm.agents.includes(agent)) b.stageLlm.agents.push(agent)
  if (e.event === 'LLM_CALL_START') {
    if (!b.inRedesign && OUTLINE_AGENTS.has(agent)) {
      const revision = b.stages.get('outline')?.status === 'ok'
      const entry = part(b, e, 'outline', revision ? 'Rewizja szkicu' : 'Szkic planu')
      if (!entry.llm.agents.includes(agent)) entry.llm.agents.push(agent)
    }
    else if (!b.inRedesign) {
      b.pendingModule ??= push(b, {
        id: `plan-stage:${b.entries.length}`, kind: 'plan', phase: stagePhase(b),
        ts: e.ts, status: 'running', title: 'Projektowanie interfejsu modułu…',
      })
      if (!b.pendingModule.llm.agents.includes(agent)) b.pendingModule.llm.agents.push(agent)
    }
  }
  else {
    b.stageLlm.calls += 1
    b.stageLlm.seconds += num(e, 'elapsed_s')
  }
  return true
}

function attemptLines(entry: TimelineEntry, e: RunEvent): void {
  const problems = list(e, 'problems')
  const critic = list(e, 'critic')
  const failed = problems.length + critic.length > 0
  entry.status = failed ? 'fail' : 'running'
  entry.details.push(
    line(`próba ${num(e, 'attempt')}`, failed ? `${problems.length} problemów, ${critic.length} blokad krytyka` : 'bez uwag', failed ? 'fail' : 'ok'),
    ...problems.map(t => line('kod', t, 'fail')),
    ...critic.map(t => line('krytyk', t, 'fail')),
  )
}

const outlineChecked: Handler = (b, e) => {
  const revision = b.stages.get('outline')?.status === 'ok'
  const entry = part(b, e, 'outline', revision ? 'Rewizja szkicu' : 'Szkic planu')
  flushStage(b, entry)
  attemptLines(entry, e)
}

const moduleChecked: Handler = (b, e) => {
  const module = str(e, 'module')
  const entry = part(b, e, `module:${module}`, `Interfejs ${module}`)
  flushStage(b, entry)
  attemptLines(entry, e)
}

const accepted = (key: (e: RunEvent) => string, subtitle: (e: RunEvent) => string): Handler => (b, e) => {
  const entry = b.stages.get(key(e))
  if (!entry) return
  flushStage(b, entry)
  entry.status = 'ok'
  entry.subtitle = subtitle(e)
  for (const objection of list(e, 'over_critic')) entry.details.push(line('zastrzeżenie', objection, 'warn'))
}

const reopened: Handler = (b, e) => {
  const module = str(e, 'module')
  const entry = part(b, e, `module:${module}`, `Interfejs ${module} — ponownie`)
  entry.details.push(...list(e, 'reasons').map(t => line('powód', t, 'warn')))
}

const needs: Handler = (b, e) => {
  const entry = b.stages.get(`module:${str(e, 'module')}`)
  const wanted = (e.needs ?? {}) as Record<string, unknown>
  entry?.details.push(...Object.entries(wanted).map(([dep, need]) => line('potrzebuje', `${dep}: ${String(need)}`, 'warn')))
}

const revised: Handler = (b, e) => {
  const entry = b.stages.get('outline')
  const changed = list(e, 'changed')
  entry?.details.push(line('zmienione moduły', changed.join(', ') || '—'), ...list(e, 'removed').map(t => line('usunięty', t, 'warn')))
}

const fused: Handler = (b, e) => {
  push(b, {
    id: `plan-fused:${b.entries.length}`, kind: 'plan', phase: stagePhase(b), ts: e.ts, status: 'ok',
    title: 'Plan złożony', subtitle: `${num(e, 'tasks')} zadań · ${list(e, 'modules').length} modułów`,
  })
}

export const stageHandlers: Record<string, Handler> = {
  PLAN_OUTLINE_CHECKED: outlineChecked,
  PLAN_OUTLINE_ACCEPTED: accepted(() => 'outline', e => list(e, 'order').join(' → ')),
  PLAN_OUTLINE_KEPT: accepted(() => 'outline', () => 'bez zmian'),
  PLAN_OUTLINE_REVISED: revised,
  PLAN_MODULE_CHECKED: moduleChecked,
  PLAN_MODULE_ACCEPTED: accepted(e => `module:${str(e, 'module')}`, e => `próby: ${num(e, 'attempts')}`),
  PLAN_MODULE_REOPENED: reopened,
  PLAN_MODULE_NEEDS: needs,
  PLAN_FUSED: fused,
}
