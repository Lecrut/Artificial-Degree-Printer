import type { RunEvent } from '../../types/run'
import type { EntryKind, EntryStatus, PhaseId } from '../../types/timeline'
import { list, num, str } from '../events'
import { line, phaseNow, push, type Handler } from './builder'

function entry(kind: EntryKind, status: EntryStatus, title: (e: RunEvent) => string, phase?: PhaseId): Handler {
  return (b, e) => {
    push(b, { id: `${kind}:${b.entries.length}`, kind, phase: phase ?? phaseNow(b), ts: e.ts, status, title: title(e) })
  }
}

const graphBuilt: Handler = (b, e) => {
  b.graphBuilt = true
  push(b, {
    id: 'graph:built', kind: 'graph', phase: 'planning', ts: e.ts, status: 'ok', title: 'Hipergraf zbudowany',
    subtitle: `${num(e, 'vertices')} wierzchołków · ${num(e, 'edges')} worków`,
    details: list(e, 'problems').map(t => line('problem', t, 'warn')),
  })
}

const queueRebuilt: Handler = (b, e) => {
  push(b, {
    id: `queue:${num(e, 'generation')}`, kind: 'queue', phase: 'repairs', ts: e.ts, status: 'warn',
    title: `Nowa kolejka z audytu (${num(e, 'generation')})`,
    details: list(e, 'task_ids').map(t => line('zadanie', t)),
  })
}

// §LX (6.12): the findings of a failed defense go to the failed modules and the chapters, no queue of their own.
const findingsRouted: Handler = (b, e) => {
  push(b, {
    id: `routed:${num(e, 'generation')}`, kind: 'queue', phase: 'repairs', ts: e.ts, status: 'warn',
    title: `Uwagi obrony rozesłane (pokolenie ${num(e, 'generation')})`,
    details: [
      ...list(e, 'modules').map(m => line('moduł → przeplanowanie', m, 'warn')),
      ...list(e, 'chapters').map(c => line('rozdział → pisarz', c, 'info')),
      ...list(e, 'task_ids').map(t => line('zadanie', t)),
    ],
  })
}

const replanned: Handler = (b, e) => {
  push(b, {
    id: `replan:${num(e, 'round')}`, kind: 'replan', phase: 'replans', ts: e.ts, status: 'warn',
    title: `Przeplanowanie ${num(e, 'round')}`,
    subtitle: `nieudane: ${list(e, 'failed').join(', ')}`,
    details: [
      ...list(e, 'tasks').map(t => line('nowe zadanie', t, 'info')),
      ...list(e, 'interfaces_changed').map(t => line('interfejs', t, 'ok')),
      ...list(e, 'dropped').map(t => line('odrzucone', t, 'warn')),
      ...list(e, 'gaps').map(t => line('luka', t, 'fail')),
    ],
  })
}

const resumed: Handler = (b, e) => {
  b.graphBuilt = true
  push(b, {
    id: `resumed:${b.entries.length}`, kind: 'graph', phase: 'building', ts: e.ts, status: 'info',
    title: 'Wznowiono przebieg ze stanu', subtitle: str(e, 'from'),
    details: [line('zweryfikowane (pomijane)', list(e, 'verified').join(', ') || '—', 'ok')],
  })
}

const runEnd: Handler = (b, e) => {
  const status = str(e, 'status') || str(e, 'reason')
  const ok = status === 'COMPLETED'
  push(b, {
    id: `end:${b.entries.length}`, kind: 'end', phase: 'end', ts: e.ts, status: ok ? 'ok' : 'fail',
    title: status || 'Koniec', details: list(e, 'gaps').map(t => line('luka', t, 'warn')),
  })
}

// The author in the loop (an experiment, `adk/core/human.py`): the interviewer's questions belong to the plan, gates to the defense.
const humanKind = (e: RunEvent): EntryKind => str(e, 'asked_by') === 'topic_interviewer' ? 'plan' : 'review'

const humanAsked: Handler = (b, e) => {
  push(b, {
    id: `human-asked:${str(e, 'id')}`, kind: humanKind(e), phase: phaseNow(b), ts: e.ts, status: 'waiting',
    title: `Pytanie do autora: ${str(e, 'question')}`, subtitle: `pyta ${str(e, 'asked_by')}`,
    details: list(e, 'options').map(t => line('opcja', t)),
  })
}

const humanAnswered: Handler = (b, e) => {
  push(b, {
    id: `human-answered:${str(e, 'id')}`, kind: humanKind(e), phase: phaseNow(b), ts: e.ts, status: 'ok',
    title: `Autor wybrał: ${str(e, 'choice')}`, subtitle: str(e, 'question'),
  })
}

// The author's edit of the live queue (`adk/core/queue_edits.py`), applied between two tasks or refused with a reason.
const QUEUE_OPS: Record<string, string> = { remove: 'usunął', first: 'przesunął na początek', add: 'dodał prośbę' }

const queueEdited: Handler = (b, e) => {
  const ok = e.accepted === true
  push(b, {
    id: `queue-edit:${str(e, 'id')}`, kind: 'queue', phase: phaseNow(b), ts: e.ts, status: ok ? 'info' : 'warn',
    title: `Autor ${QUEUE_OPS[str(e, 'op')] ?? str(e, 'op')}${str(e, 'task_id') ? ` ${str(e, 'task_id')}` : ''}`,
    subtitle: ok ? undefined : `odrzucone: ${str(e, 'reason')}`,
  })
}

export const miscHandlers: Record<string, Handler> = {
  QUEUE_EDITED: queueEdited,
  HUMAN_ASKED: humanAsked,
  HUMAN_ANSWERED: humanAnswered,
  H_BUILT: graphBuilt,
  H_EXTENDED: entry('graph', 'info', e => `Hipergraf rozszerzony: ${JSON.stringify(e.helpers ?? e.tests ?? e.imports ?? '')}`),
  RUN_RESUMED: resumed,
  TASKS_CARRIED: entry('queue', 'info', e => `Przeniesiono zadania ze stanu (${num(e, 'kept') || list(e, 'tasks').length})`, 'building'),
  QUEUE_REBUILT: queueRebuilt, // runs before §LX
  FINDINGS_ROUTED: findingsRouted,
  REPLANNED: replanned,
  RUN_STOPPED: entry('end', 'fail', e => `Zatrzymanie: ${str(e, 'reason')}`, 'end'),
  RUN_END: runEnd,
}
