import { TASK_NAME } from '../../utils/sources/types'
import { exportedThesis } from '../../utils/pause'

/** The paused run's thesis as LaTeX (`praca.zip`), downloaded as `<task>_praca.zip`. */
export default defineEventHandler(async (event) => {
  const task = getQuery(event).task
  if (typeof task !== 'string' || !TASK_NAME.test(task)) throw createError({ statusCode: 400, statusMessage: 'task is required' })
  const zip = await exportedThesis(task)
  setResponseHeaders(event, { 'content-type': 'application/zip', 'content-disposition': `attachment; filename="${task}_praca.zip"` })
  return zip
})
