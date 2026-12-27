import { describe, expect, test } from 'bun:test'
import type { RunEvent } from '../types/run'
import { formatTokens } from './format'
import { summarizeRun, tokensOf, workSeconds } from './summary'

const at = (event: string, minute: number): RunEvent => ({ event, ts: new Date(Date.UTC(2026, 11, 12, 17, minute)).toISOString() } as RunEvent)

describe('tokensOf', () => {
  const start = (step: number) => ({ ...at('LLM_CALL_START', step), step, prompt_chars: 3500 })
  const end = (step: number, more = {}) => ({ ...at('LLM_CALL_END', step), step, ok: true, ...more })

  test('adds counted tokens, estimates calls without a count and leaves out failed ones', () => {
    const counted = [start(1), end(1, { prompt_tokens: 900, completion_tokens: 50 })]
    expect(tokensOf(counted)).toEqual({ tokens: 950, tokensEstimated: false })
    expect(tokensOf([...counted, start(2), end(2, { prompt_tokens: 0 }), start(3), end(3, { ok: false })])).toEqual({ tokens: 1950, tokensEstimated: true })
  })

  test('is unknown, not zero, for a log without prompt sizes', () => {
    expect(tokensOf([at('LLM_CALL_START', 0), end(1)])).toEqual({ tokens: null, tokensEstimated: false })
    expect(formatTokens(null)).toBe('—')
    expect([formatTokens(1_732_036), formatTokens(545_455, true), formatTokens(999_900)]).toEqual(['1,7 mln', '≈ 545 tys.', '1,0 mln'])
  })
})

describe('workSeconds', () => {
  test('counts from the first event to the last when nothing stops', () => {
    expect(workSeconds([at('RUN_START', 0), at('TASK_START', 5), at('TASK_DONE', 30)])).toBe(1800)
  })

  test('leaves out the wait between the end of a run and its resume (01, 13.12)', () => {
    const events = [at('RUN_START', 0), at('RUN_STOPPED', 100), at('RUN_END', 101), at('RUN_RESUMED', 1186), at('TASK_START', 1196)]
    expect(workSeconds(events)).toBe(110 * 60)
  })

  test('leaves out an author pause, the export inside it included', () => {
    const events = [at('RUN_START', 0), at('RUN_PAUSED', 10), at('HUMAN_ASKED', 11), at('RUN_RESUMED', 300), at('TASK_DONE', 320)]
    expect(workSeconds(events)).toBe(30 * 60)
  })

  test('leaves out the gap before a resume after a killed process', () => {
    expect(workSeconds([at('RUN_START', 0), at('TASK_START', 20), at('RUN_RESUMED', 900), at('TASK_DONE', 910)])).toBe(30 * 60)
  })

  test('is null without two events, and summarizeRun uses it', () => {
    expect(workSeconds([at('RUN_START', 0)])).toBeNull()
    expect(summarizeRun('01', [at('RUN_START', 0), at('RUN_PAUSED', 10), at('RUN_RESUMED', 600)]).durationSeconds).toBe(600)
  })
})

describe('parallel', () => {
  test('the agents at once come from the tasks written ahead, 1 without them', () => {
    expect(summarizeRun('01_a', [at('TASK_START', 0)]).parallel).toBe(1)
    expect(summarizeRun('01_a', [at('TASK_START', 0), { ...at('TASKS_WRITTEN_AHEAD', 1), limit: 3 }]).parallel).toBe(3)
  })
})
