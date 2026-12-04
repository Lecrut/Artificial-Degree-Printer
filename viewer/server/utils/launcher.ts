import { spawn, type ChildProcess } from 'node:child_process'
import { join } from 'node:path'
import type { LaunchRequest, LaunchStatus } from '#shared/types/live'
import { launchArgs } from '#shared/utils/launch'
import { REPO_ROOT } from './repo'
import { markUnfinishedRun } from './runEndMarker'

const MAX_LINES = 500
export const PYTHON = process.env.ADK_PYTHON ?? join(REPO_ROOT, '.venv', process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python')

// One benchmark at a time, started from the viewer; the harness itself is untouched (it runs as `main.py`).
let child: ChildProcess | null = null
const status: LaunchStatus = { running: false, pid: null, args: [], startedAt: null, exitCode: null, lines: [] }
// The run queue starts the next run when one ends; a run stopped by the author pauses it instead.
type EndListener = (end: { exitCode: number | null, stopped: boolean, startedAt: string | null, tail: string[] }) => void
const endListeners: EndListener[] = []
let stopped = false

export function onLaunchEnd(listener: EndListener): void {
  endListeners.push(listener)
}

function ended(exitCode: number | null) {
  if (!status.running) return
  Object.assign(status, { running: false, exitCode })
  child = null
  const end = { exitCode, stopped, startedAt: status.startedAt, tail: status.lines.slice(-8) }
  // The end goes into the run's events first, so the queue's next run starts after the live view shows this one ended.
  void markUnfinishedRun(exitCode, stopped)
    .catch(error => status.lines.push(`[viewer] ${String(error)}`))
    .finally(() => { for (const listener of endListeners) listener(end) })
}

function collect(chunk: Buffer) {
  status.lines.push(...chunk.toString('utf-8').split(/\r?\n/).filter(Boolean))
  status.lines.splice(0, Math.max(0, status.lines.length - MAX_LINES))
}

export function launchStatus(): LaunchStatus {
  return { ...status, lines: status.lines.slice(-200) }
}

export function startLaunch(request: LaunchRequest, resumeDir?: string): LaunchStatus {
  return startMain(launchArgs(request, resumeDir))
}

/** `main.py` with these arguments (a benchmark or an experiment); one process at a time. */
function startMain(args: string[]): LaunchStatus {
  if (status.running) throw createError({ statusCode: 409, statusMessage: 'A benchmark is already running' })
  stopped = false
  child = spawn(PYTHON, args, { cwd: REPO_ROOT, env: { ...process.env, PYTHONIOENCODING: 'utf-8', PYTHONUNBUFFERED: '1' } })
  Object.assign(status, { running: true, pid: child.pid ?? null, args, startedAt: new Date().toISOString(), exitCode: null, lines: [] })
  child.stdout?.on('data', collect)
  child.stderr?.on('data', collect)
  child.on('error', (error) => {
    status.lines.push(`[viewer] ${error.message}`)
    ended(null)
  })
  child.on('exit', code => ended(code))
  return launchStatus()
}

export function stopLaunch(): LaunchStatus {
  if (child?.pid) {
    stopped = true
    // On Windows the benchmark spawns its own children (pytest, the experiment): the whole tree goes.
    if (process.platform === 'win32') spawn('taskkill', ['/pid', String(child.pid), '/T', '/F'])
    else child.kill('SIGTERM')
    status.lines.push('[viewer] zatrzymano')
  }
  return launchStatus()
}
