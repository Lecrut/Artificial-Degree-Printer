import { TASK_NAME } from '../../utils/sources/types'
import { removeImport } from '../../utils/pause'

export default defineEventHandler(async (event) => {
  const task = getQuery(event).task
  if (typeof task !== 'string' || !TASK_NAME.test(task)) throw createError({ statusCode: 400, statusMessage: 'task is required' })
  await removeImport(task)
  return { ok: true }
})
