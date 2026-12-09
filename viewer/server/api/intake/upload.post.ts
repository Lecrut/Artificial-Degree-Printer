import { intakeUpload } from '../../utils/intake'

/** The author's own project dropped on the launch panel (multipart `file`, a zip or many files), audited. */
export default defineEventHandler(async (event) => {
  const parts = (await readMultipartFormData(event))?.filter(part => part.name === 'file') ?? []
  return intakeUpload(parts)
})
