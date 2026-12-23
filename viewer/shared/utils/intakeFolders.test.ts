import { describe, expect, test } from 'bun:test'
import type { IntakeFolder } from '../types/experiment'
import { folderRows, leftOut, neededBy, roleOf, suggestedChoice, withRole } from './intakeFolders'

const folder = (path: string, files: number, bytes: number, extra: Partial<IntakeFolder> = {}): IntakeFolder => (
  { path, files, bytes, reasons: [], role: 'project', excluded: false, needed_by: [], ...extra }
)

describe('intakeFolders', () => {
  test('the choice starts from what the folders look like, the project unmarked', () => {
    const folders = [folder('cache', 500, 9, { role: 'skip' }), folder('game', 20, 3), folder('logs', 5, 3, { role: 'results' }), folder('runs', 5, 3, { role: 'earlier_run' })]
    expect(suggestedChoice({ folders } as never)).toEqual({ exclude: ['cache'], marks: { logs: 'results', runs: 'earlier_run' } })
    expect(suggestedChoice(null)).toEqual({ exclude: [], marks: {} })
  })

  test('the nearest marked folder says what a folder is, and a left-out parent takes everything', () => {
    const choice = { exclude: ['cache'], marks: { runs: 'earlier_run', 'runs/logs': 'results' } as const }
    expect(['game', 'runs/a', 'runs/logs/x', 'runsX', 'cache/logs'].map(p => roleOf(p, choice))).toEqual(['project', 'earlier_run', 'results', 'project', 'skip'])
  })

  test('the author changes what a folder is, also back to the project', () => {
    const start = { exclude: ['logs'], marks: { runs: 'earlier_run' } as const }
    const results = withRole(start, 'logs', 'results')
    expect(results).toEqual({ exclude: [], marks: { runs: 'earlier_run', logs: 'results' } })
    expect(withRole(results, 'logs', 'skip')).toEqual(start)
    expect(withRole(start, 'runs', 'project').marks).toEqual({ runs: 'project' })
  })

  test('what is left out is counted once, a folder inside a left-out folder is not counted again', () => {
    const folders = [folder('a', 10, 100), folder('a/b', 4, 40), folder('c', 1, 5)]
    expect(leftOut(folders, ['a', 'a/b'])).toEqual({ folders: 1, files: 10, bytes: 100 })
    expect(leftOut(folders, ['a/b', 'c'])).toEqual({ folders: 2, files: 5, bytes: 45 })
    expect(leftOut(folders, [])).toEqual({ folders: 0, files: 0, bytes: 0 })
  })

  test('the importers of a folder matter only while it is left out', () => {
    const f = folder('lib', 3, 3, { needed_by: ['main.py'] })
    expect(neededBy(f, ['lib'])).toEqual(['main.py'])
    expect(neededBy(f, [])).toEqual([])
  })

  test('the folders form a tree, and what is inside a left-out folder is locked', () => {
    const folders = [folder('a/b/c', 1, 1), folder('z', 1, 1), folder('a', 9, 9), folder('a/b', 5, 5), folder('a/x', 2, 2)]
    expect(folderRows(folders, []).map(r => [r.folder.path, r.depth, r.locked])).toEqual([
      ['a', 0, false], ['a/b', 1, false], ['a/b/c', 2, false], ['a/x', 1, false], ['z', 0, false],
    ])
    expect(folderRows(folders, []).map(r => r.name)).toEqual(['a', 'b', 'c', 'x', 'z'])
    expect(folderRows(folders, ['a/b']).map(r => r.locked)).toEqual([false, false, true, false, false])
    expect(folderRows(folders, ['a']).filter(r => r.locked).length).toBe(3)
  })
})
