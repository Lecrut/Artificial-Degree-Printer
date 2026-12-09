import { describe, expect, test } from 'bun:test'
import type { RunEvent } from '../types/run'
import { acceptedAnswer, composeAnswer, humanExchanges } from './human'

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

describe('acceptedAnswer', () => {
  test('takes an option always and own words only where the question allows them', () => {
    expect(acceptedAnswer({ options: ['Zatwierdzam', 'Mam uwagi'] }, 'Mam uwagi')).toBe('Mam uwagi')
    expect(acceptedAnswer({ options: ['a', 'b'] }, 'coś innego')).toBeNull()
    expect(acceptedAnswer({ options: ['a', 'b'], free_text: true }, '  dodaj rozdział  ')).toBe('dodaj rozdział')
    expect(acceptedAnswer({ options: [], free_text: true }, '   ')).toBeNull()
  })
})

describe('several options', () => {
  const metrics = { options: ['wygrane', 'remisy', 'przegrane'], multiple: true }
  test('the ticked options go in their order, then the own words', () => {
    expect(composeAnswer(metrics.options, ['przegrane', 'wygrane'], '')).toBe('wygrane; przegrane')
    expect(composeAnswer(metrics.options, ['remisy'], '  i czas gry ')).toBe('remisy; i czas gry')
    expect(composeAnswer(metrics.options, [], '')).toBe('')
  })
  test('the harness takes several ticked options only where the question allows them', () => {
    expect(acceptedAnswer(metrics, 'wygrane; przegrane')).toBe('wygrane; przegrane')
    expect(acceptedAnswer(metrics, 'wygrane; coś')).toBeNull()
    expect(acceptedAnswer({ options: metrics.options }, 'wygrane; przegrane')).toBeNull()
  })
})
