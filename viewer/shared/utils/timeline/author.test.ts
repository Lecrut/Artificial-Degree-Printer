import { describe, expect, it } from 'bun:test'
import type { RunEvent } from '../../types/run'
import { buildTimeline } from './index'

const at = (ts: string, event: string, fields: Record<string, unknown> = {}): RunEvent => ({ ts, event, ...fields })

describe('buildTimeline: the author\'s review', () => {
  it('shows what was taken in, a new title, a retried request and one not applied', () => {
    const { entries } = buildTimeline([
      at('1', 'AUTHOR_FEEDBACK_TAKEN', {
        notes: ['całościowo'], comments: [{ id: 'C2', section: '1.4', passage: '1.4 Układ pracy', comment: 'metodologia' }],
        changes: [{ id: 'Z1', section: '4.1', passage: 'wizualizuje', replacement: 'przedstawia' }],
      }),
      at('2', 'SECTION_RENAMED', { part: '1.4', old: 'Układ pracy', title: 'Metodologia' }),
      at('3', 'AUTHOR_TASK_RETRIED', { task_id: 'P1_1', again: 'P1_1_AGAIN', issues: ['cut off'] }),
      at('4', 'AUTHOR_REQUEST_NOT_APPLIED', { task_id: 'P1_1_AGAIN', node: 'thesis.md#ch1', issues: ['still'] }),
    ])
    expect(entries.map(e => [e.status, e.title])).toEqual([
      ['info', 'Uwagi autora przyjęte'],
      ['ok', 'Tytuł 1.4 zmieniony: Układ pracy → Metodologia'],
      ['warn', 'Prośba autora ponowiona: P1_1 → P1_1_AGAIN'],
      ['fail', 'Prośba autora nienaniesiona (P1_1_AGAIN)'],
    ])
    expect(entries[0]!.subtitle).toBe('1 komentarzy · 1 zmian tekstu · 1 uwag ogólnych')
    expect(entries[0]!.details.map(d => d.label)).toEqual(['komentarz C2 · 1.4', 'zmiana Z1 · 4.1', 'uwaga ogólna'])
  })

  it('shows the author\'s guidance kept for the whole thesis', () => {
    const { entries } = buildTimeline([at('1', 'AUTHOR_GUIDANCE_KEPT', { guidance: ['tak ma być wszędzie wpisane'] })])
    expect(entries.map(e => [e.status, e.title])).toEqual([['ok', 'Wskazówki autora na całą pracę: dopisane do tematu']])
    expect(entries[0]!.details.map(d => d.text)).toEqual(['tak ma być wszędzie wpisane'])
  })
})
