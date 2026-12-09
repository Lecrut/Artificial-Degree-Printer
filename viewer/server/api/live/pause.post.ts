import { TASK_NAME } from '../../utils/sources/types'
import { requestPause } from '../../utils/pause'

export default defineEventHandler(async (event) => {
  const { task } = (await readBody<{ task?: string }>(event)) ?? {}
  if (typeof task !== 'string' || !TASK_NAME.test(task)) throw createError({ statusCode: 400, statusMessage: 'task is required' })
  await requestPause(task)
  return { ok: true }
})
