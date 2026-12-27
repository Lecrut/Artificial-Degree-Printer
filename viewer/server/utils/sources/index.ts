import type { SourceKind } from '#shared/types/run'
import { fsSource } from './fsSource'
import { gitSource } from './gitSource'
import type { RunSource } from './types'

export function runSource(kind: SourceKind, ref: string): RunSource {
  if (kind === 'git') return gitSource(ref)
  return fsSource(kind)
}
