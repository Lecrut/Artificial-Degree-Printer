import type { LiveQuestion } from '#shared/types/experiment'

const POLL_MS = 1500

/** The question the live run waits on (`adk/core/human.py`), polled while the page is open, and the author's answer. */
export function useHumanQuestion() {
  const pending = ref<LiveQuestion | null>(null)
  const sending = ref(false)
  const error = ref<string | null>(null)

  async function refresh() {
    pending.value = (await $fetch<LiveQuestion | null>('/api/live/question').catch(() => pending.value)) ?? null
  }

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

  let timer: ReturnType<typeof setInterval> | undefined
  onMounted(() => {
    void refresh()
    timer = setInterval(refresh, POLL_MS)
  })
  onBeforeUnmount(() => clearInterval(timer))

  return { question: computed(() => pending.value?.question ?? null), sending, error, answer }
}
