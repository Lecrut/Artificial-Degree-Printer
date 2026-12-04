import { randomUUID } from 'node:crypto'
import { mkdir, rename, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { QueueEdit } from '#shared/types/live'
import { launchStatus } from './launcher'
import { liveTask, sandboxOf } from './live'

const MAX_REQUEST = 2000
const TASK_ID = /^[A-Za-z0-9_]{1,40}$/
const TARGET = /^[\w./-]{1,200}(#ch\d{1,2})?$/

function valid(edit: Partial<QueueEdit>): edit is QueueEdit {
  if (edit.op === 'remove' || edit.op === 'first') return typeof edit.task_id === 'string' && TASK_ID.test(edit.task_id)
  return edit.op === 'add' && typeof edit.target_node === 'string' && TARGET.test(edit.target_node) && !edit.target_node.includes('..')
    && typeof edit.description === 'string' && edit.description.trim().length > 0 && edit.description.length <= MAX_REQUEST
}

/**
 * The file channel of `adk/core/queue_edits.py`: one file per edit in the running sandbox, written aside and renamed
 * into place so the harness never reads half of it. Whether the edit can be done (the task still waits, the chapter
 * has content) is the harness's call; it answers with `QUEUE_EDITED`.
 */
export async function writeQueueEdit(task: string, edit: Partial<QueueEdit>): Promise<string> {
  if (!valid(edit)) throw createError({ statusCode: 400, statusMessage: 'Unknown edit, task id, target or empty request' })
  if (!launchStatus().running || task !== await liveTask()) {
    throw createError({ statusCode: 409, statusMessage: 'This run is not running: its queue can no longer change' })
  }
  const id = randomUUID().slice(0, 12)
  const folder = join(sandboxOf(task), task, 'state', 'queue_edits')
  await mkdir(folder, { recursive: true })
  const name = `${Date.now()}_${id}`
  const { op, task_id, target_node, description } = edit
  await writeFile(join(folder, `${name}.tmp`), JSON.stringify({ id, op, task_id, target_node, description }), 'utf-8')
  await rename(join(folder, `${name}.tmp`), join(folder, `${name}.json`))
  return id
}
