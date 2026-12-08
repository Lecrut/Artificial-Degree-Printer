import { describe, expect, test } from 'bun:test'
import type { Hypergraph, Vertex } from '../types/hypergraph'
import { codeDir, isSkeleton, projectFiles } from './projectFiles'

const vertex = (kind: string, state: string, files: string[] = []): Vertex => ({
  kind, state, files, owner: null, description: '', attempts: 0, history: [], last_writer: null,
})

describe('projectFiles', () => {
  test('lists modules, then tests, with their state; chapters and data are not code', () => {
    const h: Hypergraph = {
      version: 1,
      order: [],
      edges: {},
      vertices: {
        'tests/test_game.py': vertex('test', 'failed'),
        'game/rules.py': vertex('code', 'verified', ['game/_helpers.py']),
        'game/experiment.py': vertex('entry', 'stub'),
        'thesis.md#ch1': vertex('chapter', 'verified'),
        'results.csv': vertex('data', 'verified'),
      },
    }
    expect(projectFiles(h).map(f => [f.path, f.group, f.state, f.entry])).toEqual([
      ['game/_helpers.py', 'modules', 'verified', false],
      ['game/experiment.py', 'modules', 'stub', true],
      ['game/rules.py', 'modules', 'verified', false],
      ['tests/test_game.py', 'tests', 'failed', false],
    ])
    expect(projectFiles(null)).toEqual([])
  })
})

describe('isSkeleton', () => {
  test('placeholder bodies without a return are a skeleton; written code and constants are not', () => {
    expect(isSkeleton('def play(seed: int) -> int:\n    """Score."""\n    ...\n')).toBe(true)
    expect(isSkeleton('def play(seed: int) -> int:\n    raise NotImplementedError\n')).toBe(true)
    expect(isSkeleton('def play(seed: int) -> int:\n    return seed % 3\n')).toBe(false)
    expect(isSkeleton('ALPHA: float = 0.1\n')).toBe(false)
  })
})

test('the code of a live run is in its workspace, of a stored run in code/', () => {
  expect(codeDir('live')).toBe('workspace')
  expect(codeDir('git')).toBe('code')
})
