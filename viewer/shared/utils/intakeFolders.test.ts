import { describe, expect, test } from 'bun:test'
import type { IntakeFolder } from '../types/experiment'
import { folderRows, leftOut, neededBy, suggestedFolders } from './intakeFolders'

const folder = (path: string, files: number, bytes: number, extra: Partial<IntakeFolder> = {}): IntakeFolder => (
  { path, files, bytes, reasons: [], suggested: false, excluded: false, needed_by: [], ...extra }
)

describe('intakeFolders', () => {
  test('the suggestion is the folders with a sign of noise', () => {
    const folders = [folder('cache', 500, 9, { suggested: true, reasons: ['gitignored'] }), folder('game', 20, 3)]
    expect(suggestedFolders({ folders } as never)).toEqual(['cache'])
    expect(suggestedFolders(null)).toEqual([])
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
