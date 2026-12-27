import { BENCHMARKS_DIR, git, gitBuffer, RESULT_DIRS, resultsDirOf } from '../repo'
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

/** The results as a commit recorded them: the benchmark tasks, the theses pasted in the viewer (experiments) and the
 *  runs of the ablation study, told apart by name as on disk, so a day's commit shows all of them. */
export function gitSource(sha: string): RunSource {
  const taskPath = (task: string, rel: string) => `${resultsDirOf(task)}/${task}/${rel}`.replace(/\/+$/, '')
  return {
    kind: 'git',
    ref: sha,
    async listTasks() {
      const names = await Promise.all(RESULT_DIRS.map(async dir => (await listTree(sha, dir)).filter(name => TASK_NAME.test(name) && resultsDirOf(name) === dir)))
      return names.flat()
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
