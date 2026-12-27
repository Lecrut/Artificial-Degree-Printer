import type { Ablation } from '../types/live'

/** The variants of the ablation study (`ABLATIONS` in `adk/benchmarks/ablation.py`), from nothing to the whole harness. */
export const ABLATIONS: readonly Ablation[] = ['none', 'h', 'evo', 'h-evo']
export const MAX_REPEATS = 5

/** What an ablation run is, from its folder name (`03_graph_pathfinding__evo_r2`); null for any other run. */
export function ablationOf(task: string): { base: string, variant: Ablation, repeat: number } | null {
  const [, base = '', variant, repeat] = /^(\d{2}_\w+?)__(none|h|evo|h-evo)_r(\d+)$/.exec(task) ?? []
  return variant ? { base, variant: variant as Ablation, repeat: Number(repeat) } : null
}
