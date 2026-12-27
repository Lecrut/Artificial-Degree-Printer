import type { OwnThesis } from '#shared/types/experiment'
import type { LaunchRequest, LaunchStatus } from '#shared/types/live'

const POLL_MS = 1500

/** The benchmark started from the viewer: its status and console, polled while the page is open. */
export function useLauncher() {
  const { data: status } = usePoll<LaunchStatus>('/api/launch', POLL_MS)
  const error = ref<string | null>(null)
  const request = reactive<LaunchRequest>({ tasks: ['1'], provider: useProviders().fallback, template: null, askHuman: false, parallel: 1, ablations: [], repeats: 1 })

  // `thesis`: an own thesis instead of the chosen suite tasks.
  async function call(method: 'POST' | 'DELETE', thesis: OwnThesis | null = null) {
    error.value = null
    try {
      status.value = await $fetch<LaunchStatus>('/api/launch', { method, body: method === 'POST' ? { ...request, thesis } : undefined })
    }
    catch (e) {
      error.value = (e as { statusMessage?: string }).statusMessage ?? String(e)
    }
  }

  return { status, error, request, start: (thesis: OwnThesis | null = null) => call('POST', thesis), stop: () => call('DELETE') }
}
