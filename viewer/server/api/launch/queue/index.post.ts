import type { LaunchRequest } from '#shared/types/live'
import { parseLaunch } from '../../../utils/launchRequest'
import { enqueue } from '../../../utils/runQueue'

// A run added to the queue: checked like a start now, started at once when nothing runs and the queue is not paused.
// `?first=1`: ahead of the waiting runs.
export default defineEventHandler(async event => enqueue(parseLaunch(await readBody<Partial<LaunchRequest>>(event)), getQuery(event).first === '1'))
