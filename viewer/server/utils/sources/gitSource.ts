import { lruCache } from '../lru'
import { BENCHMARKS_DIR, git, gitBuffer, RESULT_DIRS, resultsDirOf } from '../repo'
import { TASK_NAME, type RunSource } from './types'

// A commit never changes: what was read from it last is kept.
const files = lruCache<Buffer | null>(64)

function read(sha: string, path: string): Promise<Buffer | null> {
  const key = `${sha}:${path}`
  return files(key, () => gitBuffer(['show', key]))
}

async function listTree(sha: string, path: string): Promise<string[]> {
  const out = await git(['ls-tree', '--name-only', `${sha}:${path}`])
  return out ? out.split('\n').filter(Boolean).sort() : []
}

/** Every run a commit holds → the git tree of its folder. The same tree in two commits = the very same run, so it is
 *  read and packed once (`history.ts`, `scripts/snapshot.ts`). */
export async function runTrees(sha: string): Promise<Map<string, string>> {
  const found = await Promise.all(RESULT_DIRS.map(async (dir) => {
    const lines = ((await git(['ls-tree', '-d', `${sha}:${dir}`])) ?? '').split('\n').filter(Boolean)
    return lines.map((line): [string, string] => [line.split('\t')[1]!, line.split(/\s/)[2]!])
      .filter(([name]) => TASK_NAME.test(name) && resultsDirOf(name) === dir).sort(([a], [b]) => a.localeCompare(b))
  }))
  return new Map(found.flat())
}

/** The results as a commit recorded them: the benchmark tasks, the theses pasted in the viewer (experiments) and the
 *  runs of the ablation study, told apart by name as on disk, so a day's commit shows all of them. */
export function gitSource(sha: string): RunSource {
  const taskPath = (task: string, rel: string) => `${resultsDirOf(task)}/${task}/${rel}`.replace(/\/+$/, '')
  return {
    kind: 'git',
    ref: sha,
    listTasks: async () => [...(await runTrees(sha)).keys()],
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
