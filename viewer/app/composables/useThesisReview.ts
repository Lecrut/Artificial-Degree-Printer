import type { ThesisComment, ThesisReview } from '#shared/types/live'
import type { RunRef } from '#shared/types/run'
import { importProblem, type ImportProblem } from '#shared/utils/authorImport'
import { EMPTY_REVIEW } from '#shared/utils/thesisComments'
import { runApi } from '~/utils/runUrls'

const message = (e: unknown) => (e as { statusMessage?: string }).statusMessage ?? String(e)
const byHand = (comments: readonly ThesisComment[]) => comments.filter(c => !c.source)

/** The review as stored: with a `key` a draft on the server (`/api/review/<key>`) shared by every component of that
 *  run; without one, or with no server (the static snapshot), only in this component. A change shows at once; the drafts go to the
 *  server one after another, so the last one stays. */
function useReviewDraft(key: MaybeRefOrGetter<string | null>) {
  const drafts = useState<Record<string, ThesisReview>>('thesis-reviews', () => ({}))
  const local = ref<ThesisReview>(EMPTY_REVIEW)
  const hasServer = useHasServer()
  const current = () => (!hasServer ? null : toValue(key))
  const review = computed(() => {
    const k = current()
    return k ? drafts.value[k] ?? EMPTY_REVIEW : local.value
  })
  const error = ref<string | null>(null)
  let queue = Promise.resolve()

  watch(current, async (k) => {
    if (k && !(k in drafts.value)) drafts.value[k] = await $fetch<ThesisReview>(`/api/review/${k}`).catch(() => EMPTY_REVIEW)
  }, { immediate: true })

  function save(next: ThesisReview): Promise<void> {
    const k = current()
    error.value = null
    if (!k) {
      local.value = next
      return Promise.resolve()
    }
    drafts.value[k] = next
    queue = queue.then(() => $fetch(`/api/review/${k}`, { method: 'PUT', body: next })).then(() => {}, (e) => {
      error.value = message(e)
    })
    return queue
  }

  return { review, error, save }
}

/**
 * The author's review of one run (`key` from `commentsKey`): comments on passages, general comments, changes of the
 * text and the corrected LaTeX (uploaded on drop, `POST /api/feedback`; with the run `at`, read into changes of the
 * text, which replace those of an earlier file), until a resume or the pause card sends it.
 */
export function useThesisReview(key: MaybeRefOrGetter<string | null>, at?: MaybeRefOrGetter<RunRef | null>) {
  const { review, error, save } = useReviewDraft(key)
  const uploading = ref(false)
  const problem = ref<ImportProblem | null>(null)
  const withComments = (comments: ThesisComment[]) => save({ ...review.value, comments })

  async function upload(picked: File) {
    problem.value = importProblem(picked.name, picked.size)
    error.value = null
    if (problem.value) return
    const form = new FormData()
    form.append('file', picked)
    uploading.value = true
    try {
      const { id } = await $fetch<{ id: string }>('/api/feedback', { method: 'POST', body: form })
      const run = toValue(at)
      const read = run ? await $fetch<ThesisComment[]>(`${runApi(run)}/latex-changes`, { method: 'POST', body: { file: id } }) : []
      await save({ comments: [...byHand(review.value.comments), ...read], file: { id, name: picked.name, size: picked.size } })
    }
    catch (e) {
      error.value = message(e)
    }
    uploading.value = false
  }

  return {
    comments: computed(() => review.value.comments),
    file: computed(() => review.value.file),
    error,
    uploading,
    problem,
    add: (c: Omit<ThesisComment, 'id'>) => withComments([...review.value.comments, { ...c, id: crypto.randomUUID() }]),
    update: (id: string, patch: Partial<Pick<ThesisComment, 'comment' | 'replacement'>>) =>
      withComments(review.value.comments.map(c => (c.id === id ? { ...c, ...patch } : c))),
    remove: (id: string) => withComments(review.value.comments.filter(c => c.id !== id)),
    upload,
    removeFile: () => save({ comments: byHand(review.value.comments), file: null }),
    clear: () => save(EMPTY_REVIEW),
  }
}
