import { randomUUID } from 'node:crypto'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { dirname, join } from 'node:path'
import type { LaunchRequest, QueuedRun, RunQueueState } from '#shared/types/live'
import { parseJson } from '#shared/utils/json'
import { experimentExists } from './experiments'
import { launchStatus, onLaunchEnd } from './launcher'
import { runLaunch } from './launchRequest'
import { REPO_ROOT } from './repo'

// The runs started one after another by the viewer (benchmarks, own theses, resumed runs). Kept in the viewer's own
// `.data/` so a restart of the viewer does not lose the plan for the night; the harness knows nothing of it.
const FILE = join(REPO_ROOT, 'viewer', '.data', 'run_queue.json')
const MAX_FINISHED = 20
let starting = false

// Read from the file on every call, never cached: after a reload of the viewer's server two copies of this module may
// serve requests for a while, and the one that sees a run end must not start the next from a stale plan.
async function load(): Promise<RunQueueState> {
  const saved = parseJson<Partial<RunQueueState>>(await readFile(FILE, 'utf-8').catch(() => null))
  return { current: saved?.current ?? null, items: saved?.items ?? [], paused: saved?.paused ?? false, finished: saved?.finished ?? [] }
}

async function save(q: RunQueueState): Promise<RunQueueState> {
  q.finished = q.finished.slice(0, MAX_FINISHED)
  await mkdir(dirname(FILE), { recursive: true })
  await writeFile(FILE, JSON.stringify({ current: q.current, items: q.items, paused: q.paused, finished: q.finished }, null, 2), 'utf-8')
  return q
}

export async function queueState(): Promise<RunQueueState> {
  const q = await load()
  // The run going on survives a restart of the viewer (the launcher adopts it); one that ended meanwhile is gone.
  if (q.current && !launchStatus().running) q.current = null
  return q
}

/** Start queued runs until one is running; a run that cannot start (its experiment name taken since) is recorded and skipped. */
export async function startNext(): Promise<RunQueueState> {
  const q = await load()
  if (starting || q.paused || launchStatus().running) return q
  starting = true
  try {
    while (q.items.length && !launchStatus().running) {
      const item = q.items.shift()!
      try {
        await runLaunch(item.request)
        q.current = item
      }
      catch (e) {
        const error = (e as { statusMessage?: string }).statusMessage ?? String(e)
        q.finished.unshift({ ...item, startedAt: null, endedAt: new Date().toISOString(), exitCode: null, stopped: false, error })
      }
    }
  }
  finally {
    starting = false
  }
  return save(q)
}

onLaunchEnd(({ exitCode, stopped, startedAt, tail }) => {
  void (async () => {
    const q = await load()
    // A failed run keeps the end of its console: the next start clears the console, and with it why this one failed.
    if (q.current) q.finished.unshift({ ...q.current, startedAt, endedAt: new Date().toISOString(), exitCode, stopped, ...(exitCode ? { tail } : {}) })
    q.current = null
    if (stopped) q.paused = true // the author stopped it: the next run waits for "resume the queue"
    await save(q)
    await startNext()
  })()
})

/** `first`: ahead of the waiting runs (finishing a stopped run goes before the next new one). */
export async function enqueue(request: LaunchRequest, first = false): Promise<RunQueueState> {
  const q = await load()
  const name = request.thesis?.name
  if (name && (await experimentExists(name) || q.items.some(i => i.request.thesis?.name === name) || q.current?.request.thesis?.name === name)) {
    throw createError({ statusCode: 409, statusMessage: 'An experiment with this name already exists or is queued' })
  }
  const item: QueuedRun = { id: randomUUID().slice(0, 8), request, addedAt: new Date().toISOString() }
  if (first) q.items.unshift(item)
  else q.items.push(item)
  await save(q)
  return startNext()
}

export async function editQueue(edit: { id?: string, move?: number, remove?: boolean, paused?: boolean, clearFinished?: boolean }): Promise<RunQueueState> {
  const q = await load()
  const at = q.items.findIndex(i => i.id === edit.id)
  if (edit.id !== undefined && at < 0) throw createError({ statusCode: 404, statusMessage: 'This run is no longer queued' })
  if (at >= 0 && edit.remove) q.items.splice(at, 1)
  else if (at >= 0 && edit.move) {
    const to = Math.max(0, Math.min(q.items.length - 1, at + Math.sign(edit.move)))
    q.items.splice(to, 0, ...q.items.splice(at, 1))
  }
  if (typeof edit.paused === 'boolean') q.paused = edit.paused
  if (edit.clearFinished) q.finished = []
  await save(q)
  return q.paused ? q : startNext()
}
