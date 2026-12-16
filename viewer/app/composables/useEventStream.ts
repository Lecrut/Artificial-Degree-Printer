import { gatewayUrl } from '#shared/utils/machine'
import { idToken } from '~/utils/cloud/session'

const RETRY_MS = 3000

/** Where the stream comes from: the viewer server, or deployed, the cloud gateway with the author's token (§13a). */
function useStreamAddress() {
  const config = useRuntimeConfig().public
  return async (url: string) => (config.deployed && config.gateway ? gatewayUrl(config.gateway, url, await idToken()) : url)
}

/**
 * A server-sent event stream that stays connected: the browser retries a dropped stream by itself,
 * but gives up after an error status (an expired token too) — then this retries every few seconds.
 */
export function useEventStream<T>(url: string, onMessage: (message: T) => void) {
  const connected = ref(false)
  const failed = ref(false)
  const address = useStreamAddress()
  let source: EventSource | null = null
  let retry: ReturnType<typeof setTimeout> | undefined
  let closed = false

  async function connect() {
    clearTimeout(retry)
    source?.close()
    const target = await address(url)
    if (closed) return
    source = new EventSource(target)
    source.onopen = () => {
      connected.value = true
      failed.value = false
    }
    source.onerror = () => {
      connected.value = false
      failed.value = true
      if (source?.readyState === EventSource.CLOSED) retry = setTimeout(connect, RETRY_MS)
    }
    source.onmessage = message => onMessage(JSON.parse(message.data) as T)
  }
  onMounted(connect)
  onBeforeUnmount(() => {
    closed = true
    clearTimeout(retry)
    source?.close()
  })

  return { connected, failed, reconnect: connect }
}
