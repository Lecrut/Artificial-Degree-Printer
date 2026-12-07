import { describe, expect, it } from 'bun:test'
import type { RunEvent } from '../../types/run'
import { buildTimeline } from './index'

const at = (ts: string, event: string, fields: Record<string, unknown> = {}): RunEvent => ({ ts, event, ...fields })

describe('the defense and the review since §LX', () => {
  it('shows the defense by its verdict and the red team inside the review round (§LX)', () => {
    const { entries } = buildTimeline([
      at('1', 'TASK_START', { task_id: 'T18', node: 'thesis.md#ch5', agent: 'seed_writer' }),
      at('2', 'VERDICT', { task_id: 'T18', status: 'PASS' }),
      at('2', 'TASK_DONE', { task_id: 'T18' }),
      at('3', 'VERDICT', { task_id: 'T18', status: 'FAIL', defense: true, findings: ['TYPED_PROJECT_NUMBER [thesis.md, Chapter 5]'] }),
      at('3', 'FINDINGS_ROUTED', { generation: 1, modules: [], chapters: ['thesis.md#ch5'], task_ids: [] }),
      at('4', 'VERDICT', { task_id: 'T18', status: 'PASS', defense: true }),
      at('5', 'LLM_CALL_END', { step: 54, task_id: null, agent: 'thesis_reviewer', elapsed_s: 15 }),
      at('5', 'LLM_CALL_END', { step: 55, task_id: null, agent: 'redteam_critic_guard', elapsed_s: 5 }),
      at('5', 'THESIS_REVIEWED', { round: 1, accepted: true, findings: [] }),
    ])
    const [t18, gate1, routed, gate2, review1] = entries
    expect(t18!.attempts).toHaveLength(1)
    expect(gate1).toMatchObject({ kind: 'review', status: 'fail', title: 'Obrona końcowa (Gate 3 #1)' })
    expect(routed).toMatchObject({ kind: 'queue', title: 'Uwagi obrony rozesłane (pokolenie 1)' })
    expect(routed!.details).toEqual([{ label: 'rozdział → pisarz', text: 'thesis.md#ch5', status: 'info' }])
    expect(gate2).toMatchObject({ kind: 'review', status: 'ok', title: 'Obrona końcowa (Gate 3 #2)' })
    expect(review1).toMatchObject({ status: 'ok', llm: { calls: 2, seconds: 20, agents: ['thesis_reviewer', 'redteam_critic_guard'] } })
  })
})
