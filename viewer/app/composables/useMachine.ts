import type { MachineState } from '#shared/types/machine'
import { machinePhase } from '#shared/utils/machine'
import { gatewayFetch } from '~/utils/cloud/session'
import { visibleInterval } from '~/utils/visibleInterval'

const POLL_MS = 5000

async function failure(res: Response): Promise<string> {
  const body = await res.json().catch(() => ({})) as { statusMessage?: string }
  return body.statusMessage ?? `${res.status} ${res.statusText}`
}

/** The cloud VM through the gateway (ARCHITECTURE.md §13a): its phase, read every few seconds while the tab is visible, and start / stop. */
export function useMachine() {
  const gateway = useRuntimeConfig().public.gateway
  const state = ref<MachineState | null>(null)
  const busy = ref(false)
  const error = ref<string | null>(null)
  const phase = computed(() => machinePhase(state.value))

  async function read() {
    try {
      const res = await gatewayFetch(gateway, '/vm')
      if (res.ok) state.value = await res.json() as MachineState
      else error.value = await failure(res)
    }
    catch (e) {
      error.value = String(e)
    }
  }

  async function act(what: 'start' | 'stop') {
    busy.value = true
    error.value = null
    const res = await gatewayFetch(gateway, `/vm/${what}`, { method: 'POST' }).catch(e => String(e))
    if (typeof res === 'string') error.value = res
    else if (!res.ok) error.value = await failure(res)
    await read()
    busy.value = false
  }

  let stop: (() => void) | undefined
  onMounted(() => {
    void read()
    stop = visibleInterval(() => void read(), POLL_MS)
  })
  onBeforeUnmount(() => stop?.())

  return { state, phase, busy, error, start: () => act('start'), stop: () => act('stop') }
}
