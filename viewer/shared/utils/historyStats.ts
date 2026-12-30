import type { CommitSummary, TaskSummary } from '../types/run'
import { dayOf } from './audit'
import { EXPERIMENT_NAME } from './experiment'
import { groupOf, groupsOf, variantOf, variantsOf, type RunVariant } from './taskGroups'

export interface HistoryFilter {
  from: string | null
  to: string | null
  /** Task groups (`taskGroups.groupOf`): an ablation run counts to its task. */
  tasks: string[]
  variants: RunVariant[]
  statuses: string[]
}

export type TrendMetric = 'tokens' | 'tasksDone' | 'llmCalls' | 'failedVerdicts' | 'rejectedWrites' | 'durationMinutes'

/** Commits in the date range, each with only the tasks and statuses the filter keeps; empty commits drop out. */
export function filterHistory(commits: CommitSummary[], filter: HistoryFilter): CommitSummary[] {
  return commits
    .filter(c => (!filter.from || dayOf(c.date) >= filter.from) && (!filter.to || dayOf(c.date) <= filter.to))
    .map(c => ({
      ...c,
      tasks: c.tasks.filter(t => (!filter.tasks.length || filter.tasks.includes(groupOf(t.task)))
        && (!filter.variants.length || filter.variants.includes(variantOf(t.task)))
        && (!filter.statuses.length || filter.statuses.includes(t.status))),
    }))
    .filter(c => c.tasks.length)
}

export interface HistoryKpis {
  commits: number
  runs: number
  completed: number
  llmCalls: number
  tokens: number
  tokensEstimated: boolean
  hours: number
}

/** Every run once, newest first: a commit also holds the unchanged results of other tasks, and a run resumed later
 *  comes back in the next commit with its whole log (same start), where only the last state counts. */
export function distinctRuns(commits: CommitSummary[]): { commit: CommitSummary, run: TaskSummary }[] {
  const seen = new Set<string>()
  return commits.flatMap(commit => shownTasks(commit).map(run => ({ commit, run }))).filter(({ run }) => {
    if (!run.started) return true
    const key = `${run.task} ${run.started}`
    return !seen.has(key) && !!seen.add(key)
  })
}

export function historyKpis(commits: CommitSummary[]): HistoryKpis {
  const runs = distinctRuns(commits).map(r => r.run)
  return {
    commits: commits.length,
    runs: runs.length,
    completed: runs.filter(t => t.status === 'COMPLETED').length,
    llmCalls: runs.reduce((sum, t) => sum + t.llmCalls, 0),
    tokens: runs.reduce((sum, t) => sum + (t.tokens ?? 0), 0),
    tokensEstimated: runs.some(t => t.tokensEstimated),
    hours: runs.reduce((sum, t) => sum + (t.durationSeconds ?? 0), 0) / 3600,
  }
}

function value(t: TaskSummary, metric: TrendMetric): number | null {
  const found = metric === 'durationMinutes' ? t.durationSeconds && t.durationSeconds / 60 : t[metric]
  return found === null ? null : Math.round(found * 10) / 10
}

/** One run on the trend: its value (null = the log does not know it), and enough to name it on hover and to open it. */
export interface TrendPoint {
  label: string
  task: string
  /** An own thesis, not a benchmark. */
  own: boolean
  value: number | null
  estimated: boolean
  date: string
  message: string
  sha: string
  short: string
  status: string
}

/** The metric of every run of a task group (of every run at all without one), oldest first. */
export function trend(commits: CommitSummary[], task: string | null, metric: TrendMetric): TrendPoint[] {
  const oldestFirst = distinctRuns(commits).sort((a, b) => Date.parse(a.commit.date) - Date.parse(b.commit.date))
  return oldestFirst.filter(({ run }) => !task || groupOf(run.task) === task).map(({ commit: c, run }) => ({
    label: dayOf(c.date).slice(5),
    task: run.task,
    own: EXPERIMENT_NAME.test(run.task),
    value: value(run, metric),
    estimated: metric === 'tokens' && run.tokensEstimated,
    date: c.date,
    message: c.message,
    sha: c.sha,
    short: c.short,
    status: run.status,
  }))
}

export function statusesOf(commits: CommitSummary[]): string[] {
  return [...new Set(commits.flatMap(c => c.tasks.map(t => t.status)))].sort()
}

export function tasksOf(commits: CommitSummary[]): string[] {
  return groupsOf(commits.flatMap(c => c.tasks.map(t => t.task)))
}

export function runVariantsOf(commits: CommitSummary[]): RunVariant[] {
  return variantsOf(commits.flatMap(c => c.tasks.map(t => t.task)))
}

const TASK_PATH = /^adk\/workspace\/(?:benchmarks|experiments|ablation)\/(?:_evolved_adk_state\/)?([^/]+)\//

/** The tasks a commit touched, from the paths `git diff --name-only` gives (a task's sandbox state counts too). */
export function changedTasks(paths: string[]): string[] {
  return [...new Set(paths.map(path => TASK_PATH.exec(path)?.[1]).filter((task): task is string => !!task))]
}

/** The tasks a history card shows: only those the commit changed, so an unchanged rerun of yesterday stays out. */
export function shownTasks(commit: CommitSummary): TaskSummary[] {
  return commit.changed ? commit.tasks.filter(t => commit.changed!.includes(t.task)) : commit.tasks
}
