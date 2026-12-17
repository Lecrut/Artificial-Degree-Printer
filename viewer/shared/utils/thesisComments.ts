import type { ReviewFile, ThesisComment, ThesisReview } from '../types/live'

// The author's review of a thesis (the thesis tab): comments on passages, general comments, changes of the text (by
// hand in the replace mode, or read from the corrected LaTeX, `latexChanges.ts`) and the corrected LaTeX, kept
// as a draft per run until they are sent with a resume (`comments.json`, notes, the file) or with the pause card
// (`state/author_comments.json`, the answer, `state/author_import/`), all read by `adk/orchestration/run/pause.py`.
export const MAX_COMMENTS = 400
export const MAX_COMMENT_CHARS = 4000
export const MAX_PASSAGE_CHARS = 1500
export const MAX_CHANGE_CHARS = 4000
export const FEEDBACK_ID = /^[0-9a-f]{12}$/
export const EMPTY_REVIEW: ThesisReview = { comments: [], file: null }

/** The section a heading of the rendered thesis opens: `3.2` for `3.2 Algorytm` (also `4.2.1 …` → `4.2`), `3` for a
 *  chapter (`Rozdział 3: Metoda`, `Chapter 3`); null for a heading without a number ("Braki i ograniczenia"). */
export function headingSection(level: number, text: string): string | null {
  const trimmed = text.trim()
  if (level >= 3) {
    const section = /^(\d+)\.(\d+)/.exec(trimmed)
    if (section) return `${section[1]}.${section[2]}`
  }
  const chapter = /(\d+)/.exec(trimmed)
  return level <= 2 && chapter ? chapter[1]! : null
}

/** The draft of one run: the task and the moment it started, so a new run of the same task starts without comments. */
export function commentsKey(task: string, started: string | null): string {
  return `${task}__${started ?? 'unknown'}`.replace(/[^\w-]/g, '_')
}

export const COMMENTS_KEY = /^[\w-]{1,200}$/

/** The comments as the server keeps them: a comment each, a section and the passage for one on the text, neither for a
 *  general one; a change has a section, the passage and its replacement (cut to their limits); the rest dropped.
 *  Null when it is not a list. */
export function checkComments(raw: unknown): ThesisComment[] | null {
  if (!Array.isArray(raw)) return null
  return raw.flatMap((item) => {
    const c = item as Partial<ThesisComment> | null
    const section = String(c?.section ?? '').trim()
    const n = c?.occurrence
    const occurrence = Number.isInteger(n) && n! > 0 && n! < MAX_COMMENTS * 100 ? { occurrence: n } : {}
    if (typeof c?.replacement === 'string') {
      const passage = String(c.passage ?? '').replace(/\s+/g, ' ').trim().slice(0, MAX_CHANGE_CHARS)
      if (!/^\d+(?:\.\d+)?$/.test(section) || !passage) return []
      const replacement = c.replacement.replace(/\s+/g, ' ').trim().slice(0, MAX_CHANGE_CHARS)
      const source = c.source === 'latex' || c.source === 'markup' ? { source: c.source } : {}
      return [{ id: String(c.id ?? '') || crypto.randomUUID(), section, passage, ...occurrence, comment: '', replacement, ...source }]
    }
    const comment = String(c?.comment ?? '').trim().slice(0, MAX_COMMENT_CHARS)
    if (!/^(?:\d+(?:\.\d+)?)?$/.test(section) || !comment) return []
    const passage = section ? String(c?.passage ?? '').replace(/\s+/g, ' ').trim().slice(0, MAX_PASSAGE_CHARS) : ''
    return [{ id: String(c?.id ?? '') || crypto.randomUUID(), section, passage, ...(passage ? occurrence : {}), comment }]
  }).slice(0, MAX_COMMENTS)
}

/** The review as the server keeps it; an old draft (a bare list of comments) has no file. Null when unreadable. */
export function checkReview(raw: unknown): ThesisReview | null {
  if (Array.isArray(raw)) return { comments: checkComments(raw) ?? [], file: null }
  const r = raw as Partial<ThesisReview> | null
  const comments = checkComments(r?.comments ?? [])
  if (!r || typeof r !== 'object' || !comments) return null
  const f = r.file as Partial<ReviewFile> | null | undefined
  const file = f && FEEDBACK_ID.test(String(f.id)) ? { id: String(f.id), name: String(f.name ?? ''), size: Number(f.size) || 0 } : null
  return { comments, file }
}

/** Comments on passages, changes of the text (both sent as comments, `pinned`) and general comments (sent as notes,
 *  in their order). */
export const isChange = (c: ThesisComment) => c.replacement !== undefined
export const onText = (comments: readonly ThesisComment[]) => comments.filter(c => c.section && !isChange(c))
export const changes = (comments: readonly ThesisComment[]) => comments.filter(isChange)
export const pinned = (comments: readonly ThesisComment[]) => comments.filter(c => c.section)
export const general = (comments: readonly ThesisComment[]) => comments.filter(c => !c.section)

/** The notes a resume or a pause answer carries: the general comments, then what was typed there. */
export function reviewNotes(comments: readonly ThesisComment[], typed = ''): string {
  return [...general(comments).map(c => c.comment), typed.trim()].filter(Boolean).join('\n\n')
}
