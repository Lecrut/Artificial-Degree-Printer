// The author's edited thesis dropped on the pause card (`adk/orchestration/run/author_import.py` reads it).
export const IMPORT_EXTENSIONS = ['.tex', '.zip'] as const
export const MAX_IMPORT_BYTES = 50 * 1024 * 1024

export type ImportProblem = 'extension' | 'size' | 'empty'

/** Why a file cannot be imported, or null: a `.tex` or a `.zip` (the export as it was downloaded), not empty, not huge. */
export function importProblem(name: string, size: number): ImportProblem | null {
  const lower = name.toLowerCase()
  if (!IMPORT_EXTENSIONS.some(ext => lower.endsWith(ext))) return 'extension'
  if (size <= 0) return 'empty'
  return size > MAX_IMPORT_BYTES ? 'size' : null
}

/** The extension the harness reads the file by (`.tex` or `.zip`). */
export const importExtension = (name: string) => (name.toLowerCase().endsWith('.zip') ? '.zip' : '.tex')

/** The thesis has text to export: a writer drafted some part of it (`VERTEX_STATE` of `thesis.md#…`). Before that
 *  „Eksportuj i wstrzymaj” has nothing to give (the harness would pause with no LaTeX). */
export const thesisWritten = (events: readonly { event: string, [field: string]: unknown }[]) => events.some(e =>
  e.event === 'VERTEX_STATE' && String(e.vertex ?? '').startsWith('thesis.md') && (e.state === 'drafted' || e.state === 'verified'))
