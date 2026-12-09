import { appendFile, readFile, stat } from 'node:fs/promises'
import { join } from 'node:path'
import { runEnd } from '#shared/utils/summary'
import { eventsPath, eventsSince, liveTask, sandboxOf } from './live'

// A run that has written nothing for this long and whose process is gone is over (a fresh run writes its PID first).
const QUIET_MS = 60_000

/**
 * A run killed from the viewer (or crashed hard) never writes its `RUN_END`, and its events looked like a run still
 * going for ever: "RUNNING", the last agent call counting seconds, a resume refused as "still writing". When the
 * process is gone and its sandbox has no end, the viewer writes the end it saw. The only line the viewer adds to a
 * harness log; the process that would have written it is dead.
 */
export async function markUnfinishedRun(exitCode: number | null, stopped: boolean, task?: string | null, reason?: string): Promise<void> {
  task ??= await liveTask()
  if (!task) return
  const { events } = await eventsSince(task, 0)
  if (!events.length || runEnd(events)) return
  const status = stopped ? 'STOPPED' : 'CRASHED'
  const line = { ts: new Date().toISOString(), event: 'RUN_END', task, status, exit_code: exitCode, by: 'viewer', ...(reason ? { reason } : {}) }
  await appendFile(eventsPath(task), `${JSON.stringify(line)}\n`, 'utf-8')
}

export function processAlive(pid: number): boolean {
  try {
    process.kill(pid, 0) // signal 0 only tests that the process exists
    return true
  }
  catch (error) {
    return (error as NodeJS.ErrnoException).code === 'EPERM'
  }
}

/** The PID the harness wrote at the start of the run (`state/harness.pid`), and whether it still runs; no file: not known. */
async function harnessAlive(task: string): Promise<boolean> {
  const pid = Number(await readFile(join(sandboxOf(task), task, 'state', 'harness.pid'), 'utf-8').catch(() => ''))
  return Number.isInteger(pid) && pid > 0 && processAlive(pid)
}

/**
 * A run with no end whose process is gone: killed before the viewer could see it end (the viewer restarted, a run of the
 * terminal closed, a run of before 4.12). Marked STOPPED so it can be finished; checked by the live stream.
 */
export async function markDeadRun(task: string, launcherRunning: boolean): Promise<void> {
  if (launcherRunning) return
  const info = await stat(eventsPath(task)).catch(() => null)
  if (!info || Date.now() - info.mtimeMs < QUIET_MS || await harnessAlive(task)) return
  await markUnfinishedRun(null, true, task, 'process_gone')
}
