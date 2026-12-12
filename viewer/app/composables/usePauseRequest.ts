/** „Eksportuj i wstrzymaj”: asked once; the run pauses after the task it works on. */
export function usePauseRequest() {
  const requested = ref(false)
  const error = ref<string | null>(null)

  async function request(task: string) {
    error.value = null
    try {
      await $fetch('/api/live/pause', { method: 'POST', body: { task } })
      requested.value = true
    }
    catch (e) {
      error.value = (e as { statusMessage?: string }).statusMessage ?? String(e)
    }
  }

  return { requested, error, request }
}
