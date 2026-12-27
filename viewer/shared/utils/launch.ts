import type { LaunchProvider, LaunchRequest, LaunchTask } from '../types/live'
import { ABLATIONS, ablationOf } from './ablation'

export const LAUNCH_TASKS: readonly LaunchTask[] = ['1', '2', '3', '4']

/** The most model calls at once (`main.py --parallel`, `MAX_PARALLEL` in `adk/orchestration/run/parallel.py`). */
export const MAX_PARALLEL = 5

/** `value` as a number of calls at once; one when not given, null when it is not 1-5. */
export function parallelOf(value: unknown): number | null {
  if (value === undefined || value === null) return 1
  return Number.isInteger(value) && Number(value) >= 1 && Number(value) <= MAX_PARALLEL ? Number(value) : null
}

/** Model providers a run may use, the default first. The cloud machine (ARCHITECTURE.md §13a) has no local models and
 *  no mocks: only the university proxy and Gemini. */
export function launchProviders(cloud: boolean): readonly LaunchProvider[] {
  return cloud ? ['cabbage', 'google'] : ['ollama', 'cabbage', 'google', 'mock']
}

/** The chosen tasks in suite order, without repeats and unknown keys. */
export function normalizeTasks(tasks: readonly string[]): LaunchTask[] {
  return LAUNCH_TASKS.filter(task => tasks.includes(task))
}

/** The suite key of a task folder (`01_rl_tictactoe` -> `1`), or null for anything else, also for an ablation run: a
 *  resume by key would go on as the ordinary run of that task. */
export function taskKey(task: string): LaunchTask | null {
  if (ablationOf(task)) return null
  const key = String(Number(/^(\d{2})_/.exec(task)?.[1]))
  return LAUNCH_TASKS.find(candidate => candidate === key) ?? null
}

/** Arguments of `main.py` for a request: `--benchmark-task` takes the tasks as a comma-separated list.
 *  `resumeDir`: the folder holding the saved state of the run to continue (one task or one experiment);
 *  `feedbackDir`: the author's edited LaTeX and notes for it (`--author-feedback`). */
export function launchArgs(request: LaunchRequest, resumeDir?: string, feedbackDir?: string): string[] {
  const ask = [...(request.askHuman ? ['--ask-human'] : []), ...(request.parallel ? ['--parallel', String(request.parallel)] : [])]
  if (request.thesis) return ['main.py', '--provider', request.provider, '--experiment', request.thesis.name, ...ask]
  const template = request.template ? ['--template', request.template] : []
  const resume = resumeDir ? ['--resume-from', resumeDir, ...(feedbackDir ? ['--author-feedback', feedbackDir] : [])] : []
  if (request.experiment) return ['main.py', '--provider', request.provider, '--experiment', request.experiment, ...resume, ...ask]
  return ['main.py', '--provider', request.provider, '--benchmark-task', normalizeTasks(request.tasks).join(','), ...template, ...resume, ...(request.ablation ? ['--ablation', request.ablation] : []), ...ask]
}

/** One queue item per suite task: several tasks in one `main.py` ran as a single item and could not be reordered or
 *  removed one by one. An own thesis or a resumed run is one item already. The ablation study: one item per repeat,
 *  task and variant, the whole matrix before the next repeat, so a study cut short still compares like with like. */
export function splitRuns(request: LaunchRequest): LaunchRequest[] {
  if (request.thesis || request.resume || request.experiment) return [request]
  const { ablations = [], repeats = 1, ...one } = request
  const variants = ablations.length ? ABLATIONS.filter(variant => ablations.includes(variant)) : [request.ablation ?? null]
  const matrix = normalizeTasks(request.tasks).flatMap(task => variants.map(ablation => ({ ...one, tasks: [task], ablation })))
  return Array.from({ length: ablations.length ? repeats : 1 }, () => matrix).flat()
}

/** A stopped run to go on from where it stopped (its live sandbox). An own thesis exists already: it is resumed as
 *  that experiment, not saved anew. An ablation run starts anew: a resumed one would not be measured like the others. */
export function finishRequest(request: LaunchRequest): LaunchRequest {
  if (request.ablation) return { ...request }
  const target = request.thesis ? { tasks: [], experiment: request.thesis.name, thesis: null } : {}
  return { ...request, ...target, resume: { source: 'live', ref: 'current' } }
}
