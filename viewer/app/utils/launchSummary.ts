import type { LaunchRequest } from '#shared/types/live'
import { splitRuns } from '#shared/utils/launch'
import { labels } from './labels'

/** What „Start” will run, beside the button: how many runs, and for the ablation study what they come from. */
export function launchSummary(request: LaunchRequest): string {
  const l = labels.launch.summary
  if (!request.tasks.length) return l.empty
  const runs = l.runs(splitRuns({ ...request, thesis: null }).length)
  const variants = request.ablations?.length
  return variants ? `${runs} (${l.matrix(request.tasks.length, variants, request.repeats ?? 1)})` : runs
}
