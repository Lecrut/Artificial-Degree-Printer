import { saveFeedbackFile } from '../utils/authorFeedback'

/** The author's edited LaTeX (multipart `file`) dropped before „Wznów z poprawkami”; the id goes with the launch. */
export default defineEventHandler(async (event) => {
  const file = (await readMultipartFormData(event))?.find(p => p.name === 'file' && p.filename)
  if (!file?.filename) throw createError({ statusCode: 400, statusMessage: 'file is required' })
  return { id: await saveFeedbackFile(file.filename, file.data), name: file.filename, size: file.data.length }
})
