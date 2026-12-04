import type { Hypergraph } from '../types/hypergraph'
import type { QueueTask } from '../types/live'
import type { RunEvent } from '../types/run'
import { str } from './events'

// What an agent writes, as in `adk/orchestration/run/author_edits.py`: data, figures and the bibliography come out of
// the code and the literature stage.
const AUTHORED_KINDS = new Set(['code', 'entry', 'test', 'chapter'])
const OPEN = new Set(['TODO', 'WAITING'])

export interface EditOutcome {
  id: string
  op: string
  taskId: string
  accepted: boolean
  reason: string
}

/** The tasks still to run, in the order the harness tries them; the one being worked on is not editable. */
export function openTasks(queue: QueueTask[], active: string | null): QueueTask[] {
  return queue.filter(t => OPEN.has(t.status) && t.task_id !== active)
}

export function removedTasks(queue: QueueTask[]): QueueTask[] {
  return queue.filter(t => t.status === 'REMOVED')
}

/** The harness's answer to each edit (`QUEUE_EDITED`), newest first. */
export function editOutcomes(events: RunEvent[]): EditOutcome[] {
  return events
    .filter(e => e.event === 'QUEUE_EDITED')
    .map(e => ({ id: str(e, 'id'), op: str(e, 'op'), taskId: str(e, 'task_id'), accepted: e.accepted === true, reason: str(e, 'reason') }))
    .reverse()
}

/** Where the author can add a request: files and chapters an agent writes that already have content. */
export function requestTargets(h: Hypergraph | null): string[] {
  return Object.entries(h?.vertices ?? {})
    .filter(([, v]) => AUTHORED_KINDS.has(v.kind) && v.state !== 'spec')
    .map(([id]) => id)
    .sort((a, b) => a.localeCompare(b, 'pl', { numeric: true }))
}
