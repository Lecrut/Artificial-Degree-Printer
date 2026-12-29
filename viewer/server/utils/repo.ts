import { execFile } from 'node:child_process'
import { resolve } from 'node:path'
import { promisify } from 'node:util'
import { ablationOf } from '#shared/utils/ablation'
import { EXPERIMENT_NAME } from '#shared/utils/experiment'
import { limiter } from './limit'

const run = promisify(execFile)
// The history asks for hundreds of files at once: a process each, all together, choked the deploy's machine (29.12).
const limited = limiter(16)

/** The repository the viewer reads: the parent of `viewer/` unless ADK_REPO says otherwise. */
export const REPO_ROOT = resolve(process.env.ADK_REPO ?? resolve(process.cwd(), '..'))
export const BENCHMARKS_DIR = 'adk/workspace/benchmarks'
// Experiments pasted in the viewer (`main.py --experiment`): the same layout in a folder of their own.
export const EXPERIMENTS_DIR = 'adk/workspace/experiments'
// The runs of the ablation study (`main.py --ablation`): the same layout again.
export const ABLATION_DIR = 'adk/workspace/ablation'
export const RESULT_DIRS = [BENCHMARKS_DIR, EXPERIMENTS_DIR, ABLATION_DIR]

/** The folder that holds the results of a run, told by the run's name. */
export const resultsDirOf = (task: string) => EXPERIMENT_NAME.test(task) ? EXPERIMENTS_DIR : ablationOf(task) ? ABLATION_DIR : BENCHMARKS_DIR
export const sandboxIn = (dir: string) => `${dir}/_evolved_adk_state`

/** stdout of a git command in the repository, or null when git fails (missing path in a commit). */
export async function git(args: string[]): Promise<string | null> {
  return (await gitBuffer(args))?.toString('utf-8') ?? null
}

/** The same, as bytes (images and PDFs from a commit). */
export async function gitBuffer(args: string[]): Promise<Buffer | null> {
  try {
    const { stdout } = await limited(() => run('git', args, { cwd: REPO_ROOT, maxBuffer: 256 * 1024 * 1024, encoding: 'buffer' }))
    return stdout
  }
  catch {
    return null
  }
}
