import { readFile } from 'node:fs/promises'
import type { ThesisComment } from '#shared/types/live'
import { latexChanges } from '#shared/utils/latexChanges'
import { checkComments } from '#shared/utils/thesisComments'
import { feedbackFile } from './authorFeedback'
import { exportedThesis } from './pause'
import { exportedTex } from './thesisExport'
import { texOfZip } from './unzip'
import type { RunSource } from './sources/types'

// The corrected LaTeX dropped in the review, read into changes of the text against the LaTeX the author was given.

/** The changes of the uploaded file `fileId`: against the export of the pause (a paused live run), else the run's LaTeX. */
export async function changesOfLatex(source: RunSource, task: string, fileId: string): Promise<ThesisComment[]> {
  const path = await feedbackFile(fileId)
  if (!path) throw createError({ statusCode: 400, statusMessage: 'The uploaded file is gone; drop it again' })
  const raw = await readFile(path)
  const edited = path.endsWith('.zip') ? texOfZip(raw) : raw.toString('utf-8')
  if (edited === null) throw createError({ statusCode: 400, statusMessage: 'The zip has no thesis.tex' })
  const paused = source.kind === 'live' ? await exportedThesis(task).then(texOfZip).catch(() => null) : null
  const exported = paused ?? (await exportedTex(source, task))?.toString('utf-8')
  if (!exported) throw createError({ statusCode: 404, statusMessage: 'This run has no LaTeX of its thesis to compare with' })
  return checkComments(latexChanges(exported, edited)) ?? []
}
