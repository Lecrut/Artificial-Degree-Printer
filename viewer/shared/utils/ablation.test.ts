import { describe, expect, test } from 'bun:test'
import type { LaunchRequest } from '../types/live'
import { ablationOf } from './ablation'
import { finishRequest, launchArgs, splitRuns, taskKey } from './launch'

const request: LaunchRequest = { tasks: ['3', '1'], provider: 'cabbage', template: null, ablations: ['h-evo', 'none'], repeats: 2 }

describe('ablation runs', () => {
  test('the folder name says the task, the variant and the repeat', () => {
    expect(ablationOf('03_graph_pathfinding__h-evo_r12')).toEqual({ base: '03_graph_pathfinding', variant: 'h-evo', repeat: 12 })
    expect(ablationOf('03_graph_pathfinding')).toBeNull()
    expect(ablationOf('03_graph_pathfinding__other_r1')).toBeNull()
  })

  test('every task, variant and repeat is a queue item, a whole matrix before the next repeat', () => {
    const runs = splitRuns(request).map(r => `${r.tasks[0]} ${r.ablation}`)
    expect(runs).toEqual(['1 none', '1 h-evo', '3 none', '3 h-evo', '1 none', '1 h-evo', '3 none', '3 h-evo'])
  })

  test('no chosen variant is an ordinary run', () => {
    expect(splitRuns({ ...request, ablations: [] }).map(r => r.ablation)).toEqual([null, null])
  })

  test('the variant becomes --ablation', () => {
    expect(launchArgs(splitRuns(request)[0]!)).toEqual(['main.py', '--provider', 'cabbage', '--benchmark-task', '1', '--ablation', 'none'])
  })

  test('is never resumed as the ordinary run of its task: finishing starts it anew', () => {
    expect(taskKey('01_rl_tictactoe__evo_r1')).toBeNull()
    expect(finishRequest(splitRuns(request)[0]!).resume).toBeUndefined()
  })
})
