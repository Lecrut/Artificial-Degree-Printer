import type { LiveQuestion } from '#shared/types/experiment'

const POLL_MS = 1500

/** The question the live run waits on (`adk/core/human.py`), polled while the page is open, and the author's answer. */
export function useHumanQuestion() {
  const { data: pending } = usePoll<LiveQuestion>('/api/live/question', POLL_MS)
  const sending = ref(false)
  const error = ref<string | null>(null)

  async function answer(choice: string) {
    if (!pending.value) return
    const { task, question } = pending.value
    error.value = null
    sending.value = true
    try {
      await $fetch('/api/live/answer', { method: 'POST', body: { task, id: question.id, choice } })
      pending.value = null
    }
    catch (e) {
      error.value = (e as { statusMessage?: string }).statusMessage ?? String(e)
    }
    finally {
      sending.value = false
    }
  }

  return { question: computed(() => pending.value?.question ?? null), task: computed(() => pending.value?.task ?? null), sending, error, answer }
}
