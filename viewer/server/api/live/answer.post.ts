import { TASK_NAME } from '../../utils/sources/types'
import { answerQuestion } from '../../utils/human'

export default defineEventHandler(async (event) => {
  const body = await readBody<{ task?: string, id?: string, choice?: string }>(event)
  const { task, id, choice } = body ?? {}
  if (typeof task !== 'string' || !TASK_NAME.test(task) || typeof id !== 'string' || typeof choice !== 'string') {
    throw createError({ statusCode: 400, statusMessage: 'task, id and choice are required' })
  }
  await answerQuestion(task, id, choice)
  return { ok: true }
})
