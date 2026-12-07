import type { RunEvent } from '../../types/run'
import type { DetailLine, TimelineEntry } from '../../types/timeline'
import { list, num, str } from '../events'
import { line, push, recordLlm, type Builder, type Handler } from './builder'

// Runs before §LX (6.12) called the red team at the defense; since then it reads in the review round, after the reviewer.
const DEFENSE_AGENTS = new Set(['redteam_critic_guard'])

type RawFinding = { type?: string, where?: string, problem?: string, fix?: string }

function openDefense(b: Builder, ts: string): TimelineEntry {
  b.orphanCall = null
  b.defense ??= push(b, {
    id: `defense:${b.entries.length}`, kind: 'review', phase: 'defense', ts,
    status: 'running', title: `Obrona końcowa (Gate 3 #${b.defenses + 1})`,
  })
  return b.defense
}

function openReview(b: Builder, ts: string, round?: number): TimelineEntry {
  b.orphanCall = null
  const no = round || (b.reviews + 1)
  b.review ??= push(b, {
    id: `review:${b.entries.length}`, kind: 'review', phase: 'defense', ts,
    status: 'running', title: `Recenzja pracy ${no}`,
  })
  return b.review
}

function findingLines(raw: unknown, labelPrefix?: string): DetailLine[] {
  if (!Array.isArray(raw)) return []
  return (raw as RawFinding[]).map((f) => {
    const kind = labelPrefix ? `${labelPrefix} · ${f.type ?? 'uwaga'}` : String(f.type ?? 'uwaga')
    const place = f.where || 'eksperyment'
    const fix = f.fix ? ` → ${f.fix}` : ''
    return line(kind, `${place}: ${f.problem ?? ''}${fix}`, 'warn')
  })
}

/** Captures Gate 3 auditor calls and `thesis_reviewer` calls (no task id). */
export function reviewCall(b: Builder, e: RunEvent): boolean {
  const agent = str(e, 'agent')
  if (str(e, 'task_id')) return false
  if (agent === 'thesis_reviewer' || (agent === 'redteam_critic_guard' && b.review)) {
    recordLlm(openReview(b, e.ts), e)
    return true
  }
  if (!b.openTask && DEFENSE_AGENTS.has(agent)) {
    recordLlm(openDefense(b, e.ts), e)
    return true
  }
  return false
}

/** Handles a Gate 3 `VERDICT` instead of attaching it to the last completed task. */
export function defenseVerdict(b: Builder, e: RunEvent): boolean {
  if (!b.defense && e.defense !== true && str(e, 'task_id') !== 'GATE_3_DEFENSE') return false
  const entry = openDefense(b, e.ts)
  const ok = str(e, 'status') === 'PASS'
  entry.status = ok ? 'ok' : 'fail'
  const culprit = str(e, 'failed_file')
  entry.subtitle = ok ? 'wszystkie bramki przeszły' : (culprit ? `winny: ${culprit}` : 'zatrzymana')
  for (const f of list(e, 'findings')) entry.details.push(line('błąd', f, 'fail'))
  if (!ok && !entry.details.length && str(e, 'first_issue')) entry.details.push(line('błąd', str(e, 'first_issue'), 'fail'))
  b.defenses += 1
  b.defense = null
  return true
}

const reviewed: Handler = (b, e) => {
  const round = num(e, 'round') || (b.reviews + 1)
  const entry = openReview(b, e.ts, round)
  entry.title = `Recenzja pracy ${round}`
  const findings = findingLines(e.findings)
  const accepted = e.accepted === true || !findings.length
  entry.status = accepted ? 'ok' : 'warn'
  entry.subtitle = e.accepted === true ? 'przyjęta' : `${findings.length} uwag`
  entry.details.push(...findings)
  b.reviews = round
  b.lastReview = entry
  b.review = null
}

const sentBack: Handler = (b, e) => {
  const target = b.lastReview ?? openReview(b, e.ts, num(e, 'round'))
  const chapters = list(e, 'chapters')
  const modules = list(e, 'modules')
  if (chapters.length) target.details.push(line('odesłane rozdziały', chapters.join(', '), 'info'))
  if (modules.length) target.details.push(line('odesłane moduły', modules.join(', '), 'warn'))
  b.review = null
}

export const reviewHandlers: Record<string, Handler> = {
  THESIS_REVIEW_IN_PARTS: (b, e) => { openReview(b, e.ts).details.push(line('czytanie', `podzielono na ${num(e, 'parts')} części`, 'info')) },
  REDTEAM_FINDINGS_HEARD: (b, e) => { openReview(b, e.ts, num(e, 'round')).details.push(...findingLines(e.findings, 'czerwony zespół')) },
  THESIS_REVIEW_METHOD_TOO_LATE: (b, e) => { openReview(b, e.ts, num(e, 'round')).details.push(...findingLines(e.findings, 'pominięto (późna runda)')) },
  THESIS_REVIEWED: reviewed,
  THESIS_SENT_BACK: sentBack,
  THESIS_REVIEW_NO_PROGRESS: (b, e) => {
    // §LVI: since 4.12 also when two rounds left as many findings as before (`counts`)
    const counts = list(e, 'counts')
    const why = counts.length ? `liczba uwag nie maleje: ${counts.join(' → ')}` : 'te same miejsca uwag co w poprzedniej rundzie'
    const target = b.lastReview ?? openReview(b, e.ts, num(e, 'round'))
    target.details.push(line('stop', why, 'info'))
  },
  THESIS_REVIEW_NO_LITERATURE: (b, e) => { openReview(b, e.ts, num(e, 'round')).details.push(line('pominięto', `${num(e, 'dropped')} uwag o literaturze: pula prac jest pusta`, 'warn')) },
  THESIS_ACCEPTED_OVER_REVIEW: (b, e) => {
    push(b, { id: `review:limit:${b.entries.length}`, kind: 'review', phase: 'defense', ts: e.ts, status: 'warn', title: 'Praca przyjęta po limicie rund recenzji', subtitle: `rundy: ${num(e, 'rounds')}` })
  },
}
