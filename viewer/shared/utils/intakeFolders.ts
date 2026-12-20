import type { IntakeFolder, IntakeReport } from '../types/experiment'

/** The folders the audit suggests leaving out (they have a sign of being noise): the author's choice starts from them. */
export function suggestedFolders(report: IntakeReport | null | undefined): string[] {
  return (report?.folders ?? []).filter(f => f.suggested).map(f => f.path)
}

const inside = (path: string, folder: string): boolean => path === folder || path.startsWith(`${folder}/`)

/** What leaving out `excluded` takes from the run: a folder inside another that is left out is counted once. */
export function leftOut(folders: IntakeFolder[], excluded: string[]): { folders: number, files: number, bytes: number } {
  const taken = folders.filter(f => excluded.some(e => inside(f.path, e)) && !folders.some(o => o.path !== f.path && excluded.some(e => inside(o.path, e)) && inside(f.path, o.path)))
  return { folders: taken.length, files: taken.reduce((n, f) => n + f.files, 0), bytes: taken.reduce((n, f) => n + f.bytes, 0) }
}

/** The kept modules that import something only a left-out folder provides: the cost of leaving it out. */
export function neededBy(folder: IntakeFolder, excluded: string[]): string[] {
  return excluded.some(e => inside(folder.path, e)) ? folder.needed_by : []
}

export interface FolderRow { folder: IntakeFolder, depth: number, locked: boolean, name: string }

/** The folders as a tree in reading order: a folder under its nearest listed parent, one level deeper. A folder inside a
 *  left-out folder is `locked` (it goes with its parent, so it cannot be taken back alone). */
export function folderRows(folders: IntakeFolder[], excluded: string[]): FolderRow[] {
  const paths = folders.map(f => f.path)
  const parentOf = (path: string) => paths.filter(p => p !== path && inside(path, p)).sort((a, b) => b.length - a.length)[0]
  const children = (parent?: string) => folders.filter(f => parentOf(f.path) === parent).sort((a, b) => a.path.localeCompare(b.path))
  const walk = (parent: string | undefined, depth: number, locked: boolean): FolderRow[] =>
    children(parent).flatMap(folder => [
      { folder, depth, locked, name: parent ? folder.path.slice(parent.length + 1) : folder.path },
      ...walk(folder.path, depth + 1, locked || excluded.includes(folder.path)),
    ])
  return walk(undefined, 0, false)
}
