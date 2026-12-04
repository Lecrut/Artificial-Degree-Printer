import { describe, expect, it } from 'bun:test'
import type { Hypergraph, Vertex } from '../types/hypergraph'
import type { QueueTask } from '../types/live'
import type { RunEvent } from '../types/run'
import { boardColumns } from './live'
import { editOutcomes, openTasks, removedTasks, requestTargets } from './queueEdits'

const task = (task_id: string, status: string): QueueTask => ({ task_id, status, description: '', target_node: 'core.py', assigned_agent: 'seed_coder' })
const vertex = (kind: string, state: string): Vertex => ({ kind, state, owner: null, description: '', attempts: 0, history: [], last_writer: null, files: [] })

describe('queue edits', () => {
  const queue = [task('T1', 'DONE'), task('T2', 'FAILED'), task('T3', 'TODO'), task('T4', 'WAITING'), task('T5', 'REMOVED')]

  it('offers only the tasks still to run, without the one in progress, in queue order', () => {
    expect(openTasks(queue, null).map(t => t.task_id)).toEqual(['T3', 'T4'])
    expect(openTasks(queue, 'T3').map(t => t.task_id)).toEqual(['T4'])
    expect(removedTasks(queue).map(t => t.task_id)).toEqual(['T5'])
  })

  it('keeps a removed task off the board', () => {
    expect(Object.values(boardColumns(queue)).flat().map(t => t.task_id)).not.toContain('T5')
  })

  it('reads the harness answers newest first', () => {
    const events = [
      { ts: '1', event: 'QUEUE_EDITED', id: 'a', op: 'remove', task_id: 'T3', accepted: true },
      { ts: '2', event: 'QUEUE_EDITED', id: 'b', op: 'add', task_id: '', accepted: false, reason: 'not_written_yet' },
    ] as RunEvent[]
    expect(editOutcomes(events)).toEqual([
      { id: 'b', op: 'add', taskId: '', accepted: false, reason: 'not_written_yet' },
      { id: 'a', op: 'remove', taskId: 'T3', accepted: true, reason: '' },
    ])
  })

  it('lets the author ask for changes only in what an agent wrote and what already has content', () => {
    const h = {
      version: 1, edges: {}, order: [],
      vertices: {
        'thesis.md#ch10': vertex('chapter', 'drafted'), 'thesis.md#ch2': vertex('chapter', 'verified'),
        'thesis.md#ch3': vertex('chapter', 'spec'), 'results.csv': vertex('data', 'verified'), 'core.py': vertex('code', 'impl'),
      },
    } as unknown as Hypergraph
    expect(requestTargets(h)).toEqual(['core.py', 'thesis.md#ch2', 'thesis.md#ch10'])
    expect(requestTargets(null)).toEqual([])
  })
})
