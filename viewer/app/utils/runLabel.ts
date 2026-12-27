import type { LaunchRequest } from '#shared/types/live'
import { labels } from './labels'

/** What a queued run is, in a line: its suite tasks, own thesis or resumed task. */
export function runTitle(request: LaunchRequest): string {
  const q = labels.launch.queue
  if (request.thesis) return `${q.own}: ${request.thesis.title}`
  const tasks = request.experiment ?? request.tasks.map(t => labels.launch.tasks[t] ?? t).join(', ')
  return request.resume ? `${q.resumed}: ${tasks}` : tasks
}

/** Its settings as short chips: the ablation variant, provider, template, the author in the loop, the calls at once, where a resume starts from. */
export function runChips(request: LaunchRequest): string[] {
  const resume = request.resume ? `${request.resume.source} ${request.resume.ref.slice(0, 7)}${request.resume.snapshot ? ` · ${request.resume.snapshot}` : ''}` : null
  return [request.ablation ? labels.launch.ablation.variants[request.ablation] : null, request.provider, request.template, request.askHuman ? labels.launch.queue.askHuman : null, (request.parallel ?? 1) > 1 ? labels.launch.parallel.chip(request.parallel!) : null, resume].filter((c): c is string => Boolean(c))
}
