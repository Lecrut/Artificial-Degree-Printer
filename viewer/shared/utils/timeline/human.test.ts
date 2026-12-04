import { describe, expect, it } from 'bun:test'
import type { RunEvent } from '../../types/run'
import { buildTimeline } from './index'

const at = (ts: string, event: string, fields: Record<string, unknown> = {}): RunEvent => ({ ts, event, ...fields })

describe('buildTimeline: the author in the loop', () => {
  it('shows the author in the loop: the question with its options, then the choice', () => {
    const { entries } = buildTimeline([
      at('1', 'HUMAN_ASKED', { id: 'q1', asked_by: 'topic_interviewer', question: 'Baseline?', options: ['random', 'heuristic'] }),
      at('2', 'HUMAN_ANSWERED', { id: 'q1', asked_by: 'topic_interviewer', question: 'Baseline?', choice: 'heuristic' }),
    ])
    expect(entries.map(e => [e.kind, e.status, e.title])).toEqual([
      ['plan', 'waiting', 'Pytanie do autora: Baseline?'],
      ['plan', 'ok', 'Autor wybrał: heuristic'],
    ])
    expect(entries[0]!.details?.map(d => d.text)).toEqual(['random', 'heuristic'])
  })
})
