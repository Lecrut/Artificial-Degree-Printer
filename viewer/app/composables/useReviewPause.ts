import type { InjectionKey } from 'vue'
import type { HumanQuestion } from '#shared/types/experiment'
import { pinned, reviewNotes } from '#shared/utils/thesisComments'

const message = (e: unknown) => (e as { statusMessage?: string }).statusMessage ?? String(e)

/** The review of the paused run (`key` from `commentsKey`) and its sending: the comments pinned to passages and the
 *  corrected LaTeX go to the harness (`/api/live/review`), the general ones with `notes` become the answer. */
export function usePauseReview(key: MaybeRefOrGetter<string | null>, task: MaybeRefOrGetter<string | null>) {
  const review = useThesisReview(key, () => {
    const t = toValue(task)
    return t ? { source: 'live' as const, ref: 'current', task: t } : null
  })
  const sendError = ref<string | null>(null)

  /** The answer to give the pause (`fallback` when the review has no notes), or null when the review did not go. */
  async function send(notes: string, fallback: string): Promise<string | null> {
    sendError.value = null
    const { comments, file } = review
    const answer = reviewNotes(comments.value, notes) || fallback
    try {
      await $fetch('/api/live/review', { method: 'POST', body: { task: toValue(task), comments: pinned(comments.value), fileId: file.value?.id ?? null } })
    }
    catch (e) {
      sendError.value = message(e)
      return null
    }
    await review.clear()
    return answer
  }

  return { ...review, send, sendError }
}

interface ReviewPause { pending: boolean, error: string | null, request: () => Promise<void> }
const REVIEW_PAUSE: InjectionKey<ReviewPause> = Symbol('review-pause')

/**
 * „Wstrzymaj i nanieś poprawki” of the review bar while the run goes: asks for the pause and, once the run pauses,
 * answers it with the review — the author stays at the thesis. `onPaused` (on every pause) is true when it did so;
 * otherwise the view shows the pause card.
 */
export function provideReviewPause(o: {
  task: Ref<string | null>
  question: Ref<HumanQuestion | null>
  questionTask: Ref<string | null>
  commentsKey: Ref<string | null>
  answer: (choice: string) => Promise<void>
  answerError: Ref<string | null>
}) {
  const { error, request } = usePauseRequest()
  const review = usePauseReview(o.commentsKey, o.questionTask)
  const pending = ref(false)

  async function apply(): Promise<boolean> {
    pending.value = false
    const choice = await review.send('', o.question.value?.options[1] ?? '')
    if (choice === null) {
      error.value = review.sendError.value
      return false
    }
    await o.answer(choice)
    return !o.answerError.value
  }

  async function start() {
    if (o.question.value?.kind === 'pause') {
      await apply()
      return
    }
    if (o.task.value) await request(o.task.value)
    pending.value = !error.value
  }

  provide(REVIEW_PAUSE, reactive({ pending, error, request: start }))
  return { onPaused: () => (pending.value ? apply() : Promise.resolve(false)) }
}

/** The bar's pause, where a live run provides it (`provideReviewPause`); null elsewhere. */
export function useReviewPause(): ReviewPause | null {
  return inject(REVIEW_PAUSE, null)
}
