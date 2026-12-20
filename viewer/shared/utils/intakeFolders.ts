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
