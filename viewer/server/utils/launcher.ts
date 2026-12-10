import { spawn, type ChildProcess } from 'node:child_process'
import { closeSync, fstatSync, mkdirSync, openSync, readFileSync, readSync, renameSync, rmSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import type { LaunchRequest, LaunchStatus } from '#shared/types/live'
import { parseJson } from '#shared/utils/json'
import { launchArgs } from '#shared/utils/launch'
import { REPO_ROOT } from './repo'
import { markUnfinishedRun, processAlive } from './runEndMarker'

const SHOWN_LINES = 200
const TAIL_BYTES = 64 * 1024
const WATCH_MS = 1000
const DEAD_TICKS = 2 // an exit event of the process this copy started comes first; others wait this long
export const PYTHON = process.env.ADK_PYTHON ?? join(REPO_ROOT, '.venv', process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python')

// What runs lives on disk, not in this module: a reload of the viewer's server (an edit in `server/` or `shared/`)
// lost the process held in memory — status, console, Stop, the end for the queue — and closed its output pipe, so
// the run died at its next print (9.12). In dev a reload can even leave two copies of this module serving requests.
// So: the output goes to a file, the run is a record (`launch.json`), every status is read from both, and the end is
// handled by the one copy that claims it (an atomic rename).
const DATA = join(REPO_ROOT, 'viewer', '.data')
const RECORD = join(DATA, 'launch.json')
const CLAIM = join(DATA, 'launch.ending.json')
const CONSOLE = join(DATA, 'launch.log')

interface LaunchRecord {
  pid: number
  args: string[]
  startedAt: string
  stopped?: boolean
  endedAt?: string
  exitCode?: number | null
}

// The run queue starts the next run when one ends; a run stopped by the author pauses it instead.
type EndListener = (end: { exitCode: number | null, stopped: boolean, startedAt: string | null, tail: string[] }) => void
const endListeners: EndListener[] = []
let child: ChildProcess | null = null
let deadTicks = 0

export function onLaunchEnd(listener: EndListener): void {
  endListeners.push(listener)
}

function readRecord(path = RECORD): LaunchRecord | null {
  try {
    return parseJson<LaunchRecord>(readFileSync(path, 'utf-8'))
  }
  catch {
    return null
  }
}

/** The last lines of the console file. */
function consoleTail(): string[] {
  try {
    const fd = openSync(CONSOLE, 'r')
    try {
      const size = fstatSync(fd).size
      const length = Math.min(size, TAIL_BYTES)
      const bytes = Buffer.alloc(length)
      readSync(fd, bytes, 0, length, size - length)
      const lines = bytes.toString('utf-8').split(/\r?\n/).filter(Boolean)
      return (length < size ? lines.slice(1) : lines).slice(-SHOWN_LINES) // the first line of a cut tail is partial
    }
    finally {
      closeSync(fd)
    }
  }
  catch {
    return []
  }
}

const isRunning = (record: LaunchRecord | null): record is LaunchRecord => Boolean(record && !record.endedAt && processAlive(record.pid))

export function launchStatus(): LaunchStatus {
  const record = readRecord()
  return {
    running: isRunning(record),
    pid: record?.pid ?? null,
    args: record?.args ?? [],
    startedAt: record?.startedAt ?? null,
    exitCode: record?.exitCode ?? null,
    lines: record ? consoleTail() : [],
  }
}

/** The end of the run, handled once: the copy that renames the record away claims it. */
function finish(exitCode: number | null) {
  try {
    renameSync(RECORD, CLAIM)
  }
  catch {
    return // no run, or another copy took its end
  }
  const record = readRecord(CLAIM)
  if (!record || record.endedAt) {
    renameSync(CLAIM, RECORD)
    return
  }
  child = null
  writeFileSync(RECORD, JSON.stringify({ ...record, endedAt: new Date().toISOString(), exitCode }), 'utf-8')
  rmSync(CLAIM, { force: true })
  const end = { exitCode, stopped: Boolean(record.stopped), startedAt: record.startedAt, tail: consoleTail().slice(-8) }
  // The end goes into the run's events first, so the queue's next run starts after the live view shows this one ended.
  void markUnfinishedRun(exitCode, end.stopped)
    .catch(() => undefined)
    .finally(() => { for (const listener of endListeners) listener(end) })
}

// A run whose process is gone without its exit reaching this copy (started before a reload, or by another copy).
setInterval(() => {
  const record = readRecord()
  const dead = Boolean(record && !record.endedAt && !processAlive(record.pid))
  deadTicks = dead ? deadTicks + 1 : 0
  if (deadTicks >= DEAD_TICKS) finish(null)
}, WATCH_MS).unref() // must not keep `nuxt generate` (prerender boots this server) alive after it is done

export function startLaunch(request: LaunchRequest, resumeDir?: string, feedbackDir?: string): LaunchStatus {
  return startMain(launchArgs(request, resumeDir, feedbackDir))
}

/** `main.py` with these arguments (a benchmark or an experiment); one process at a time. */
function startMain(args: string[]): LaunchStatus {
  if (isRunning(readRecord())) throw createError({ statusCode: 409, statusMessage: 'A benchmark is already running' })
  mkdirSync(DATA, { recursive: true })
  const out = openSync(CONSOLE, 'w')
  try {
    child = spawn(PYTHON, args, { cwd: REPO_ROOT, env: { ...process.env, PYTHONIOENCODING: 'utf-8', PYTHONUNBUFFERED: '1' }, stdio: ['ignore', out, out], windowsHide: true })
  }
  finally {
    closeSync(out) // the process has its own handle
  }
  if (!child.pid) {
    child = null
    throw createError({ statusCode: 500, statusMessage: `${PYTHON} did not start` })
  }
  const started = child
  writeFileSync(RECORD, JSON.stringify({ pid: started.pid, args, startedAt: new Date().toISOString() }), 'utf-8')
  started.on('exit', code => finish(code))
  return launchStatus()
}

export function stopLaunch(): LaunchStatus {
  const record = readRecord()
  if (isRunning(record)) {
    writeFileSync(RECORD, JSON.stringify({ ...record, stopped: true }), 'utf-8')
    // On Windows the benchmark spawns its own children (pytest, the experiment): the whole tree goes.
    if (process.platform === 'win32') spawn('taskkill', ['/pid', String(record.pid), '/T', '/F'])
    else process.kill(record.pid, 'SIGTERM')
  }
  return launchStatus()
}
