import type { FinishedRun, LaunchRequest, RunQueueState } from '#shared/types/live'
import { splitRuns } from '#shared/utils/launch'

const POLL_MS = 2000

/** The viewer's run queue (`/api/launch/queue`): runs started one after another, polled while the page is open. */
export function useRunQueue() {
  const state = ref<RunQueueState | null>(null)
  const error = ref<string | null>(null)

  async function refresh() {
    state.value = await $fetch<RunQueueState>('/api/launch/queue').catch(() => state.value)
  }

  async function call(method: 'POST' | 'PATCH', body: object, query: Record<string, string> = {}): Promise<boolean> {
    error.value = null
    try {
      state.value = await $fetch<RunQueueState>('/api/launch/queue', { method, body, query })
      return true
    }
    catch (e) {
      error.value = (e as { statusMessage?: string }).statusMessage ?? String(e)
      return false
    }
  }

  let timer: ReturnType<typeof setInterval> | undefined
  onMounted(() => {
    void refresh()
    timer = setInterval(refresh, POLL_MS)
  })
  onBeforeUnmount(() => clearInterval(timer))

  return {
    state,
    error,
    // One item per suite task, added in order; stops at the first refused one (its error is shown).
    enqueue: async (request: LaunchRequest) => {
      for (const run of splitRuns(request)) if (!await call('POST', run)) return false
      return true
    },
    move: (id: string, move: -1 | 1) => call('PATCH', { id, move }),
    remove: (id: string) => call('PATCH', { id, remove: true }),
    setPaused: (paused: boolean) => call('PATCH', { paused }),
    clearFinished: () => call('PATCH', { clearFinished: true }),
    // A stopped benchmark task goes on from where it stopped (its live sandbox), first in the queue, and the queue runs again.
    finish: async (run: FinishedRun | LaunchRequest) => {
      const resume = { ...('request' in run ? run.request : run), resume: { source: 'live' as const, ref: 'current' } }
      return await call('POST', resume, { first: '1' }) && call('PATCH', { paused: false })
    },
  }
}
