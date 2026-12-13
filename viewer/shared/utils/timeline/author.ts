import { list, str } from '../events'
import { line, phaseNow, push, type Handler } from './builder'

// The author's review taken in (`run/pause.py`, `run/author_requests.py`, 13.12): what came in, what the harness did
// itself (a new title), and a request that two runs of its task did not carry out — visible, not lost in a re-plan.

type Review = { id?: string, section?: string, passage?: string, comment?: string, replacement?: string }

const quoted = (text: string | undefined) => `„${(text ?? '').slice(0, 160)}”`

const taken: Handler = (b, e) => {
  const comments = (Array.isArray(e.comments) ? e.comments : []) as Review[]
  const changes = (Array.isArray(e.changes) ? e.changes : []) as Review[]
  const notes = list(e, 'notes')
  push(b, {
    id: `author:${b.entries.length}`, kind: 'review', phase: phaseNow(b), ts: e.ts, status: 'info',
    title: 'Uwagi autora przyjęte', subtitle: `${comments.length} komentarzy · ${changes.length} zmian tekstu · ${notes.length} uwag ogólnych`,
    details: [
      ...comments.map(c => line(`komentarz ${c.id ?? ''} · ${c.section ?? ''}`, `${quoted(c.passage)}: ${c.comment ?? ''}`, 'info')),
      ...changes.map(c => line(`zmiana ${c.id ?? ''} · ${c.section ?? ''}`, `${quoted(c.passage)} → ${quoted(c.replacement)}`, 'info')),
      ...notes.map(n => line('uwaga ogólna', n, 'info')),
    ],
  })
}

export const authorHandlers: Record<string, Handler> = {
  AUTHOR_FEEDBACK_TAKEN: taken,
  AUTHOR_NOTES_UNPLACED: (b, e) => {
    push(b, {
      id: `author:unplaced:${b.entries.length}`, kind: 'review', phase: phaseNow(b), ts: e.ts, status: 'warn',
      title: 'Uwagi autora bez miejsca: trafią do recenzji końcowej', details: list(e, 'notes').map(n => line('uwaga', n, 'warn')),
    })
  },
  AUTHOR_GUIDANCE_KEPT: (b, e) => {
    push(b, {
      id: `author:guidance:${b.entries.length}`, kind: 'review', phase: phaseNow(b), ts: e.ts, status: 'ok',
      title: 'Wskazówki autora na całą pracę: dopisane do tematu', details: list(e, 'guidance').map(g => line('wskazówka', g, 'ok')),
    })
  },
  SECTION_RENAMED: (b, e) => {
    push(b, {
      id: `author:rename:${b.entries.length}`, kind: 'review', phase: phaseNow(b), ts: e.ts, status: 'ok',
      title: `Tytuł ${str(e, 'part')} zmieniony: ${str(e, 'old')} → ${str(e, 'title')}`,
    })
  },
  SECTION_RENAME_REFUSED: (b, e) => {
    push(b, {
      id: `author:rename:${b.entries.length}`, kind: 'review', phase: phaseNow(b), ts: e.ts, status: 'fail',
      title: `Nie zmieniono tytułu ${str(e, 'part')} na „${str(e, 'title')}”`, subtitle: str(e, 'reason'),
    })
  },
  AUTHOR_TASK_RETRIED: (b, e) => {
    push(b, {
      id: `author:retry:${b.entries.length}`, kind: 'review', phase: phaseNow(b), ts: e.ts, status: 'warn',
      title: `Prośba autora ponowiona: ${str(e, 'task_id')} → ${str(e, 'again')}`, details: list(e, 'issues').map(i => line('dlaczego', i, 'warn')),
    })
  },
  AUTHOR_REQUEST_NOT_APPLIED: (b, e) => {
    push(b, {
      id: `author:lost:${b.entries.length}`, kind: 'review', phase: phaseNow(b), ts: e.ts, status: 'fail',
      title: `Prośba autora nienaniesiona (${str(e, 'task_id')})`, subtitle: str(e, 'node'),
      details: list(e, 'issues').map(i => line('dlaczego', i, 'fail')),
    })
  },
}
