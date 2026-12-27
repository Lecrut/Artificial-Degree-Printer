import { stat } from 'node:fs/promises'
import { join } from 'node:path'
import type { LaunchRequest, LaunchStatus } from '#shared/types/live'
import { ABLATIONS } from '#shared/utils/ablation'
import { EXPERIMENT_NAME } from '#shared/utils/experiment'
import { LAUNCH_TASKS, launchProviders, normalizeTasks, parallelOf } from '#shared/utils/launch'
import { feedbackDir, parseFeedback } from './authorFeedback'
import { ownThesis, saveThesis } from './experiments'
import { startLaunch } from './launcher'
import { SNAPSHOT_FILE, resumeDir, resumeSlug } from './resumeSource'

// ADK_CLOUD=1 on the cloud machine (scripts/cloud/setup_vm.sh): a request for ollama or mock is refused there too.
const PROVIDERS = new Set<string>(launchProviders(process.env.ADK_CLOUD === '1'))
const TEMPLATES = new Set(['thesis_plodz', 'paper_ieee'])
const SOURCES = new Set(['git', 'results', 'live'])
const REF = /^(current|[0-9a-f]{7,40})$/

/** A start request checked and normalized: suite tasks, an own thesis, or one task resumed from a run. 400 otherwise. */
export function parseLaunch(body: Partial<LaunchRequest> | null | undefined): LaunchRequest {
  const parallel = parallelOf(body?.parallel)
  if (parallel === null) throw createError({ statusCode: 400, statusMessage: 'Calls at once: a number from 1 to 5' })
  if (body?.thesis) {
    const thesis = ownThesis(body.thesis)
    if (!thesis || !PROVIDERS.has(String(body.provider))) throw createError({ statusCode: 400, statusMessage: 'Name, title, document or provider is not valid' })
    return { tasks: [], provider: body.provider!, template: null, askHuman: Boolean(body.askHuman), parallel, thesis }
  }
  if (body?.experiment) {
    // An own thesis that exists already: only resumed (its definition is read again from its folder).
    const from = body.resume
    const valid = EXPERIMENT_NAME.test(String(body.experiment)) && PROVIDERS.has(String(body.provider)) && from
      && SOURCES.has(from.source) && REF.test(from.ref) && (from.source === 'git') === (from.ref !== 'current') && (from.snapshot === undefined || SNAPSHOT_FILE.test(from.snapshot))
    if (!valid) throw createError({ statusCode: 400, statusMessage: 'An experiment is only resumed, from a known run' })
    return {
      tasks: [], provider: body.provider!, template: null, askHuman: Boolean(body.askHuman), parallel, experiment: String(body.experiment),
      resume: { source: from.source, ref: from.ref, ...(from.snapshot ? { snapshot: from.snapshot } : {}) }, feedback: parseFeedback(body.feedback),
    }
  }
  const requested = Array.isArray(body?.tasks) ? body.tasks.map(String) : []
  const tasks = normalizeTasks(requested)
  const known = requested.every(task => (LAUNCH_TASKS as readonly string[]).includes(task))
  if (!tasks.length || !known || !PROVIDERS.has(String(body?.provider)) || (body?.template && !TEMPLATES.has(body.template))) {
    throw createError({ statusCode: 400, statusMessage: 'Unknown tasks, provider or template' })
  }
  const ablation = body!.ablation ?? null
  const from = body?.resume
  if (ablation && (!ABLATIONS.includes(ablation) || from || body!.askHuman)) {
    throw createError({ statusCode: 400, statusMessage: 'An ablation run: a known variant, from its start, without the author' })
  }
  const request: LaunchRequest = { tasks, provider: body!.provider!, template: body!.template ?? null, askHuman: Boolean(body!.askHuman), parallel, ablation }
  if (!from) return request
  const snapshotOk = from.snapshot === undefined || SNAPSHOT_FILE.test(from.snapshot)
  const valid = tasks.length === 1 && SOURCES.has(from.source) && REF.test(from.ref) && (from.source === 'git') === (from.ref !== 'current') && snapshotOk
  if (!valid) throw createError({ statusCode: 400, statusMessage: 'Resume needs one task and a known run' })
  return { ...request, resume: { source: from.source, ref: from.ref, ...(from.snapshot ? { snapshot: from.snapshot } : {}) }, feedback: parseFeedback(body?.feedback) }
}

/** Start a parsed request now: an own thesis is saved as an experiment first, a resumed run gets its state folder. */
export async function runLaunch(request: LaunchRequest): Promise<LaunchStatus> {
  if (request.thesis) {
    await saveThesis(request.thesis)
    return startLaunch(request)
  }
  if (!request.resume) return startLaunch(request)
  const target = { key: request.tasks[0], experiment: request.experiment }
  const dir = await resumeDir(request.resume, target)
  // A run stopped before its plan was ready (at its first agent call) saved nothing to go on from: `main.py
  // --resume-from` refused it in half a second ("no state/hypergraph.json") and "finish" did nothing. It starts anew.
  // (a sandbox keeps it in `state/`, a result folder in `evolved_adk/state/`, as `adk/benchmarks/resume.py` reads them)
  const exists = (path: string) => stat(join(dir, path, 'hypergraph.json')).then(() => true, () => false)
  const planned = dir.endsWith('.zip') || await exists('state') || await exists('evolved_adk/state')
  if (!planned) return startLaunch({ ...request, resume: null, feedback: null })
  // „Wznów z poprawkami”: the author's LaTeX is read against the run's own, as it was when they downloaded it.
  const feedback = request.feedback ? await feedbackDir(request.feedback, request.resume, await resumeSlug(request.resume, target)) : undefined
  return startLaunch(request, dir, feedback)
}
