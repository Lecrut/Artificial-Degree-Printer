import { existsSync, readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { describe, expect, it } from 'bun:test'
import { parseJsonl } from '../shared/utils/events'
import { buildTimeline } from '../shared/utils/timeline'

const run01 = fileURLToPath(new URL('../../adk/workspace/benchmarks/01_rl_tictactoe/logs/events.jsonl', import.meta.url))
const run02 = fileURLToPath(new URL('../../adk/workspace/benchmarks/02_ml_anomaly_detection/logs/events.jsonl', import.meta.url))

function verifyNoDroppedAgentsOrCalls(path: string): void {
  const events = parseJsonl(readFileSync(path, 'utf-8'))
  const { entries, phases } = buildTimeline(events)
  expect(phases.map(p => p.id)).toEqual(['planning', 'building', 'repairs', 'replans', 'defense', 'end'])
  const expectedCalls = events.filter(e => e.event === 'LLM_CALL_END').length
  const totalCalls = entries.reduce((sum, e) => sum + e.llm.calls, 0)
  expect(totalCalls).toBe(expectedCalls)

  const eventAgents = new Set(events.filter(e => e.event.startsWith('LLM_CALL_') && typeof e.agent === 'string').map(e => String(e.agent)))
  const timelineAgents = new Set(entries.flatMap(e => e.llm.agents))
  expect([...eventAgents].sort()).toEqual([...timelineAgents].filter(a => eventAgents.has(a)).sort())

  const timelineSteps = new Set(entries.flatMap(e => e.steps ?? []))
  for (const end of events.filter(e => e.event === 'LLM_CALL_END' && typeof e.step === 'number' && Number(e.step) > 0)) {
    expect(timelineSteps.has(Number(end.step))).toBe(true)
  }
}

describe('buildTimeline on real runs', () => {
  it.skipIf(!existsSync(run01))('reads the last run of task 01 without dropping any call or agent', () => {
    const events = parseJsonl(readFileSync(run01, 'utf-8'))
    const { entries } = buildTimeline(events)
    const checks = entries.filter(e => e.title.startsWith('Weryfikacja planu'))
    const planners = entries.filter(e => e.title === 'Plan początkowy' || e.title.startsWith('Poprawka planu'))
    const tasks = entries.filter(e => e.kind === 'task')
    const started = new Set(events.filter(e => e.event === 'TASK_START').map(e => e.task_id))
    expect(checks.length).toBe(events.filter(e => e.event === 'PLAN_CHECKED').length)
    expect(planners.length).toBe(events.filter(e => e.event === 'LLM_CALL_START' && e.agent === 'task_planner' && !e.task_id).length)
    if (planners.length) expect(planners[0]!.title).toBe('Plan początkowy')
    expect(entries.filter(e => e.title === 'Plan złożony').length).toBe(events.filter(e => e.event === 'PLAN_FUSED').length)
    expect([...started].every(id => tasks.some(t => t.title === id))).toBe(true)
    expect(entries.filter(e => e.kind === 'queue').length).toBe(events.filter(e => e.event === 'QUEUE_REBUILT').length)
    verifyNoDroppedAgentsOrCalls(run01)
  })

  it.skipIf(!existsSync(run02))('accounts for all Gate 3 auditors, thesis reviews, redesigns and evolution on task 02', () => {
    verifyNoDroppedAgentsOrCalls(run02)
    const events = parseJsonl(readFileSync(run02, 'utf-8'))
    const { entries } = buildTimeline(events)
    const reviews = entries.filter(e => e.title.startsWith('Recenzja pracy'))
    expect(reviews.length).toBe(events.filter(e => e.event === 'THESIS_REVIEWED').length)
  })
})
