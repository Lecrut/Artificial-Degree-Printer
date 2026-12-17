import { execFile } from 'node:child_process'
import { promisify } from 'node:util'
import type { SaveResult } from '#shared/types/machine'
import { saveMessage } from '#shared/utils/machine'
import { REPO_ROOT } from '../utils/repo'

const run = promisify(execFile)
const TIMEOUT_MS = 180_000

// „Zapisz wyniki” on the cloud VM (ARCHITECTURE.md §13a): the same commit + push to `cloud-runs` as at shutdown,
// with git's own output, so a failed push is seen at once. Locally results go into the author's own commits.
// The commit name is the author's (`message`), passed to git as one argument, never through a shell.
export default defineEventHandler(async (event): Promise<SaveResult> => {
  if (process.env.ADK_CLOUD !== '1') throw createError({ statusCode: 409, statusMessage: 'Zapis wyników działa tylko na maszynie w chmurze.' })
  const message = saveMessage((await readBody<{ message?: unknown }>(event).catch(() => null))?.message)
  if (!message) throw createError({ statusCode: 400, statusMessage: 'Podaj nazwę commita (jedna linia, do 200 znaków).' })
  try {
    const { stdout } = await run('bash', ['scripts/cloud/save_results.sh', message], { cwd: REPO_ROOT, timeout: TIMEOUT_MS })
    return { ok: true, output: stdout.trim() }
  }
  catch (e) {
    const failed = e as { stdout?: string, stderr?: string, message: string }
    return { ok: false, output: `${failed.stdout ?? ''}${failed.stderr ?? ''}`.trim() || failed.message }
  }
})
