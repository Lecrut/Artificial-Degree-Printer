import { TASK_NAME } from '../../utils/sources/types'
import { saveImport } from '../../utils/pause'

/** The author's edited LaTeX (multipart: `task`, `file`), dropped on the pause card. */
export default defineEventHandler(async (event) => {
  const parts = (await readMultipartFormData(event)) ?? []
  const task = parts.find(p => p.name === 'task')?.data.toString('utf-8')
  const file = parts.find(p => p.name === 'file' && p.filename)
  if (!task || !TASK_NAME.test(task) || !file?.filename) throw createError({ statusCode: 400, statusMessage: 'task and file are required' })
  await saveImport(task, file.filename, file.data)
  return { ok: true, name: file.filename, size: file.data.length }
})
