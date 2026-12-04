import type { SourceKind } from '#shared/types/run'
import { BENCHMARKS_DIR, EXPERIMENT_SANDBOX_DIR, EXPERIMENTS_DIR, SANDBOX_DIR } from '../repo'
import { fsSource } from './fsSource'
import { gitSource } from './gitSource'
import type { RunSource } from './types'

export function runSource(kind: SourceKind, ref: string): RunSource {
  if (kind === 'git') return gitSource(ref)
  return kind === 'live' ? fsSource(kind, SANDBOX_DIR, EXPERIMENT_SANDBOX_DIR) : fsSource(kind, BENCHMARKS_DIR, EXPERIMENTS_DIR)
}
