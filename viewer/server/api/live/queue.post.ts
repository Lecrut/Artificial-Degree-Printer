import type { QueueEdit } from '#shared/types/live'
import { TASK_NAME } from '../../utils/sources/types'
import { writeQueueEdit } from '../../utils/queueEdits'

export default defineEventHandler(async (event) => {
  const body = await readBody<Partial<QueueEdit> & { task?: string }>(event)
  const { task, ...edit } = body ?? {}
  if (typeof task !== 'string' || !TASK_NAME.test(task)) throw createError({ statusCode: 400, statusMessage: 'task is required' })
  return { id: await writeQueueEdit(task, edit) }
})
