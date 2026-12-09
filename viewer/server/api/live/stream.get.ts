import type { LiveMessage } from '#shared/types/live'
import { launchStatus } from '../../utils/launcher'
import { eventsSince, liveState, liveTask, liveTraceStamp } from '../../utils/live'
import { markDeadRun } from '../../utils/runEndMarker'

const TICK_MS = 1000
const DEAD_CHECK_TICKS = 15

// What the stream has sent of the run it shows. A new run to show — another task, or the same task's log written
// anew (started again, resumed) — starts it over and the page drops what it has; kept, the old run's end (RUN_END
// STOPPED) showed the new run as stopped until a reload.
const startOf = (task: string | null | undefined) => ({ task, offset: 0, head: '', stamp: '', trace: '' })

function startTicker(send: (message: LiveMessage) => Promise<void>) {
  let sent = startOf(undefined)
  let busy = false
  let ticks = 0
  async function startOver(task: string | null) {
    sent = startOf(task)
    await send({ type: 'run', task })
  }

  return async () => {
    if (busy) return
    busy = true
    try {
      const current = await liveTask()
      if (current !== sent.task) await startOver(current)
      const task = sent.task
      if (!task) return
      if (++ticks % DEAD_CHECK_TICKS === 0) await markDeadRun(task, launchStatus().running)
      const fresh = await eventsSince(task, sent.offset, sent.head)
      if (fresh.rewritten) await startOver(task)
      Object.assign(sent, { offset: fresh.offset, head: fresh.head })
      if (fresh.events.length) await send({ type: 'events', events: fresh.events })
      const trace = await liveTraceStamp(task)
      if (trace !== sent.trace) await send({ type: 'trace', stamp: (sent.trace = trace) })
      const state = await liveState(task)
      if (state.stamp !== sent.stamp) {
        sent.stamp = state.stamp
        await send({ type: 'state', hypergraph: state.hypergraph, queue: state.queue })
      }
    }
    finally {
      busy = false
    }
  }
}

/** Server-sent events of the running sandbox: which task, appended events, trace changes, and the state when it changes. */
export default defineEventHandler((event) => {
  const stream = createEventStream(event)
  const tick = startTicker(message => stream.push(JSON.stringify(message)))
  const timer = setInterval(tick, TICK_MS)
  void tick()
  stream.onClosed(() => clearInterval(timer))
  return stream.send()
})
