import type { LaunchRequest } from '#shared/types/live'
import { launchStatus } from '../../utils/launcher'
import { parseLaunch, runLaunch } from '../../utils/launchRequest'

// Start now: suite tasks, an own thesis (`main.py --experiment`) or one task resumed from a run (`--resume-from`).
export default defineEventHandler(async (event) => {
  const request = parseLaunch(await readBody<Partial<LaunchRequest>>(event))
  if (launchStatus().running) throw createError({ statusCode: 409, statusMessage: 'A benchmark is already running' })
  return runLaunch(request)
})
