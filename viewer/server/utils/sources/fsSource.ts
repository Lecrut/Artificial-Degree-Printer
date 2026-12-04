import { readdir, readFile } from 'node:fs/promises'
import { join, relative, resolve } from 'node:path'
import type { SourceKind } from '#shared/types/run'
import { EXPERIMENT_NAME } from '#shared/utils/experiment'
import { REPO_ROOT } from '../repo'
import { TASK_NAME, type RunSource } from './types'

/** Runs in folders of the repository: the results on disk or the sandboxes of a running benchmark.
 *  `base` holds the benchmark tasks, `experiments` the experiments pasted in the viewer (told apart by name). */
export function fsSource(kind: SourceKind, base: string, experiments: string): RunSource {
  const root = resolve(REPO_ROOT, base)
  const experimentRoot = resolve(REPO_ROOT, experiments)
  const rootOf = (task: string) => EXPERIMENT_NAME.test(task) ? experimentRoot : root

  function inside(task: string, rel: string): string | null {
    const folder = join(rootOf(task), task)
    const path = resolve(folder, rel)
    return relative(folder, path).startsWith('..') ? null : path
  }

  async function readBytes(task: string, rel: string): Promise<Buffer | null> {
    const path = inside(task, rel)
    return path ? readFile(path).catch(() => null) : null
  }

  async function namesIn(folder: string): Promise<string[]> {
    return (await readdir(folder).catch(() => [] as string[])).filter(name => TASK_NAME.test(name))
  }

  return {
    kind,
    ref: 'current',
    async listTasks() {
      const tasks = (await namesIn(root)).filter(name => !EXPERIMENT_NAME.test(name))
      return [...tasks, ...(await namesIn(experimentRoot)).filter(name => EXPERIMENT_NAME.test(name))].sort()
    },
    readBytes,
    async readText(task, rel) {
      return (await readBytes(task, rel))?.toString('utf-8') ?? null
    },
    async readShared(rel) {
      return readFile(resolve(root, rel), 'utf-8').catch(() => null)
    },
    async listDir(task, rel) {
      const path = inside(task, rel)
      return path ? (await readdir(path).catch(() => [] as string[])).sort() : []
    },
  }
}
