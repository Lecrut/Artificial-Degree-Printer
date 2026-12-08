import { describe, expect, it } from 'bun:test'
import type { RunEvent } from '../../types/run'
import { buildTimeline } from './index'

const at = (ts: string, event: string, fields: Record<string, unknown> = {}): RunEvent => ({ ts, event, ...fields })

describe('buildTimeline: a prompt over the window', () => {
  it('is noted in the entry that holds its call: a task, or the defense outside a task', () => {
    const overflow = { model: 'qwen', est_tokens: 40000, num_predict: 8192, num_ctx: 32768 }
    const { entries } = buildTimeline([
      at('1', 'TASK_START', { task_id: 'T1' }),
      at('2', 'CONTEXT_OVERFLOW', { ...overflow, step: 3 }),
      at('3', 'TASK_DONE', { task_id: 'T1' }),
      at('4', 'LLM_CALL_START', { agent: 'redteam_critic_guard', task_id: null, step: 7 }),
      at('5', 'CONTEXT_OVERFLOW', { ...overflow, step: 7 }),
      at('6', 'LLM_CALL_END', { agent: 'redteam_critic_guard', task_id: null, elapsed_s: 9, step: 7 }),
    ])
    expect(entries.map(e => e.attempts.at(-1)?.status)).toEqual(['warn', 'warn'])
    expect(entries[1]!.attempts[0]!.text).toContain('przekracza okno 32768 (qwen)')
  })
})
