import { describe, expect, it } from 'bun:test'
import type { RunEvent } from '../../types/run'
import { openCall, openCalls, runParallel } from '../live'
import { buildTimeline } from './index'

const at = (ts: string, event: string, fields: Record<string, unknown> = {}): RunEvent => ({ ts, event, ...fields })
const events = [
  at('1', 'TASKS_WRITTEN_AHEAD', { tasks: ['T6'], beside: 'T5', limit: 3 }),
  at('2', 'TASK_START', { task_id: 'T5', node: 'thesis.md#ch1', agent: 'seed_writer' }),
  at('3', 'LLM_CALL_START', { step: 1, agent: 'seed_writer', task_id: 'T5' }),
  at('3', 'LLM_CALL_START', { step: 2, agent: 'seed_writer', task_id: 'T6' }),
  at('4', 'LLM_CALL_END', { step: 2, agent: 'seed_writer', task_id: 'T6', elapsed_s: 7 }),
  at('5', 'LLM_CALL_END', { step: 1, agent: 'seed_writer', task_id: 'T5', elapsed_s: 9 }),
  at('6', 'TASK_DONE', { task_id: 'T5' }),
  at('7', 'TASK_START', { task_id: 'T6', node: 'thesis.md#ch2', agent: 'seed_writer' }),
  at('8', 'ANSWERS_AHEAD_USED', { task_id: 'T6', used: 1, asked: 1 }),
  at('9', 'TASK_DONE', { task_id: 'T6' }),
]

describe('agents side by side', () => {
  it('a call written ahead counts for its own task, not for the one that runs beside it', () => {
    const tasks = buildTimeline(events).entries.filter(e => e.kind === 'task')
    expect(Object.fromEntries(tasks.map(t => [t.title, [t.status, t.llm.calls, t.llm.seconds, t.steps]]))).toEqual({
      T5: ['ok', 1, 9, [1]], T6: ['ok', 1, 7, [2]],
    })
    expect(tasks.find(t => t.title === 'T6')!.attempts.map(a => a.text)).toEqual(['z wyprzedzenia: 1 z 1 odpowiedzi użyte'])
  })

  it('shows every open call, and the limit to finish a stopped run with', () => {
    expect(openCalls(events.slice(0, 4)).map(c => c.taskId)).toEqual(['T6', 'T5'])
    expect(openCall(events.slice(0, 5))?.taskId).toBe('T5')
    expect([runParallel(events), runParallel([])]).toEqual([3, 1])
  })
})
