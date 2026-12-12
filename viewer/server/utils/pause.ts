import { copyFile, mkdir, readFile, rename, rm, writeFile } from 'node:fs/promises'
import { basename, join } from 'node:path'
import { checkComments } from '#shared/utils/thesisComments'
import { feedbackFile } from './authorFeedback'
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

/** The author's review for the paused run, read when they answer: the comments (`state/author_comments.json`) and
 *  the corrected LaTeX uploaded for the review, the only file of `state/author_import/`. */
export async function saveReview(task: string, raw: unknown, fileId: string | null): Promise<void> {
  await pauseWaiting(task)
  const comments = checkComments(raw)
  if (!comments) throw createError({ statusCode: 400, statusMessage: 'comments must be a list' })
  const path = stateOf(task, 'author_comments.json')
  await writeFile(`${path}.tmp`, JSON.stringify(comments), 'utf-8')
  await rename(`${path}.tmp`, path)
  const folder = stateOf(task, 'author_import')
  await rm(folder, { recursive: true, force: true })
  const file = fileId ? await feedbackFile(fileId) : null
  if (fileId && !file) throw createError({ statusCode: 400, statusMessage: 'The uploaded file is gone; drop it again' })
  if (file) {
    await mkdir(folder, { recursive: true })
    await copyFile(file, join(folder, basename(file)))
  }
}
