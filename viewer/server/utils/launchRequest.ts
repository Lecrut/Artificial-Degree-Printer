import { stat } from 'node:fs/promises'
import { join } from 'node:path'
import type { LaunchRequest, LaunchStatus } from '#shared/types/live'
import { LAUNCH_TASKS, normalizeTasks } from '#shared/utils/launch'
import { ownThesis, saveThesis } from './experiments'
import { startLaunch } from './launcher'
import { SNAPSHOT_FILE, resumeDir } from './resumeSource'

const PROVIDERS = new Set(['mock', 'ollama', 'cabbage', 'google'])
const TEMPLATES = new Set(['thesis_plodz', 'paper_ieee'])
const SOURCES = new Set(['git', 'results', 'live'])
const REF = /^(current|[0-9a-f]{7,40})$/

/** A start request checked and normalized: suite tasks, an own thesis, or one task resumed from a run. 400 otherwise. */
export function parseLaunch(body: Partial<LaunchRequest> | null | undefined): LaunchRequest {
  if (body?.thesis) {
    const thesis = ownThesis(body.thesis)
    if (!thesis || !PROVIDERS.has(String(body.provider))) throw createError({ statusCode: 400, statusMessage: 'Name, title, document or provider is not valid' })
    return { tasks: [], provider: body.provider!, template: null, askHuman: Boolean(body.askHuman), thesis }
  }
  const requested = Array.isArray(body?.tasks) ? body.tasks.map(String) : []
  const tasks = normalizeTasks(requested)
  const known = requested.every(task => (LAUNCH_TASKS as readonly string[]).includes(task))
  if (!tasks.length || !known || !PROVIDERS.has(String(body?.provider)) || (body?.template && !TEMPLATES.has(body.template))) {
    throw createError({ statusCode: 400, statusMessage: 'Unknown tasks, provider or template' })
  }
  const request: LaunchRequest = { tasks, provider: body!.provider!, template: body!.template ?? null, askHuman: Boolean(body!.askHuman) }
  const from = body?.resume
  if (!from) return request
  const snapshotOk = from.snapshot === undefined || SNAPSHOT_FILE.test(from.snapshot)
  const valid = tasks.length === 1 && SOURCES.has(from.source) && REF.test(from.ref) && (from.source === 'git') === (from.ref !== 'current') && snapshotOk
  if (!valid) throw createError({ statusCode: 400, statusMessage: 'Resume needs one task and a known run' })
  return { ...request, resume: { source: from.source, ref: from.ref, ...(from.snapshot ? { snapshot: from.snapshot } : {}) } }
}

/** Start a parsed request now: an own thesis is saved as an experiment first, a resumed run gets its state folder. */
export async function runLaunch(request: LaunchRequest): Promise<LaunchStatus> {
  if (request.thesis) {
    await saveThesis(request.thesis)
    return startLaunch(request)
  }
  if (!request.resume) return startLaunch(request)
  const dir = await resumeDir(request.resume, request.tasks[0]!)
  // A run stopped before its plan was ready (at its first agent call) saved nothing to go on from: `main.py
  // --resume-from` refused it in half a second ("no state/hypergraph.json") and "finish" did nothing. It starts anew.
  // (a sandbox keeps it in `state/`, a result folder in `evolved_adk/state/`, as `adk/benchmarks/resume.py` reads them)
  const exists = (path: string) => stat(join(dir, path, 'hypergraph.json')).then(() => true, () => false)
  const planned = dir.endsWith('.zip') || await exists('state') || await exists('evolved_adk/state')
  return planned ? startLaunch(request, dir) : startLaunch({ ...request, resume: null })
}
