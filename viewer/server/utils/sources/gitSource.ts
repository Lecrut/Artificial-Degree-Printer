import { EXPERIMENT_NAME } from '#shared/utils/experiment'
import { BENCHMARKS_DIR, EXPERIMENTS_DIR, git, gitBuffer } from '../repo'
import { TASK_NAME, type RunSource } from './types'

// A commit never changes: whatever was read from it is kept.
const cache = new Map<string, Promise<Buffer | null>>()

function read(sha: string, path: string): Promise<Buffer | null> {
  const key = `${sha}:${path}`
  if (!cache.has(key)) cache.set(key, gitBuffer(['show', key]))
  return cache.get(key)!
}

async function listTree(sha: string, path: string): Promise<string[]> {
  const out = await git(['ls-tree', '--name-only', `${sha}:${path}`])
  return out ? out.split('\n').filter(Boolean).sort() : []
}

/** The results as a commit recorded them: the benchmark tasks and the theses pasted in the viewer (experiments, told
 *  apart by name as on disk), so a day's commit shows both. */
export function gitSource(sha: string): RunSource {
  const rootOf = (task: string) => (EXPERIMENT_NAME.test(task) ? EXPERIMENTS_DIR : BENCHMARKS_DIR)
  const taskPath = (task: string, rel: string) => `${rootOf(task)}/${task}/${rel}`.replace(/\/+$/, '')
  return {
    kind: 'git',
    ref: sha,
    async listTasks() {
      const tasks = (await listTree(sha, BENCHMARKS_DIR)).filter(name => TASK_NAME.test(name) && !EXPERIMENT_NAME.test(name))
      const own = (await listTree(sha, EXPERIMENTS_DIR)).filter(name => EXPERIMENT_NAME.test(name))
      return [...tasks, ...own]
    },
    readBytes: (task, rel) => read(sha, taskPath(task, rel)),
    async readText(task, rel) {
      return (await read(sha, taskPath(task, rel)))?.toString('utf-8') ?? null
    },
    listDir: (task, rel) => listTree(sha, taskPath(task, rel)),
    async readShared(rel) {
      return (await read(sha, `${BENCHMARKS_DIR}/${rel}`))?.toString('utf-8') ?? null
    },
  }
}
