import type { Ablation } from '../types/live'
import { ABLATIONS, ablationOf } from './ablation'
import { EXPERIMENT_NAME } from './experiment'

/** The group of every own thesis: each has a folder of its own, so as tasks they would be a list without end. */
export const OWN_GROUP = 'own'

/** How a run was started: an ordinary one, or a variant of the ablation study. */
export type RunVariant = Ablation | 'ordinary'
const VARIANTS: readonly RunVariant[] = ['ordinary', ...ABLATIONS]

/** The task a run belongs to: `01_rl_tictactoe__evo_r1` is still task 01. */
export function groupOf(task: string): string {
  return EXPERIMENT_NAME.test(task) ? OWN_GROUP : ablationOf(task)?.base ?? task
}

export function variantOf(task: string): RunVariant {
  return ablationOf(task)?.variant ?? 'ordinary'
}

const unique = (tasks: readonly string[], of: (task: string) => string) => [...new Set(tasks.map(of))]

/** The groups of the runs, by number; own theses last. */
export function groupsOf(tasks: readonly string[]): string[] {
  return unique(tasks, groupOf).sort((a, b) => Number(a === OWN_GROUP) - Number(b === OWN_GROUP) || a.localeCompare(b))
}

export function variantsOf(tasks: readonly string[]): RunVariant[] {
  const found = new Set(tasks.map(variantOf))
  return VARIANTS.filter(v => found.has(v))
}

function order(a: string, b: string): number {
  if (groupOf(a) === OWN_GROUP) return b.localeCompare(a) // the newest thesis first: the name starts with its date
  return VARIANTS.indexOf(variantOf(a)) - VARIANTS.indexOf(variantOf(b)) || (ablationOf(a)?.repeat ?? 0) - (ablationOf(b)?.repeat ?? 0)
}

/** Runs under their task: the ordinary one, then the ablation by variant and repeat. */
export function groupRuns<T extends { task: string }>(runs: readonly T[]): { key: string, runs: T[] }[] {
  return groupsOf(runs.map(r => r.task)).map(key => ({
    key,
    runs: runs.filter(r => groupOf(r.task) === key).sort((a, b) => order(a.task, b.task)),
  }))
}
