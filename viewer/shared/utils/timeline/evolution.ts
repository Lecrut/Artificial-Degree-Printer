import type { RunEvent } from '../../types/run'
import type { EntryKind, EntryStatus } from '../../types/timeline'
import { str } from '../events'
import { line, phaseNow, push, recordLlm, type Builder, type Handler } from './builder'

const details = (e: RunEvent) => (e.details ?? {}) as Record<string, unknown>

/** Captures `evolution_architect` calls before the evolution outcome event arrives. */
export function evolutionCall(b: Builder, e: RunEvent): boolean {
  if (str(e, 'task_id') || str(e, 'agent') !== 'evolution_architect') return false
  b.orphanCall = null
  b.evolution ??= push(b, {
    id: `evolution:${b.entries.length}`, kind: 'evolution', phase: phaseNow(b),
    ts: e.ts, status: 'running', title: 'Architekt ewolucji',
  })
  recordLlm(b.evolution, e)
  return true
}

function settle(kind: EntryKind, status: EntryStatus, title: (e: RunEvent) => string, extra?: (e: RunEvent) => ReturnType<typeof line>[]): Handler {
  return (b, e) => {
    const entry = b.evolution ?? push(b, { id: `${kind}:${b.entries.length}`, kind, phase: phaseNow(b), ts: e.ts, status, title: title(e) })
    entry.kind = kind
    entry.status = status
    entry.title = title(e)
    if (extra) entry.details.push(...extra(e))
    b.evolution = null
  }
}

const splitTitle = (e: RunEvent) => {
  const d = details(e)
  const children = Array.isArray(d.created_agents) ? (d.created_agents as unknown[]).map(String).join(', ') : ''
  return `Podział agenta ${String(d.parent_agent ?? '')}${children ? ` → ${children}` : ''}`
}

export const evolutionHandlers: Record<string, Handler> = {
  AGENT_CREATED: settle('agent', 'info', e => `Nowy agent: ${str(e, 'agent') || String(details(e).agent_id ?? '') || str(e, 'specialization')}`),
  AGENT_SPLIT: settle('evolution', 'info', splitTitle),
  AGENT_MUTATED: settle('evolution', 'info', e => `Reguła dla ${String(details(e).agent ?? '')}: ${String(details(e).injected_rule ?? '').slice(0, 200)}`),
  MUTATION_REJECTED: settle('evolution', 'warn', e => `Odrzucona reguła dla ${str(e, 'agent')}: ${str(e, 'reason')}`, e => str(e, 'rule') ? [line('reguła', str(e, 'rule'), 'warn')] : []),
  MUTATION_REJECTED_NOT_GENERAL: settle('evolution', 'warn', e => `Odrzucona reguła (zbyt szczegółowa) dla ${str(e, 'agent')}`, e => str(e, 'rule') ? [line('reguła', str(e, 'rule'), 'warn')] : []),
  MUTATION_SKIPPED_NO_RULE: settle('evolution', 'warn', e => `Brak reguły dla ${str(e, 'agent')}`),
  PROMPT_CONSOLIDATED: (b, e) => {
    const target = b.entries.at(-1)
    if (target?.kind === 'evolution') target.details.push(line('konsolidacja', JSON.stringify(details(e)).slice(0, 200), 'info'))
    else settle('evolution', 'info', () => 'Konsolidacja promptu agenta')(b, e)
  },
  VALIDATOR_PROMOTED: settle('evolution', 'ok', e => `Promowano walidator: ${str(e, 'validator') || String(details(e).validator_name ?? '')}`),
  HARNESS_BUG_REPORTED: settle('evolution', 'warn', e => `Zgłoszony błąd harnessu: ${String(details(e).reason ?? '')}`),
  REPAIR_STUCK: settle('evolution', 'warn', e => `Naprawa bez postępu: ${String(details(e).reason ?? '')}`),
  UNKNOWN_ACTION: settle('evolution', 'warn', e => `Nieznana akcja ewolucji: ${str(e, 'requested')}`),
  HITL_TRIGGERED: settle('evolution', 'warn', e => `Bramka promotora (${str(e, 'gate')}): ${str(e, 'question')}`),
  HITL_AUTO_BYPASS: settle('evolution', 'info', e => `Automatyczne przejście bramki ${str(e, 'gate')}`),
}
