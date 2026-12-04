import { describe, expect, test } from 'bun:test'
import type { RunEvent } from '../types/run'
import { humanExchanges } from './human'

const at = (ts: string, event: string, fields: Record<string, unknown> = {}): RunEvent => ({ ts, event, ...fields })

describe('humanExchanges', () => {
  test('pairs each question with its answer, newest first; an open question has no choice', () => {
    const exchanges = humanExchanges([
      at('1', 'HUMAN_ASKED', { id: 'a', asked_by: 'topic_interviewer', question: 'Baseline?', options: ['random', 'heuristic'] }),
      at('2', 'TASK_START', { task_id: 'T1' }),
      at('3', 'HUMAN_ANSWERED', { id: 'a', choice: 'heuristic' }),
      at('4', 'HUMAN_ASKED', { id: 'b', asked_by: 'GATE_1_OUTLINE_APPROVAL', question: 'Approve?', options: ['yes', 'no'] }),
    ])
    expect(exchanges.map(x => [x.id, x.askedBy, x.choice, x.answeredAt])).toEqual([
      ['b', 'GATE_1_OUTLINE_APPROVAL', null, null],
      ['a', 'topic_interviewer', 'heuristic', '3'],
    ])
    expect(exchanges[1]!.options).toEqual(['random', 'heuristic'])
  })

  test('an answer without its question is ignored', () => {
    expect(humanExchanges([at('1', 'HUMAN_ANSWERED', { id: 'x', choice: 'y' })])).toEqual([])
  })
})
