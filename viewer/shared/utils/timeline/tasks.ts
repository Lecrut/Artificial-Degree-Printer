import type { RunEvent } from '../../types/run'
import type { EntryStatus } from '../../types/timeline'
import { list, num, str } from '../events'
import { attempt, phaseNow, push, recordLlm, resolveTask, taskEntry, type Builder, type Handler } from './builder'
import { defenseVerdict } from './review'

const lastLine = (text: string) => text.trim().split('\n').at(-1) ?? ''

function current(b: Builder, e: RunEvent) {
  const id = str(e, 'task_id')
  return id ? resolveTask(b, id) ?? b.openTask : b.openTask
}

function note(status: EntryStatus, kind: 'verdict' | 'rejected' | 'plan-change' | 'data' | 'note', text: (e: RunEvent) => string): Handler {
  return (b, e) => attempt(current(b, e), { ts: e.ts, kind, status, text: text(e) })
}

function finish(status: EntryStatus): Handler {
  return (b, e) => {
    const entry = taskEntry(b, str(e, 'task_id'), e.ts)
    entry.status = status
    if (status === 'waiting') attempt(entry, { ts: e.ts, kind: 'note', status, text: `odłożone: czeka na ${str(e, 'blamed')}` })
    if (b.openTask === entry) b.openTask = null
  }
}

const start: Handler = (b, e) => {
  b.orphanCall = null
  const entry = taskEntry(b, str(e, 'task_id'), e.ts)
  if (entry.attempts.length) attempt(entry, { ts: e.ts, kind: 'note', status: 'info', text: 'start ponownie' })
  entry.status = 'running'
  entry.subtitle = [str(e, 'node'), str(e, 'agent'), str(e, 'tier')].filter(Boolean).join(' · ')
  b.openTask = entry
}

// The calls of a task written ahead (§LXXXII) come before its `TASK_START`: its entry is there from now on, else they
// would count for the task that runs beside it.
const writtenAhead: Handler = (b, e) => {
  for (const id of list(e, 'tasks')) taskEntry(b, id, e.ts).subtitle ||= 'pisane z wyprzedzeniem'
}

const waiting: Handler = (b, e) => {
  const entry = taskEntry(b, str(e, 'task_id'), e.ts)
  attempt(entry, { ts: e.ts, kind: 'note', status: 'waiting', text: `czeka: ${list(e, 'reasons').join('; ')}` })
}

const requeued: Handler = (b, e) => {
  const entry = taskEntry(b, str(e, 'task_id'), e.ts)
  entry.status = 'waiting'
  const why = str(e, 'by') || str(e, 'blamed') || 'zmiana stanu'
  attempt(entry, { ts: e.ts, kind: 'note', status: 'warn', text: `przywrócone do kolejki (${why})` })
}

const verdict: Handler = (b, e) => {
  if (defenseVerdict(b, e)) return
  const ok = str(e, 'status') === 'PASS'
  const blamed = str(e, 'failed_file') ? ` (winny: ${str(e, 'failed_file')}, ${str(e, 'failed_agent')})` : ''
  const text = ok ? 'weryfikacja przeszła' : `${str(e, 'first_issue')}${blamed}`
  attempt(taskEntry(b, str(e, 'task_id'), e.ts), { ts: e.ts, kind: 'verdict', status: ok ? 'ok' : 'fail', text })
}

const llmCall: Handler = (b, e) => {
  const entry = current(b, e)
  if (entry) {
    recordLlm(entry, e)
    return
  }
  const agent = str(e, 'agent') || 'agent'
  if (!b.orphanCall || !b.orphanCall.llm.agents.includes(agent)) {
    b.orphanCall = push(b, { id: `call:${b.entries.length}`, kind: 'agent', phase: phaseNow(b), ts: e.ts, status: 'running', title: `Wywołanie ${agent}` })
  }
  recordLlm(b.orphanCall, e)
  if (e.event === 'LLM_CALL_END') {
    b.orphanCall.status = e.ok === false ? 'fail' : 'ok'
    b.orphanCall = null
  }
}

// Comes during a call, with its step: it belongs to the entry that holds that call (a task, the review, the defense).
const overflow: Handler = (b, e) => attempt(b.entries.findLast(x => x.steps?.includes(num(e, 'step'))) ?? current(b, e), {
  ts: e.ts, kind: 'note', status: 'warn',
  text: `prompt ~${num(e, 'est_tokens')} tokenów + ${num(e, 'num_predict')} na odpowiedź przekracza okno ${num(e, 'num_ctx')} (${str(e, 'model')}): początek ucięty`,
})

export const taskHandlers: Record<string, Handler> = {
  TASK_WAITING: waiting,
  TASK_REQUEUED: requeued,
  TASKS_WRITTEN_AHEAD: writtenAhead,
  TASK_START: start,
  VERDICT: verdict,
  TASK_DONE: finish('ok'),
  TASK_FAILED: finish('fail'),
  TASK_DEFERRED: finish('waiting'),
  LLM_CALL_START: llmCall,
  LLM_CALL_END: llmCall,
  CONTEXT_OVERFLOW: overflow,
  ANSWERS_AHEAD_USED: note('info', 'note', e => `z wyprzedzenia: ${num(e, 'used')} z ${num(e, 'asked')} odpowiedzi użyte`),
  ANSWER_CUT_OFF: note('fail', 'rejected', e => `odpowiedź ucięta na limicie modelu (${num(e, 'chars')} znaków)`),
  BUILDER_ANSWER_REJECTED: note('fail', 'rejected', e => `odpowiedź odrzucona: ${lastLine(str(e, 'error')).slice(0, 300)}`),
  SPEC_WRITE_REJECTED: note('fail', 'rejected', e => `zapis odrzucony: ${[...list(e, 'violations'), ...list(e, 'refusals')][0] ?? ''}`),
  SPEC_AMENDED: note('ok', 'plan-change', e => `interfejs ${str(e, 'module')} zmieniony: ${str(e, 'reason')}`),
  SPEC_CHANGED: note('ok', 'plan-change', e => `interfejs ${str(e, 'module')} zaktualizowany`),
  SPEC_KEPT: note('info', 'plan-change', e => `interfejs ${str(e, 'module')} zostaje: ${str(e, 'reason')}`),
  SPEC_AMEND_REJECTED: note('warn', 'plan-change', e => `zmiana interfejsu ${str(e, 'module')} odrzucona`),
  SPEC_AMEND_SKIPPED: note('info', 'plan-change', e => `zmiana interfejsu ${str(e, 'module')} pominięta: ${str(e, 'reason')}`),
  TEST_REVIEW: note('info', 'note', e => `przegląd testu ${str(e, 'test')} (${e.changed ? 'zmieniony' : 'bez zmian'})`),
  REPAIR_SAME_ERROR: note('warn', 'note', () => 'ten sam błąd po naprawie — koniec szybkich napraw'),
  REPAIR_RETARGETED: note('info', 'note', e => `naprawa przekierowana do ${str(e, 'agent')} (${str(e, 'target')})`),
  REMEDIATION_SKIPPED: note('info', 'note', e => `planista naprawczy pominięty, winny: ${str(e, 'culprit')}`),
  VERTEX_BUDGET_SPENT: note('fail', 'note', e => `budżet prób wierzchołka ${str(e, 'vertex')} wyczerpany`),
  CODER_TEST_WRITE_SKIPPED: note('warn', 'rejected', e => `pominięto zapis testu przez kodera: ${list(e, 'files').join(', ')}`),
  SIDE_ARTIFACT_SKIPPED: note('info', 'note', e => `pominięto plik poboczny: ${list(e, 'skipped').join(', ')}`),
  OFF_TARGET_WRITE: note('warn', 'note', e => `zapis poza celem zadania: ${list(e, 'files').join(', ')}`),
  CROSS_ROLE_WRITE: note('warn', 'note', e => `zapis pliku innej roli: ${list(e, 'files').join(', ')}`),
  PRODUCER_CHANGE_REVERTED: note('warn', 'rejected', e => `cofnięto zmianę ${str(e, 'file')} psującą eksperyment`),
  UNKNOWN_CITATIONS_DROPPED: note('warn', 'note', e => `usunięto nieznane cytowania: ${list(e, 'dropped').join(', ')}`),
  DATA_PRODUCED: note('ok', 'data', () => 'eksperyment zapisał wyniki'),
  DATA_STALE: note('warn', 'data', () => 'wyniki z nieaktualnego kodu, eksperyment od nowa'),
  DATA_FAILED: note('fail', 'data', e => `eksperyment padł: ${lastLine(str(e, 'error')).slice(0, 300)}`),
}
