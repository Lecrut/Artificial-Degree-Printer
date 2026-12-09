import { githubRepo } from '#shared/utils/intake'
import { intakeGithub } from '../../utils/intake'

/** The author's own project as a public GitHub repository (`{url}`): cloned, audited. */
export default defineEventHandler(async (event) => {
  const url = githubRepo(String((await readBody<{ url?: string }>(event))?.url ?? ''))
  if (!url) throw createError({ statusCode: 400, statusMessage: 'Only https://github.com/<owner>/<repo>' })
  return intakeGithub(url)
})
