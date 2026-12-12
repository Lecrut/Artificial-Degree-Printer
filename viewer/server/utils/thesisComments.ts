import { mkdir, readFile, rename, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { ThesisReview } from '#shared/types/live'
import { checkReview, COMMENTS_KEY, EMPTY_REVIEW } from '#shared/utils/thesisComments'
import { REPO_ROOT } from './repo'

// The author's review of the thesis tab (comments, the corrected LaTeX), kept on disk until it is sent: one file per
// run (`commentsKey`).
const DRAFTS_DIR = 'adk/workspace/author_feedback/drafts'

function draftPath(key: string): string {
  if (!COMMENTS_KEY.test(key)) throw createError({ statusCode: 400, statusMessage: 'Unknown review key' })
  return join(REPO_ROOT, DRAFTS_DIR, `${key}.json`)
}

export async function readDraft(key: string): Promise<ThesisReview> {
  const text = await readFile(draftPath(key), 'utf-8').catch(() => '')
  try {
    return (text && checkReview(JSON.parse(text))) || EMPTY_REVIEW
  }
  catch {
    return EMPTY_REVIEW
  }
}

/** The review as sent, checked; an empty one clears the draft. */
export async function writeDraft(key: string, raw: unknown): Promise<ThesisReview> {
  const review = checkReview(raw)
  if (!review) throw createError({ statusCode: 400, statusMessage: 'A review is { comments, file }' })
  const path = draftPath(key)
  await mkdir(join(REPO_ROOT, DRAFTS_DIR), { recursive: true })
  await writeFile(`${path}.tmp`, JSON.stringify(review, null, 2), 'utf-8')
  await rename(`${path}.tmp`, path)
  return review
}
