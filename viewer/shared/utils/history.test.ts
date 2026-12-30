import { describe, expect, it } from 'bun:test'
import type { CommitSummary, TaskSummary } from '../types/run'
import { entriesForCommit, parseAudit } from './audit'
import { changelogDays } from './changelogDays'
import { changedTasks, distinctRuns, filterHistory, historyKpis, shownTasks, tasksOf, trend } from './historyStats'
import type { RunVariant } from './taskGroups'

const AUDIT = [
  '# Audyt VII — 2026-11-17: przebieg na żywo', 'wstęp',
  '## §VIII.1. Diagnoza', 'plan niewykonalny',
  '## §VIII.2. Realizacja (2026-11-18)', 'zrobione',
  '# Bez daty', '## brak', 'nic',
].join('\n')

const task = (name: string, status: string, done: number): TaskSummary => ({
  task: name, status, title: null, started: null, ended: null, durationSeconds: 3600, tasksTotal: 10, tasksDone: done,
  llmCalls: 100, tokens: 1_200_000, tokensEstimated: false, failedVerdicts: 1, rejectedWrites: 0, planVersions: 1, replans: 0,
})
const commit = (sha: string, date: string, tasks: TaskSummary[]): CommitSummary => ({ sha, short: sha, date, message: sha, tasks })
const HISTORY = [
  commit('c', '2026-11-18T20:00:00+01:00', [task('01_rl', 'COMPLETED', 9), task('02_ml', 'CRASHED', 0)]),
  commit('b', '2026-11-17T20:00:00+01:00', [task('01_rl', 'COMPLETED_WITH_GAPS', 5)]),
  commit('a', '2026-11-10T20:00:00+01:00', [task('01_rl', 'COMPLETED', 3)]),
]

describe('audit and history', () => {
  it('dates audit sections from their heading or their chapter, and drops undated ones', () => {
    const entries = parseAudit(AUDIT)
    expect(entries.map(e => [e.title.slice(0, 10), e.date, e.level])).toEqual([
      ['Audyt VII ', '2026-11-17', 1], ['§VIII.1. D', '2026-11-17', 2], ['§VIII.2. R', '2026-11-18', 2],
    ])
    expect(entries[2]!.body).toBe('zrobione')
    expect(entriesForCommit(entries, '2026-11-18T21:00:00+01:00', '2026-11-17T21:00:00+01:00').map(e => e.date)).toEqual(['2026-11-18'])
  })

  it('filters commits by dates, tasks and statuses and sums them up', () => {
    const recent = filterHistory(HISTORY, { from: '2026-11-17', to: null, tasks: ['01_rl'], variants: [], statuses: [] })
    expect(recent.map(c => c.sha)).toEqual(['c', 'b'])
    expect(recent.every(c => c.tasks.every(t => t.task === '01_rl'))).toBe(true)
    expect(historyKpis(recent)).toEqual({ commits: 2, runs: 2, completed: 1, llmCalls: 200, tokens: 2_400_000, tokensEstimated: false, hours: 2 })
    expect(filterHistory(HISTORY, { from: null, to: null, tasks: [], variants: [], statuses: ['CRASHED'] }).map(c => c.sha)).toEqual(['c'])
  })

  it('counts ablation runs to their task, and picks them out by variant', () => {
    const study = [commit('d', '2026-12-28T20:00:00+01:00', [task('01_rl', 'COMPLETED', 1), task('01_rl__evo_r1', 'COMPLETED', 2), task('02_ml__h_r1', 'COMPLETED', 3)])]
    const names = (tasks: string[], variants: RunVariant[]) => filterHistory(study, { from: null, to: null, tasks, variants, statuses: [] }).flatMap(c => c.tasks.map(t => t.task))
    expect(tasksOf(study)).toEqual(['01_rl', '02_ml'])
    expect(names(['01_rl'], [])).toEqual(['01_rl', '01_rl__evo_r1'])
    expect(names([], ['h', 'evo'])).toEqual(['01_rl__evo_r1', '02_ml__h_r1'])
    expect(trend(study, '01_rl', 'tasksDone').map(p => p.value)).toEqual([1, 2])
  })

  it('draws a task trend oldest first and groups the changelog by day', () => {
    expect(trend(HISTORY, '01_rl', 'tasksDone').map(p => ({ label: p.label, value: p.value }))).toEqual([{ label: '11-10', value: 3 }, { label: '11-17', value: 5 }, { label: '11-18', value: 9 }])
    expect(trend(HISTORY, '01_rl', 'tasksDone')[0]).toHaveProperty('sha')
    const days = changelogDays({ entries: parseAudit(AUDIT), commits: [] }, 'zrobione')
    expect(days.map(d => [d.day, d.entries.length])).toEqual([['2026-11-18', 1]])
  })

  it('shows every run once without a task: copies in later commits and a resumed run do not count again', () => {
    const run = (name: string, started: string, done: number) => ({ ...task(name, 'COMPLETED', done), started })
    const own = '2026-12-17_praca'
    const commits = [
      { ...commit('c', '2026-12-18T20:00:00+01:00', [run('01_rl', 'd1', 5), run('02_ml', 'd2', 4), { ...run(own, 'd3', 1), tokens: null }]), changed: ['01_rl', own] },
      { ...commit('b', '2026-12-17T20:00:00+01:00', [run('01_rl', 'd1', 3), run('02_ml', 'd2', 4)]), changed: ['01_rl', '02_ml'] },
    ]
    expect(distinctRuns(commits).map(r => [r.commit.sha, r.run.task])).toEqual([['c', '01_rl'], ['c', own], ['b', '02_ml']])
    expect(historyKpis(commits)).toMatchObject({ runs: 3, tokens: 2_400_000 })
    expect(trend(commits, null, 'tokens').map(p => [p.task, p.own, p.value])).toEqual([['02_ml', false, 1_200_000], ['01_rl', false, 1_200_000], [own, true, null]])
  })

  it('shows on a card only the tasks the commit changed (17.12: one rerun, three unchanged)', () => {
    const changed = changedTasks([
      'adk/workspace/benchmarks/01_rl/logs/events.jsonl',
      'adk/workspace/benchmarks/_evolved_adk_state/02_ml/workspace/core.py',
      'adk/workspace/ablation/03_g__evo_r1/logs/events.jsonl',
      'adk/workspace/benchmarks/benchmark_summary.json',
      '',
    ])
    expect(changed).toEqual(['01_rl', '02_ml', '03_g__evo_r1'])
    expect(shownTasks({ ...HISTORY[0]!, changed: ['02_ml'] }).map(t => t.task)).toEqual(['02_ml'])
    expect(shownTasks(HISTORY[0]!).map(t => t.task)).toEqual(['01_rl', '02_ml'])
  })
})
