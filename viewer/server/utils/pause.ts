import { mkdir, readFile, rename, rm, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { importExtension, importProblem } from '#shared/utils/authorImport'
import { liveQuestion } from './human'
import { launchStatus } from './launcher'
import { liveTask, sandboxOf } from './live'

// The file channel of `adk/orchestration/run/pause.py` in the running sandbox.
const stateOf = (task: string, ...parts: string[]) => join(sandboxOf(task), task, 'state', ...parts)

async function running(task: string): Promise<void> {
  if (!launchStatus().running || task !== await liveTask()) {
    throw createError({ statusCode: 409, statusMessage: 'This run is not running: it cannot be paused' })
  }
}

async function pauseWaiting(task: string): Promise<void> {
  const live = await liveQuestion()
  if (live?.task !== task || live.question.kind !== 'pause') {
    throw createError({ statusCode: 409, statusMessage: 'The run is not paused' })
  }
}

/** „Eksportuj i wstrzymaj”: the harness pauses after the task it works on, exports the thesis and asks. */
export async function requestPause(task: string): Promise<void> {
  await running(task)
  const path = stateOf(task, 'pause_request.json')
  await writeFile(`${path}.tmp`, JSON.stringify({ at: new Date().toISOString() }), 'utf-8')
  await rename(`${path}.tmp`, path)
}

/** The thesis the paused run exported (`praca.zip`). */
export async function exportedThesis(task: string): Promise<Buffer> {
  await pauseWaiting(task)
  const zip = await readFile(stateOf(task, 'export', 'praca.zip')).catch(() => null)
  if (!zip) throw createError({ statusCode: 404, statusMessage: 'The run has no thesis to export yet' })
  return zip
}

/** The author's edited LaTeX (`.tex` or the zip), the only file of `state/author_import/`; read when they answer. */
export async function saveImport(task: string, name: string, data: Buffer): Promise<void> {
  await pauseWaiting(task)
  const problem = importProblem(name, data.length)
  if (problem) throw createError({ statusCode: 400, statusMessage: `The file cannot be imported (${problem})` })
  const folder = stateOf(task, 'author_import')
  await rm(folder, { recursive: true, force: true })
  await mkdir(folder, { recursive: true })
  const path = join(folder, `import${importExtension(name)}`)
  await writeFile(`${path}.part`, data)
  await rename(`${path}.part`, path)
}

/** The dropped file taken back before the answer. */
export async function removeImport(task: string): Promise<void> {
  await pauseWaiting(task)
  await rm(stateOf(task, 'author_import'), { recursive: true, force: true })
}
