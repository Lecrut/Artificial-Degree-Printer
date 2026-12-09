import { sourceFromParams, taskFromParams } from '../../../../../utils/params'
import { thesisZip } from '../../../../../utils/thesisExport'

/** The run's thesis as LaTeX (`<task>_praca.zip`): to edit and give back with „Wznów z poprawkami”. */
export default defineEventHandler(async (event) => {
  const task = taskFromParams(event)
  const zip = await thesisZip(sourceFromParams(event), task)
  if (!zip) throw createError({ statusCode: 404, statusMessage: 'This run has no LaTeX of its thesis yet' })
  setResponseHeaders(event, { 'content-type': 'application/zip', 'content-disposition': `attachment; filename="${task}_praca.zip"` })
  return Buffer.from(zip)
})
