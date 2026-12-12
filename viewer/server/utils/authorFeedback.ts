import { randomUUID } from 'node:crypto'
import { mkdir, readdir, rename, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { AuthorFeedback, ResumeFrom } from '#shared/types/live'
import { importExtension, importProblem } from '#shared/utils/authorImport'
import { checkComments, FEEDBACK_ID } from '#shared/utils/thesisComments'
import { REPO_ROOT } from './repo'
import { runSource } from './sources'
import { exportedTex } from './thesisExport'

// „Wznów z poprawkami” (`main.py --author-feedback`): one folder per resume, read by `adk/orchestration/run/pause.py`.
const FEEDBACK_DIR = 'adk/workspace/author_feedback'
const MAX_NOTES = 20000
const folderOf = (id: string) => join(REPO_ROOT, FEEDBACK_DIR, id)

/** The author's edited LaTeX dropped before resuming; its id goes with the launch request. */
export async function saveFeedbackFile(name: string, data: Buffer): Promise<string> {
  const problem = importProblem(name, data.length)
  if (problem) throw createError({ statusCode: 400, statusMessage: `The file cannot be imported (${problem})` })
  const id = randomUUID().replace(/-/g, '').slice(0, 12)
  const folder = folderOf(id)
  await mkdir(folder, { recursive: true })
  const path = join(folder, `import${importExtension(name)}`)
  await writeFile(`${path}.part`, data)
  await rename(`${path}.part`, path)
  return id
}

/** The uploaded file of a feedback id (`import.tex` or `import.zip`), or null. */
export async function feedbackFile(id: string): Promise<string | null> {
  if (!FEEDBACK_ID.test(id)) return null
  const names = await readdir(folderOf(id)).catch(() => [] as string[])
  const name = names.find(n => /^import\.(tex|zip)$/.test(n))
  return name ? join(folderOf(id), name) : null
}

/** The checked feedback of a launch request, or null (no file, notes or comments). 400 for an unknown id or long notes. */
export function parseFeedback(raw: Partial<AuthorFeedback> | null | undefined): AuthorFeedback | null {
  if (!raw) return null
  const id = raw.id ? String(raw.id) : null
  const notes = String(raw.notes ?? '').trim()
  const comments = checkComments(raw.comments ?? []) ?? []
  if ((id && !FEEDBACK_ID.test(id)) || notes.length > MAX_NOTES) throw createError({ statusCode: 400, statusMessage: 'Unknown feedback or notes too long' })
  return id || notes || comments.length ? { id, notes, comments } : null
}

/** The folder `main.py --author-feedback` reads: the file, the notes, the comments, and the LaTeX of the run as the author got it. */
export async function feedbackDir(feedback: AuthorFeedback, from: ResumeFrom, slug: string): Promise<string> {
  const folder = folderOf(feedback.id ?? randomUUID().replace(/-/g, '').slice(0, 12))
  await mkdir(folder, { recursive: true })
  await writeFile(join(folder, 'notes.json'), JSON.stringify(feedback.notes ? [feedback.notes] : []), 'utf-8')
  await writeFile(join(folder, 'comments.json'), JSON.stringify(feedback.comments ?? []), 'utf-8')
  const tex = await exportedTex(runSource(from.source, from.ref), slug)
  if (tex) await writeFile(join(folder, 'exported.tex'), tex)
  return folder
}
