import type { RunEvent } from '../../types/run'
import type { EntryStatus, TimelineEntry } from '../../types/timeline'
import { list, num, str } from '../events'
import { flushStage, line, push, recordLlm, type Builder, type Handler } from './builder'

type Decision = { status?: string, why?: string }
type Diagnosis = { cause?: string, why?: string }

const records = <T>(e: RunEvent, field: string): Array<[string, T]> => {
  const value = e[field]
  return value && typeof value === 'object' ? Object.entries(value as Record<string, T>) : []
}

/** What the designer decided for each module: keep stays quiet, a change, an addition and a removal are the news. */
const STATUS: Record<string, EntryStatus> = { keep: 'ok', change: 'warn', new: 'info', remove: 'fail' }
const STATUS_WORD: Record<string, string> = { keep: 'zostaje', change: 'zmieniony', new: 'nowy', remove: 'usunięty' }

function openAudit(b: Builder, ts: string): TimelineEntry {
  b.orphanCall = null
  b.redesignAudit ??= push(b, {
    id: `redesign:audit:${b.entries.length}`, kind: 'replan', phase: 'replans',
    ts, status: 'running', title: 'Audyt implementacji',
  })
  return b.redesignAudit
}

/** Captures `implementation_auditor` calls during redesign. */
export function redesignCall(b: Builder, e: RunEvent): boolean {
  if (str(e, 'task_id') || str(e, 'agent') !== 'implementation_auditor') return false
  recordLlm(openAudit(b, e.ts), e)
  return true
}

const started: Handler = (b, e) => {
  b.inRedesign = true
  b.redesignStart = push(b, {
    id: `redesign:${num(e, 'round')}:${num(e, 'attempt')}:start`, kind: 'replan', phase: 'replans', ts: e.ts,
    status: 'running', title: `Przeprojektowanie ${num(e, 'round')}`, subtitle: `nieudane: ${list(e, 'failed').join(', ')}`,
  })
}

const audited: Handler = (b, e) => {
  const entry = openAudit(b, e.ts)
  entry.status = 'info'
  entry.subtitle = `${num(e, 'files')} plików, opisanych od nowa: ${num(e, 'described')}`
  b.redesignAudit = null
}

const auditFailed: Handler = (b, e) => {
  openAudit(b, e.ts).details.push(line('brak opisu', str(e, 'file') || str(e, 'module'), 'warn'))
}

const sourceGranted: Handler = (b, e) => {
  push(b, { id: `redesign:source:${b.entries.length}`, kind: 'replan', phase: 'replans', ts: e.ts, status: 'info', title: 'Projektant czyta kod', subtitle: list(e, 'files').join(', ') })
}

const guidelines: Handler = (b, e) => {
  const problems = list(e, 'problems')
  const decisions = records<Decision>(e, 'decisions').map(([file, d]) =>
    line(STATUS_WORD[d.status ?? ''] ?? String(d.status), `${file}${d.why ? `: ${d.why}` : ''}`, STATUS[d.status ?? ''] ?? 'info'))
  const diagnosis = records<Diagnosis>(e, 'diagnosis').map(([file, d]) => line(`przyczyna: ${d.cause ?? '?'}`, `${file}${d.why ? `: ${d.why}` : ''}`, 'info'))
  const subtitle = problems.length ? `${problems.length} problemów w odpowiedzi` : `${decisions.length} modułów z decyzją`
  const entry = push(b, {
    id: `redesign:guidelines:${b.entries.length}`, kind: 'replan', phase: 'replans', ts: e.ts,
    status: problems.length ? 'warn' : 'ok', title: `Wytyczne projektanta (odpowiedź ${num(e, 'attempt')})`, subtitle,
    details: [...decisions, ...diagnosis, ...problems.map(t => line('problem', t, 'fail'))],
  })
  flushStage(b, entry)
}

const applied: Handler = (b, e) => {
  b.inRedesign = false
  if (b.redesignStart) b.redesignStart.status = 'ok'
  b.redesignStart = null
  const redesigned = list(e, 'redesigned')
  push(b, {
    id: `redesign:${num(e, 'round')}`, kind: 'replan', phase: 'replans', ts: e.ts,
    status: 'ok', title: `Przeprojektowanie ${num(e, 'round')} zastosowane`, subtitle: `od nowa: ${redesigned.join(', ') || '—'}`,
    details: [
      ...redesigned.map(t => line('od nowa', t, 'warn')),
      ...list(e, 'removed').map(t => line('usunięty', t, 'fail')),
      ...list(e, 'kept').map(t => line('zachowany', t, 'ok')),
      ...list(e, 'tasks').map(t => line('nowe zadanie', t, 'info')),
    ],
  })
}

const fallback: Handler = (b, e) => {
  b.inRedesign = false
  if (b.redesignStart) b.redesignStart.status = 'warn'
  b.redesignStart = null
  const entry = push(b, {
    id: `redesign:fallback:${b.entries.length}`, kind: 'replan', phase: 'replans', ts: e.ts,
    status: 'warn', title: 'Przeprojektowanie nie doszło do skutku', subtitle: str(e, 'reason'),
    details: list(e, 'problems').map(t => line('problem', t, 'fail')),
  })
  flushStage(b, entry)
}

export const redesignHandlers: Record<string, Handler> = {
  REDESIGN_STARTED: started,
  IMPLEMENTATION_AUDITED: audited,
  IMPLEMENTATION_AUDIT_FAILED: auditFailed,
  REDESIGN_SOURCE_GRANTED: sourceGranted,
  REDESIGN_GUIDELINES: guidelines,
  REDESIGN_RESET: (b, e) => { b.redesignStart?.details.push(line('cofnięty do stuba', str(e, 'module'), 'warn')) },
  REDESIGN_REMOVED: (b, e) => { b.redesignStart?.details.push(line('usunięty plik', str(e, 'file') || str(e, 'module'), 'fail')) },
  REDESIGN_APPLIED: applied,
  REDESIGN_FALLBACK: fallback,
}
