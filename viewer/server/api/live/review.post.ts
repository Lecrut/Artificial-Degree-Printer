import { TASK_NAME } from '../../utils/sources/types'
import { saveReview } from '../../utils/pause'

/** The author's review given to the paused run just before they answer the pause card: comments and the LaTeX. */
export default defineEventHandler(async (event) => {
  const { task, comments, fileId } = (await readBody<{ task?: string, comments?: unknown, fileId?: string | null }>(event)) ?? {}
  if (typeof task !== 'string' || !TASK_NAME.test(task)) throw createError({ statusCode: 400, statusMessage: 'task is required' })
  await saveReview(task, comments ?? [], fileId ?? null)
  return { ok: true }
})
