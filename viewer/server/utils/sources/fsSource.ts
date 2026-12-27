import { readdir, readFile } from 'node:fs/promises'
import { join, relative, resolve } from 'node:path'
import type { SourceKind } from '#shared/types/run'
import { BENCHMARKS_DIR, REPO_ROOT, RESULT_DIRS, resultsDirOf, sandboxIn } from '../repo'
import { TASK_NAME, type RunSource } from './types'

/** Runs in folders of the repository: the results on disk or (`live`) the sandboxes of running tasks. Benchmark tasks,
 *  own theses and runs of the ablation study have a folder each, told apart by name. */
export function fsSource(kind: SourceKind): RunSource {
  const rootAt = (dir: string) => resolve(REPO_ROOT, kind === 'live' ? sandboxIn(dir) : dir)
  const rootOf = (task: string) => rootAt(resultsDirOf(task))

  function inside(task: string, rel: string): string | null {
    const folder = join(rootOf(task), task)
    const path = resolve(folder, rel)
    return relative(folder, path).startsWith('..') ? null : path
  }

  async function readBytes(task: string, rel: string): Promise<Buffer | null> {
    const path = inside(task, rel)
    return path ? readFile(path).catch(() => null) : null
  }

  async function namesIn(dir: string): Promise<string[]> {
    return (await readdir(rootAt(dir)).catch(() => [] as string[])).filter(name => TASK_NAME.test(name) && resultsDirOf(name) === dir)
  }

  return {
    kind,
    ref: 'current',
    async listTasks() {
      return (await Promise.all(RESULT_DIRS.map(namesIn))).flat().sort()
    },
    readBytes,
    async readText(task, rel) {
      return (await readBytes(task, rel))?.toString('utf-8') ?? null
    },
    async readShared(rel) {
      return readFile(resolve(rootAt(BENCHMARKS_DIR), rel), 'utf-8').catch(() => null)
    },
    async listDir(task, rel) {
      const path = inside(task, rel)
      return path ? (await readdir(path).catch(() => [] as string[])).sort() : []
    },
  }
}
