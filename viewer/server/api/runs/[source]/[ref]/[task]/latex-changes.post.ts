import { FEEDBACK_ID } from '#shared/utils/thesisComments'
import { changesOfLatex } from '../../../../../utils/latexChanges'
import { sourceFromParams, taskFromParams } from '../../../../../utils/params'

/** The corrected LaTeX uploaded for the review (`{ file }`, the id of `POST /api/feedback`) as changes of the text. */
export default defineEventHandler(async (event) => {
  const { file } = (await readBody<{ file?: string }>(event)) ?? {}
  if (typeof file !== 'string' || !FEEDBACK_ID.test(file)) throw createError({ statusCode: 400, statusMessage: 'file is required' })
  return await changesOfLatex(sourceFromParams(event), taskFromParams(event), file)
})
