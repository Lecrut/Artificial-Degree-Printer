import { editQueue } from '../../../utils/runQueue'

// `{ id, move: -1 | 1 }`, `{ id, remove: true }`, `{ paused }` or `{ clearFinished: true }`.
export default defineEventHandler(async (event) => {
  const body = await readBody<{ id?: unknown, move?: unknown, remove?: unknown, paused?: unknown, clearFinished?: unknown }>(event)
  const id = typeof body?.id === 'string' ? body.id : undefined
  const move = body?.move === -1 || body?.move === 1 ? body.move : undefined
  const paused = typeof body?.paused === 'boolean' ? body.paused : undefined
  const clearFinished = body?.clearFinished === true
  if (id === undefined && paused === undefined && !clearFinished) throw createError({ statusCode: 400, statusMessage: 'id, paused or clearFinished is required' })
  return editQueue({ id, move, remove: body?.remove === true, paused, clearFinished })
})
