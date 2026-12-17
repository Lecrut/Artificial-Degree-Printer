import type { CommitSummary } from '#shared/types/run'
import { changedTasks } from '#shared/utils/historyStats'
import { BENCHMARKS_DIR, EXPERIMENTS_DIR, git } from './repo'
import { loadTaskSummary } from './runBundle'
import { gitSource } from './sources/gitSource'

const summaries = new Map<string, Promise<CommitSummary>>()

interface CommitLine {
  sha: string
  date: string
  message: string
}

/** ADK_HISTORY_REFS (e.g. `HEAD origin/cloud-runs`, the automatic deploy, §13): the branches whose benchmark commits
 *  the history shows, those that exist; unset = the checked-out branch. */
async function historyRefs(): Promise<string[]> {
  const wanted = (process.env.ADK_HISTORY_REFS ?? '').split(/\s+/).filter(Boolean)
  const found = await Promise.all(wanted.map(async ref => ((await git(['rev-parse', '--verify', '--quiet', ref])) ? ref : null)))
  return found.filter((ref): ref is string => !!ref)
}

async function benchmarkCommits(): Promise<CommitLine[]> {
  const out = await git(['log', '--format=%H%x09%aI%x09%s', ...await historyRefs(), '--', BENCHMARKS_DIR, EXPERIMENTS_DIR])
  return (out ?? '').split('\n').filter(Boolean).map((line) => {
    const [sha = '', date = '', ...message] = line.split('\t')
    return { sha, date, message: message.join('\t') }
  })
}

async function summarizeCommit(commit: CommitLine): Promise<CommitSummary> {
  const source = gitSource(commit.sha)
  const tasks = await Promise.all((await source.listTasks()).map(task => loadTaskSummary(source, task)))
  // Against the first parent; the first commit has none (git fails): then every task counts as changed.
  const diff = await git(['diff', '--name-only', `${commit.sha}^1`, commit.sha, '--', BENCHMARKS_DIR, EXPERIMENTS_DIR])
  const changed = diff === null ? undefined : changedTasks(diff.split('\n'))
  return { sha: commit.sha, short: commit.sha.slice(0, 7), date: commit.date, message: commit.message, tasks, changed }
}

/** Every commit that changed the results (benchmarks or own theses), newest first, with the summary of each task it holds. */
export async function listHistory(): Promise<CommitSummary[]> {
  const commits = await benchmarkCommits()
  return Promise.all(commits.map((commit) => {
    if (!summaries.has(commit.sha)) summaries.set(commit.sha, summarizeCommit(commit))
    return summaries.get(commit.sha)!
  }))
}
