import type { MachinePhase, MachineState } from '../types/machine'

const STARTING = new Set(['PROVISIONING', 'STAGING', 'REPAIRING'])
const STOPPING = new Set(['STOPPING', 'SUSPENDING'])

/** What the author can do with the VM now: start it (off), wait (starting / stopping) or use and stop it (ready). */
export function machinePhase(state: MachineState | null): MachinePhase {
  if (!state) return 'unknown'
  if (state.status === 'RUNNING') return state.ready ? 'ready' : 'starting'
  if (STARTING.has(state.status)) return 'starting'
  if (STOPPING.has(state.status)) return 'stopping'
  return 'off'
}

/** An address of the gateway; `token` for an EventSource, which cannot send the Authorization header. */
export function gatewayUrl(base: string, path: string, token?: string | null): string {
  const url = `${base.replace(/\/+$/, '')}${path}`
  return token ? `${url}${url.includes('?') ? '&' : '?'}token=${encodeURIComponent(token)}` : url
}

export const MAX_SAVE_MESSAGE = 200

/** The name „Zapisz wyniki” suggests for its commit: `benchmarks 17.12`, like the commits of results made by hand. */
export function defaultSaveMessage(now: Date = new Date()): string {
  const two = (n: number) => String(n).padStart(2, '0')
  return `benchmarks ${two(now.getDate())}.${two(now.getMonth() + 1)}`
}

/** The commit name the author typed, as one trimmed line; null when empty, too long or not text. */
export function saveMessage(raw: unknown): string | null {
  const text = typeof raw === 'string' ? raw.replace(/\s+/g, ' ').trim() : ''
  return text && text.length <= MAX_SAVE_MESSAGE ? text : null
}

/**
 * Whether a gateway answer means the gateway itself is in trouble: overloaded (429), failing (500, 502, 504) or not
 * reached at all (`null`). Its 503 is not: that is the gateway saying the machine is off.
 */
export function gatewayFailing(status: number | null): boolean {
  return status === null || status === 429 || status === 500 || status === 502 || status === 504
}
