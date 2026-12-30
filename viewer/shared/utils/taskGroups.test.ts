import { describe, expect, test } from 'bun:test'
import { groupRuns, groupsOf, variantsOf } from './taskGroups'

const NAMES = ['2026-12-17_praca', '02_ml', '01_rl__evo_r1', '01_rl__h_r2', '01_rl', '2026-12-20_praca-2', '01_rl__none_r10', '01_rl__none_r2', '01_rl__h-evo_r1']

describe('runs grouped by task', () => {
  test('an ablation run belongs to its task, own theses are one group at the end', () => {
    expect(groupsOf(NAMES)).toEqual(['01_rl', '02_ml', 'own'])
    expect(groupRuns(NAMES.map(task => ({ task }))).map(g => g.runs.map(r => r.task))).toEqual([
      ['01_rl', '01_rl__none_r2', '01_rl__none_r10', '01_rl__h_r2', '01_rl__evo_r1', '01_rl__h-evo_r1'],
      ['02_ml'],
      ['2026-12-20_praca-2', '2026-12-17_praca'],
    ])
  })

  test('only the variants that ran, in the order of the study', () => {
    expect(variantsOf(NAMES)).toEqual(['ordinary', 'none', 'h', 'evo', 'h-evo'])
    expect(variantsOf(['01_rl__evo_r1', '01_rl__none_r1'])).toEqual(['none', 'evo'])
  })
})
