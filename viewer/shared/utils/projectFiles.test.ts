import { describe, expect, test } from 'bun:test'
import type { Hypergraph, Vertex } from '../types/hypergraph'
import { codeDir, isFolderItem, isSkeleton, projectFiles } from './projectFiles'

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

  test('a file of the author that the auditor read carries its role and summary, and a folder of many is one item', () => {
    const h: Hypergraph = {
      version: 1,
      order: [],
      vertices: {
        'board.json': { ...vertex('file', 'verified'), description: 'Size of the board.' },
        'adk/cache/*.json': vertex('file', 'verified'),
      },
      edges: {
        'I:board.json': { type: 'I', members: { 'board.json': 'P' }, spec: { existing: true, role: 'parameters', count: 1 }, fingerprint: null, observed: [] },
        'I:adk/cache/*.json': { type: 'I', members: { 'adk/cache/*.json': 'P' }, spec: { existing: true, role: 'generated', count: 554 }, fingerprint: null, observed: [] },
      },
    }
    const [cache, board] = projectFiles(h)
    expect(board).toMatchObject({ path: 'board.json', group: 'own', role: 'parameters', summary: 'Size of the board.', count: 1 })
    expect(cache).toMatchObject({ path: 'adk/cache/*.json', group: 'own', role: 'generated', count: 554 })
    expect(isFolderItem(cache!.path) && !isFolderItem(board!.path)).toBe(true)
  })
})

describe('projectFiles — the author\'s own code', () => {
  test('a module the plan leaves alone (`spec.existing`) is its own group, after the tests', () => {
    const h: Hypergraph = {
      version: 2,
      order: [],
      edges: {
        'I:adk/core.py': { type: 'I', members: { 'adk/core.py': 'P' }, spec: { existing: true }, fingerprint: null, observed: [] },
        'I:metrics.py': { type: 'I', members: { 'metrics.py': 'P' }, spec: {}, fingerprint: null, observed: [] },
      },
      vertices: { 'adk/core.py': vertex('code', 'verified'), 'metrics.py': vertex('code', 'stub'), 'tests/test_m.py': vertex('test', 'spec') },
    }
    expect(projectFiles(h).map(f => [f.path, f.group])).toEqual([['metrics.py', 'modules'], ['tests/test_m.py', 'tests'], ['adk/core.py', 'own']])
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
