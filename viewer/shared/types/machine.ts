// The cloud VM behind the gateway (ARCHITECTURE.md §13a).

/** `GET /vm` of the gateway: `status` as Compute Engine says it; `ready` = the viewer server on the VM answers. */
export interface MachineState {
  status: string
  ready: boolean
}

export type MachinePhase = 'unknown' | 'off' | 'starting' | 'ready' | 'stopping'

/** `POST /api/save` on the VM: commit + push of the results to `cloud-runs`, with git's output. */
export interface SaveResult {
  ok: boolean
  output: string
}
